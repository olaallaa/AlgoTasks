import math
import os
import sys
import unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, ROOT)
from delivery import Order, StreetMap, format_report, parse_orders  # noqa: E402

MAP_FILE = os.path.join(ROOT, "data", "street_map.txt")
ORDERS_FILE = os.path.join(ROOT, "data", "orders.txt")


def plan_one(street_map, restaurant, customer, prep=0):
    return street_map.plan([Order("t", restaurant, customer, prep)])[0]


class TestStreetMap(unittest.TestCase):
    def test_time_is_length_divided_by_speed(self):
        m = StreetMap.from_text("A B 1000 60\n")          # 1 km at 60 km/h = 1 minute
        d = plan_one(m, "A", "B")
        self.assertEqual(d.route, ["A", "B"])
        self.assertAlmostEqual(d.distance_m, 1000)
        self.assertAlmostEqual(d.travel_min, 1.0)

    def test_total_time_includes_prep(self):
        m = StreetMap.from_text("A B 1000 60\n")
        d = plan_one(m, "A", "B", prep=10)
        self.assertAlmostEqual(d.total_min, 11.0)

    def test_two_way_street_works_both_ways(self):
        m = StreetMap.from_text("A B 500 30\n")
        self.assertEqual(plan_one(m, "B", "A").route, ["B", "A"])

    def test_one_way_street(self):
        m = StreetMap.from_text("A B 500 30 oneway\n")
        self.assertEqual(plan_one(m, "A", "B").route, ["A", "B"])
        self.assertIsNone(plan_one(m, "B", "A").route)

    def test_one_way_forces_a_detour(self):
        m = StreetMap.from_text("A B 100 30 oneway\nB C 100 30\nC A 100 30\n")
        d = plan_one(m, "B", "A")
        self.assertEqual(d.route, ["B", "C", "A"])
        self.assertAlmostEqual(d.distance_m, 200)

    def test_unreachable_customer(self):
        m = StreetMap.from_text("A B 100 30\nX Y 100 30\n")
        self.assertIsNone(plan_one(m, "A", "Y").route)

    def test_restaurant_is_the_customer(self):
        m = StreetMap.from_text("A B 100 30\n")
        d = plan_one(m, "A", "A")
        self.assertEqual(d.route, ["A"])
        self.assertEqual(d.distance_m, 0)
        self.assertEqual(d.travel_min, 0)

    def test_shortest_and_fastest_can_differ(self):
        text = "A B 1000 20\nA C 1500 60\nC B 1500 90\n"      # short slow road vs long fast road
        short = plan_one(StreetMap.from_text(text, "distance"), "A", "B")
        fast = plan_one(StreetMap.from_text(text, "time"), "A", "B")
        self.assertEqual(short.route, ["A", "B"])
        self.assertEqual(fast.route, ["A", "C", "B"])
        self.assertAlmostEqual(short.travel_min, 3.0)          # 1 km at 20 km/h
        self.assertAlmostEqual(fast.travel_min, 2.5)           # 1.5 km at 60 + 1.5 km at 90 km/h
        self.assertGreater(fast.distance_m, short.distance_m)

    def test_parallel_roads_use_the_better_one(self):
        m = StreetMap.from_text("A B 1000 20\nA B 1200 60\n", "time")
        self.assertAlmostEqual(plan_one(m, "A", "B").travel_min, 1.2)

    def test_unknown_place_is_an_error(self):
        m = StreetMap.from_text("A B 100 30\n")
        with self.assertRaises(ValueError):
            plan_one(m, "A", "Nowhere")

    def test_bad_input_lines(self):
        for bad in ("A B 100\n", "A B x 30\n", "A B 100 0\n", "A B -5 30\n", "A B 100 30 twoway\n"):
            with self.assertRaises(ValueError, msg=bad):
                StreetMap.from_text(bad)
        with self.assertRaises(ValueError):
            parse_orders("1 A\n")
        with self.assertRaises(ValueError):
            parse_orders("1 A B soon\n")

    def test_many_orders_share_one_search_per_restaurant(self):
        m = StreetMap.from_text("R A 100 30\nR B 200 30\n")
        orders = [Order("1", "R", "A"), Order("2", "R", "B"), Order("3", "R", "A")]
        got = [d.distance_m for d in m.plan(orders)]
        self.assertEqual(got, [100, 200, 100])


class TestSampleCity(unittest.TestCase):
    def setUp(self):
        with open(ORDERS_FILE, encoding="utf-8") as f:
            self.orders = parse_orders(f.read())

    def test_shortest_routes(self):
        res = {d.order.order_id: d for d in StreetMap.from_file(MAP_FILE).plan(self.orders)}
        self.assertEqual(res["1"].route, ["Pizza_House", "Nile_Sq", "Market", "School", "Home_C"])
        self.assertAlmostEqual(res["1"].distance_m, 1800)
        self.assertAlmostEqual(res["1"].travel_min, 3.6)
        self.assertAlmostEqual(res["2"].distance_m, 1450)
        self.assertAlmostEqual(res["3"].distance_m, 1000)       # uses the one-way Home_B -> Home_D
        self.assertAlmostEqual(res["5"].total_min, 15 + 2.4)
        self.assertIsNone(res["4"].route)                       # Dead_End cannot be entered

    def test_fastest_route_uses_the_ring_road(self):
        res = {d.order.order_id: d for d in StreetMap.from_file(MAP_FILE, "time").plan(self.orders)}
        self.assertEqual(res["1"].route, ["Pizza_House", "Bridge_N", "Ring_East", "Home_C"])
        self.assertAlmostEqual(res["1"].distance_m, 3000)
        self.assertAlmostEqual(res["1"].travel_min, 3.0857, places=3)
        self.assertLess(res["1"].travel_min, 3.6)

    def test_report_text(self):
        text = format_report(StreetMap.from_file(MAP_FILE).plan(self.orders))
        self.assertIn("4 of 5 orders can be delivered.", text)
        self.assertIn("No route found", text)


if __name__ == "__main__":
    unittest.main()
