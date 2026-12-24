"""Time heap-based vs array-scan Dijkstra on graphs of growing size (Milestone 4).

Usage:  python3 benchmark.py            (full run, about a minute)
        python3 benchmark.py --quick    (small sizes, a few seconds)

Writes results/timing_results.csv and results/timing_comparison.png.
"""
import csv
import gc
import heapq
import math
import random
import sys
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from dijkstra import dijkstra_array, dijkstra_heap
from graph import Graph

QUICK = "--quick" in sys.argv
SPARSE_V = [100, 250, 500, 1000, 2000] if QUICK else [100, 250, 500, 1000, 2000, 4000, 8000]
DENSE_V = [50, 100, 200] if QUICK else [100, 200, 400, 800, 1200]


def make_graph(n, m, rng):
    """Connected random undirected graph with n nodes and about m edges, weights 1..100."""
    g = Graph()
    for i in range(n):
        g.node(str(i))
    for i in range(1, n):                       # random spanning tree => connected
        g.add_edge(str(i), str(rng.randrange(i)), rng.randint(1, 100))
    for _ in range(max(0, m - (n - 1))):
        u, v = rng.randrange(n), rng.randrange(n)
        if u != v:
            g.add_edge(str(u), str(v), rng.randint(1, 100))
    return g


def heap_pushes(g, src):
    """How many heap pushes the heap version performs (for the analysis)."""
    dist = [math.inf] * len(g)
    dist[src] = 0
    heap, pushes = [(0, src)], 1
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue
        for v, w in g.adj[u]:
            if d + w < dist[v]:
                dist[v] = d + w
                heapq.heappush(heap, (d + w, v))
                pushes += 1
    return pushes


def best_time(fn, g, repeats):
    gc.disable()
    best = math.inf
    for _ in range(repeats):
        t0 = time.perf_counter()
        fn(g, 0)
        best = min(best, time.perf_counter() - t0)
    gc.enable()
    return best


def run(kind, sizes, edges_for, rng):
    rows = []
    for n in sizes:
        g = make_graph(n, edges_for(n), rng)
        repeats = 5 if n <= 1000 else (3 if n <= 4000 else 2)
        t_heap = best_time(dijkstra_heap, g, repeats)
        t_arr = best_time(dijkstra_array, g, repeats)
        assert dijkstra_heap(g, 0)[0] == dijkstra_array(g, 0)[0]   # correctness guard
        rows.append(dict(graph=kind, V=n, E=g.num_edges(), heap_s=t_heap, array_s=t_arr,
                         heap_pushes=heap_pushes(g, 0)))
        print(f"{kind:6s} V={n:5d} E={g.num_edges():7d}  heap={t_heap*1000:9.2f} ms  "
              f"array={t_arr*1000:9.2f} ms  array/heap={t_arr/t_heap:6.2f}x", flush=True)
    return rows


def exponent(rows, key):
    a, b = rows[0], rows[-1]
    return math.log(b[key] / a[key]) / math.log(b["V"] / a["V"])


def main():
    rng = random.Random(2026)
    sparse = run("sparse", SPARSE_V, lambda n: 3 * n, rng)          # ~ road network: avg degree 6
    dense = run("dense", DENSE_V, lambda n: n * n // 4, rng)        # E ~ V^2 / 4

    with open("results/timing_results.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(sparse[0].keys()))
        w.writeheader()
        w.writerows(sparse + dense)

    print("\nGrowth exponent of time vs V (log-log slope, smallest -> largest V):")
    for name, rows in (("sparse", sparse), ("dense", dense)):
        print(f"  {name}: heap {exponent(rows, 'heap_s'):.2f}   array {exponent(rows, 'array_s'):.2f}")

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.6))
    for ax, (name, rows, label) in zip(axes, [
            ("sparse", sparse, "Sparse graphs (E = 3V)"),
            ("dense", dense, "Dense graphs (E ≈ V²/4)")]):
        vs = [r["V"] for r in rows]
        ax.loglog(vs, [r["heap_s"] for r in rows], "o-", color="#0d9488", label="heap (heapq)")
        ax.loglog(vs, [r["array_s"] for r in rows], "s-", color="#dc2626", label="plain array scan")
        ax.set_title(label)
        ax.set_xlabel("number of nodes V")
        ax.set_ylabel("seconds (single-source, all nodes)")
        ax.grid(alpha=.3, which="both")
        ax.legend()
    plt.tight_layout()
    plt.savefig("results/timing_comparison.png", dpi=150)


if __name__ == "__main__":
    main()
