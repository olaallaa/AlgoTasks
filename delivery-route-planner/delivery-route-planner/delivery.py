"""Delivery Route Planner.

Input : a street graph (roads with length, speed limit, optional one-way) and a list of orders.
Output: for every order, the route from the restaurant to the customer, its distance,
        and the time (travel time, and total time including food preparation).

Uses heap-based Dijkstra. By default the route is the SHORTEST one (fewest metres).
With optimize="time" it is the FASTEST one instead (the two can be different).
"""
import sys
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

from dijkstra import dijkstra_heap, path_to
from graph import Graph

MS_PER_KMH = 1000 / 3600          # 1 km/h in metres per second


@dataclass
class Order:
    order_id: str
    restaurant: str
    customer: str
    prep_min: float = 0.0


@dataclass
class Delivery:
    order: Order
    route: Optional[List[str]]    # None when the address cannot be reached
    distance_m: float = float("inf")
    travel_min: float = float("inf")

    @property
    def total_min(self) -> float:
        return self.order.prep_min + self.travel_min


class StreetMap:
    def __init__(self, optimize: str = "distance"):
        if optimize not in ("distance", "time"):
            raise ValueError("optimize must be 'distance' or 'time'")
        self.optimize = optimize
        self.graph = Graph(directed=True)
        # (from, to) -> [(weight, length_m, seconds)]  (parallel roads are allowed)
        self.roads: Dict[Tuple[str, str], List[Tuple[float, float, float]]] = {}

    def add_street(self, a: str, b: str, length_m: float, speed_kmh: float, oneway: bool = False):
        if length_m < 0:
            raise ValueError(f"street {a}-{b}: length cannot be negative")
        if speed_kmh <= 0:
            raise ValueError(f"street {a}-{b}: speed must be above 0")
        seconds = length_m / (speed_kmh * MS_PER_KMH)
        weight = length_m if self.optimize == "distance" else seconds
        directions = [(a, b)] if oneway else [(a, b), (b, a)]
        for u, v in directions:
            self.graph.add_edge(u, v, weight)
            self.roads.setdefault((u, v), []).append((weight, length_m, seconds))

    @classmethod
    def from_text(cls, text: str, optimize: str = "distance") -> "StreetMap":
        """Lines: 'PlaceA PlaceB length_m speed_kmh [oneway]'.  '#' starts a comment."""
        m = cls(optimize)
        for lineno, raw in enumerate(text.splitlines(), 1):
            parts = raw.split("#", 1)[0].split()
            if not parts:
                continue
            if len(parts) not in (4, 5) or (len(parts) == 5 and parts[4] != "oneway"):
                raise ValueError(f"street map line {lineno}: expected 'A B length_m speed_kmh [oneway]'")
            try:
                m.add_street(parts[0], parts[1], float(parts[2]), float(parts[3]), len(parts) == 5)
            except ValueError as e:
                raise ValueError(f"street map line {lineno}: {e}")
        return m

    @classmethod
    def from_file(cls, path: str, optimize: str = "distance") -> "StreetMap":
        with open(path, encoding="utf-8") as f:
            return cls.from_text(f.read(), optimize)

    def route_cost(self, route: List[str]) -> Tuple[float, float]:
        """(metres, seconds) along a route, using the best road between each pair of places."""
        metres = seconds = 0.0
        for u, v in zip(route, route[1:]):
            _, length, secs = min(self.roads[(u, v)])
            metres += length
            seconds += secs
        return metres, seconds

    def plan(self, orders: List[Order]) -> List[Delivery]:
        g = self.graph
        for o in orders:
            for place in (o.restaurant, o.customer):
                if place not in g.ids:
                    raise ValueError(f"order {o.order_id}: unknown place '{place}'")
        # One Dijkstra run per restaurant serves all of its orders.
        runs = {}
        for r in {o.restaurant for o in orders}:
            runs[r] = dijkstra_heap(g, g.ids[r])
        results = []
        for o in orders:
            _, prev = runs[o.restaurant]
            ids = path_to(prev, g.ids[o.restaurant], g.ids[o.customer])
            if ids is None:
                results.append(Delivery(o, None))
                continue
            route = [g.names[i] for i in ids]
            metres, seconds = self.route_cost(route)
            results.append(Delivery(o, route, metres, seconds / 60))
        return results


def parse_orders(text: str) -> List[Order]:
    """Lines: 'order_id restaurant customer [prep_minutes]'."""
    orders = []
    for lineno, raw in enumerate(text.splitlines(), 1):
        parts = raw.split("#", 1)[0].split()
        if not parts:
            continue
        if len(parts) not in (3, 4):
            raise ValueError(f"orders line {lineno}: expected 'id restaurant customer [prep_min]'")
        try:
            prep = float(parts[3]) if len(parts) == 4 else 0.0
        except ValueError:
            raise ValueError(f"orders line {lineno}: prep time {parts[3]!r} is not a number")
        orders.append(Order(parts[0], parts[1], parts[2], prep))
    return orders


def format_report(deliveries: List[Delivery]) -> str:
    lines = []
    for d in deliveries:
        o = d.order
        lines.append(f"Order {o.order_id}: {o.restaurant} -> {o.customer}")
        if d.route is None:
            lines.append("  No route found: this address cannot be reached.")
        else:
            lines.append(f"  Route:    {' > '.join(d.route)}")
            lines.append(f"  Distance: {d.distance_m / 1000:.2f} km")
            lines.append(f"  Travel:   {d.travel_min:.1f} min   Prep: {o.prep_min:g} min   "
                         f"Total: {d.total_min:.1f} min")
        lines.append("")
    ok = sum(1 for d in deliveries if d.route is not None)
    lines.append(f"{ok} of {len(deliveries)} orders can be delivered.")
    return "\n".join(lines)


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    flags = {a for a in argv[1:] if a.startswith("--")}
    if len(args) != 2 or not flags <= {"--fastest"}:
        print("usage: python3 delivery.py STREET_MAP ORDERS [--fastest]")
        return 2
    try:
        street_map = StreetMap.from_file(args[0], "time" if "--fastest" in flags else "distance")
        with open(args[1], encoding="utf-8") as f:
            orders = parse_orders(f.read())
        print(format_report(street_map.plan(orders)))
    except (OSError, ValueError) as e:
        print(f"Error: {e}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
