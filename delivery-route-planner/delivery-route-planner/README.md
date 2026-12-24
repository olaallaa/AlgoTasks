# Project: Delivery Route Planner

**Goal:** find the shortest route for a delivery, from the restaurant to the customer's address.
**In:** a street graph and a list of orders. **Out:** the route and the time for each order.

It uses the heap-based Dijkstra from the "Dijkstra with a Heap" project (`graph.py`,
`dijkstra.py` are copied from there).

## Files

| Path | What it is |
|---|---|
| `delivery.py` | The planner and the command-line tool |
| `data/street_map.txt` | A small made-up neighbourhood with speed limits and one-way streets |
| `data/orders.txt` | Five sample orders |
| `tests/test_delivery.py` | 15 unit tests |

## Run it

```bash
python3 -m unittest discover -s tests -v
python3 delivery.py data/street_map.txt data/orders.txt            # shortest routes
python3 delivery.py data/street_map.txt data/orders.txt --fastest  # fastest routes
```

**Street map file:** `PlaceA PlaceB length_in_metres speed_limit_kmh [oneway]`.
A road is two-way unless it ends with `oneway` (then traffic goes only from A to B).

**Orders file:** `order_id restaurant customer [prep_minutes]`.

## How it works

1. Each road becomes two edges in a directed graph (one edge if it is one-way).
2. The edge weight is the length in metres (shortest route) or the travel time in seconds,
   length divided by speed (fastest route, `--fastest`).
3. Orders from the same restaurant share one Dijkstra run, so 100 orders from one restaurant
   cost one search, not 100.
4. The report shows the route, the distance, the travel time, and the total time
   (preparation + travel).

## Example output (shortest routes)

```
Order 1: Pizza_House -> Home_C
  Route:    Pizza_House > Nile_Sq > Market > School > Home_C
  Distance: 1.80 km
  Travel:   3.6 min   Prep: 12 min   Total: 15.6 min
```

With `--fastest`, order 1 takes the longer ring road (3.00 km) because it is faster:
3.1 minutes instead of 3.6.

## Cases that are handled

- One-way streets (order 3 uses a one-way street; order 4's address cannot be entered).
- An address that cannot be reached gives "No route found", not an error.
- Unknown place names, bad numbers and bad lines give a clear error message.

## Limits

- Travel time uses the speed limit only. Traffic, traffic lights and turns are not modelled.
- One driver per order. It does not combine several orders into one trip.
- The street map is made up, not real OpenStreetMap data.
