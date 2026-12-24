# Project: Dijkstra with a Heap

Shortest paths in a weighted graph, built two ways and then timed:

1. a **heap** version (`heapq`), cost O((V + E) log V)
2. a **plain array scan** version, cost O(V² + E)

## Files

| Path | What it is |
|---|---|
| `graph.py` | Graph as an adjacency list (Milestone 1). Reads a map from a text file. |
| `dijkstra.py` | `dijkstra_heap` (Milestone 2) and `dijkstra_array` (Milestone 3), plus a small command-line tool |
| `data/example.txt` | The example from the assignment: A to D should be A, C, B, D with length 4 |
| `data/city.txt` | A small made-up city map with named places (walking minutes) |
| `tests/test_dijkstra.py` | 15 unit tests |
| `benchmark.py` | Times both versions on growing graphs (Milestone 4) |
| `results/` | `timing_results.csv`, `timing_comparison.png`, `benchmark_log.txt` |

## Run it

```bash
python3 -m unittest discover -s tests -v
python3 dijkstra.py data/example.txt A D            # heap version
python3 dijkstra.py data/city.txt Station Harbor array
pip install matplotlib && python3 benchmark.py       # about a minute; --quick is faster
```

Map file format: one road per line, `PlaceA PlaceB weight`. A `#` starts a comment.

## How it works

- The heap holds `(distance, node)` pairs. Each step takes the smallest one (EXTRACT-MIN).
- Python's `heapq` cannot lower a value that is already inside the heap. So when a shorter
  distance is found, a new pair is pushed and the old one is ignored when it comes out.
- The array version finds the smallest unfinished node by looking at all V nodes every step.
- Tests compare both versions with a simple Bellman-Ford checker on 150 random graphs
  (directed, undirected, zero weights, unreachable nodes).

## Results

Random connected graphs, weights 1 to 100, one source, all distances. Best of 2 to 5 runs.

| V | E (sparse, E = 3V) | Heap | Array scan | Array / heap |
|---:|---:|---:|---:|---:|
| 100 | 297 | 0.12 ms | 0.38 ms | 3x |
| 1,000 | 2,999 | 0.98 ms | 28 ms | 29x |
| 8,000 | 24,000 | 12 ms | 2,072 ms | 172x |

Growth of time with V (slope on a log-log plot):

| Graph | Heap | Array scan |
|---|---:|---:|
| Sparse (E = 3V) | 1.04 | 1.96 |
| Dense (E ≈ V²/4) | 2.13 | 2.22 |

- **Sparse graphs** (like road maps): the heap grows almost in a straight line, the array
  version grows like V². The gap gets bigger as the graph gets bigger.
- **Dense graphs**: both versions are about V², because reading every edge already costs
  about V². The heap is still 1.3 to 1.7 times faster, but "scales much better" is only true
  for sparse graphs.
- Why the heap stays cheap: on the sparse graphs it pushes only about 1.5 times V items
  in total.

## Limits

- All timings are from Python on one machine. The numbers will change on other computers,
  but the shapes should stay the same.
- The extension (real road network from OpenStreetMap) is not done. The sandbox used to build
  this project cannot reach the internet.
