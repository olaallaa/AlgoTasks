"""Dijkstra's algorithm, two ways, plus a small command-line tool.

dijkstra_heap  (Milestone 2): binary min-heap via heapq, O((V + E) log V)
dijkstra_array (Milestone 3): plain linear scan for the minimum, O(V^2 + E)

Both return (dist, prev) indexed by node id.
"""
import heapq
import math
import sys
from typing import List, Optional, Tuple

from graph import Graph

INF = math.inf


def dijkstra_heap(g: Graph, src: int) -> Tuple[List[float], List[int]]:
    n = len(g)
    dist = [INF] * n
    prev = [-1] * n
    dist[src] = 0
    heap = [(0, src)]                       # min-heap of (distance, node)
    while heap:
        d, u = heapq.heappop(heap)          # EXTRACT-MIN
        if d > dist[u]:                     # stale entry: u was already improved
            continue
        for v, w in g.adj[u]:
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                prev[v] = u
                heapq.heappush(heap, (nd, v))   # lazy "decrease-key"
    return dist, prev


def dijkstra_array(g: Graph, src: int) -> Tuple[List[float], List[int]]:
    n = len(g)
    dist = [INF] * n
    prev = [-1] * n
    done = [False] * n
    dist[src] = 0
    for _ in range(n):
        u, best = -1, INF                   # linear scan = EXTRACT-MIN in O(V)
        for i in range(n):
            if not done[i] and dist[i] < best:
                u, best = i, dist[i]
        if u == -1:                         # everything left is unreachable
            break
        done[u] = True
        for v, w in g.adj[u]:
            nd = best + w
            if nd < dist[v]:
                dist[v] = nd
                prev[v] = u
    return dist, prev


def path_to(prev: List[int], src: int, dst: int) -> Optional[List[int]]:
    """Node ids from src to dst, or None if dst is unreachable."""
    if dst != src and prev[dst] == -1:
        return None
    path = [dst]
    while path[-1] != src:
        path.append(prev[path[-1]])
    return path[::-1]


def shortest_path(g: Graph, src: str, dst: str, method: str = "heap"):
    """(length, [node names]) for the cheapest src -> dst route, or (inf, None)."""
    algo = {"heap": dijkstra_heap, "array": dijkstra_array}[method]
    s, t = g.ids[src], g.ids[dst]
    dist, prev = algo(g, s)
    p = path_to(prev, s, t)
    return dist[t], (None if p is None else [g.names[i] for i in p])


def main(argv):
    if len(argv) not in (4, 5):
        print("usage: python3 dijkstra.py MAP_FILE FROM TO [heap|array]")
        return 2
    g = Graph.from_file(argv[1])
    method = argv[4] if len(argv) == 5 else "heap"
    try:
        length, path = shortest_path(g, argv[2], argv[3], method)
    except KeyError as e:
        print(f"unknown node {e}. Nodes: {', '.join(g.names)}")
        return 1
    if path is None:
        print(f"No route from {argv[2]} to {argv[3]}")
        return 1
    print(f"Shortest {argv[2]} -> {argv[3]}: {' -> '.join(path)}")
    print(f"Length: {length:g}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
