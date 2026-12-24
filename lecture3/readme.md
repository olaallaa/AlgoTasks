# Dijkstra's Algorithm with a Min-Heap

An implementation and performance benchmark comparing Dijkstra's shortest-path algorithm using a binary min-heap priority queue (`heapq`) against a plain array linear scan on weighted graphs.

## Overview
- **Goal:** Compute shortest paths in weighted, non-negative graphs efficiently.
- **Graph Representation:** Adjacency list (`Graph` class) optimized for sparse networks like city road maps.
- **Implementations:**
  1. `dijkstra_heap`: Uses Python's `heapq` module for $O((V + E) \log V)$ time complexity.
  2. `dijkstra_array`: Uses a linear array scan for $O(V^2 + E)$ time complexity.

## Project Structure
```text
├── dijkstra.py        # Graph data structure, heap & array implementations, and benchmark
├── test_dijkstra.py   # Unit tests verifying path correctness and edge cases
└── README.md          # Project documentation and usage instructions