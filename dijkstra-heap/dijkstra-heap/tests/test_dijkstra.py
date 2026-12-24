import math
import os
import random
import sys
import unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, ROOT)
from graph import Graph  # noqa: E402
from dijkstra import dijkstra_array, dijkstra_heap, path_to, shortest_path  # noqa: E402

ALGOS = [("heap", dijkstra_heap), ("array", dijkstra_array)]
EXAMPLE = [("A", "B", 4), ("A", "C", 1), ("C", "B", 2), ("B", "D", 1), ("C", "D", 5)]


def bellman_ford(g, src):
    """Slow but obviously-correct reference."""
    dist = [math.inf] * len(g)
    dist[src] = 0
    for _ in range(len(g) - 1):
        changed = False
        for u in range(len(g)):
            for v, w in g.adj[u]:
                if dist[u] + w < dist[v]:
                    dist[v] = dist[u] + w
                    changed = True
        if not changed:
            break
    return dist


def random_graph(rng, n, m, directed=False, max_w=20, zero_ok=False):
    g = Graph(directed)
    for i in range(n):
        g.node(str(i))
    for _ in range(m):
        u, v = rng.randrange(n), rng.randrange(n)
        w = rng.randint(0 if zero_ok else 1, max_w)
        g.add_edge(str(u), str(v), w)
    return g


class TestGraph(unittest.TestCase):
    def test_adjacency_list_undirected(self):
        g = Graph.from_edges(EXAMPLE)
        self.assertEqual(len(g), 4)
        self.assertEqual(g.num_edges(), 5)
        a, c = g.ids["A"], g.ids["C"]
        self.assertIn((c, 1), g.adj[a])
        self.assertIn((a, 1), g.adj[c])

    def test_directed(self):
        g = Graph.from_edges([("A", "B", 1)], directed=True)
        self.assertEqual(g.adj[g.ids["B"]], [])

    def test_negative_weight_rejected(self):
        with self.assertRaises(ValueError):
            Graph().add_edge("A", "B", -1)

    def test_parsing(self):
        g = Graph.from_text("# comment\nA B 2.5  # trailing\n\nB C 1\n")
        self.assertEqual(g.num_edges(), 2)
        with self.assertRaises(ValueError):
            Graph.from_text("A B\n")
        with self.assertRaises(ValueError):
            Graph.from_text("A B x\n")

    def test_files_load(self):
        for name in ("example.txt", "city.txt"):
            g = Graph.from_file(os.path.join(ROOT, "data", name))
            self.assertGreater(len(g), 3)


class TestDijkstra(unittest.TestCase):
    def test_assignment_example(self):
        g = Graph.from_edges(EXAMPLE)
        for name, _ in ALGOS:
            length, path = shortest_path(g, "A", "D", name)
            self.assertEqual(length, 4, name)
            self.assertEqual(path, ["A", "C", "B", "D"], name)

    def test_source_equals_target(self):
        g = Graph.from_edges(EXAMPLE)
        for name, _ in ALGOS:
            self.assertEqual(shortest_path(g, "A", "A", name), (0, ["A"]))

    def test_unreachable(self):
        g = Graph.from_edges([("A", "B", 1), ("C", "D", 1)])
        for name, _ in ALGOS:
            length, path = shortest_path(g, "A", "D", name)
            self.assertEqual(length, math.inf)
            self.assertIsNone(path)

    def test_single_node_graph(self):
        g = Graph()
        g.node("X")
        for _, algo in ALGOS:
            dist, _ = algo(g, 0)
            self.assertEqual(dist, [0])

    def test_directed_asymmetry(self):
        g = Graph.from_edges([("A", "B", 1), ("B", "C", 1), ("C", "A", 10)], directed=True)
        for name, _ in ALGOS:
            self.assertEqual(shortest_path(g, "A", "C", name)[0], 2)
            self.assertEqual(shortest_path(g, "C", "B", name)[0], 11)

    def test_parallel_edges_use_cheapest(self):
        g = Graph.from_edges([("A", "B", 5), ("A", "B", 2), ("A", "B", 9)])
        for name, _ in ALGOS:
            self.assertEqual(shortest_path(g, "A", "B", name)[0], 2)

    def test_zero_weight_edges(self):
        g = Graph.from_edges([("A", "B", 0), ("B", "C", 0), ("A", "C", 3)])
        for name, _ in ALGOS:
            self.assertEqual(shortest_path(g, "A", "C", name)[0], 0)

    def test_matches_bellman_ford_on_random_graphs(self):
        rng = random.Random(7)
        for trial in range(150):
            n = rng.randint(1, 40)
            m = rng.randint(0, 120)
            g = random_graph(rng, n, m, directed=rng.random() < 0.5, zero_ok=rng.random() < 0.3)
            src = rng.randrange(n)
            ref = bellman_ford(g, src)
            for name, algo in ALGOS:
                self.assertEqual(algo(g, src)[0], ref, f"{name}, trial {trial}")

    def test_heap_and_array_agree_on_larger_graph(self):
        rng = random.Random(11)
        g = random_graph(rng, 400, 1600)
        self.assertEqual(dijkstra_heap(g, 0)[0], dijkstra_array(g, 0)[0])

    def test_reconstructed_path_is_valid_and_has_reported_length(self):
        rng = random.Random(5)
        g = random_graph(rng, 60, 200)
        for _, algo in ALGOS:
            dist, prev = algo(g, 0)
            for t in range(len(g)):
                p = path_to(prev, 0, t)
                if dist[t] == math.inf:
                    self.assertIsNone(p)
                    continue
                self.assertEqual(p[0], 0)
                self.assertEqual(p[-1], t)
                total = 0
                for a, b in zip(p, p[1:]):
                    total += min(w for v, w in g.adj[a] if v == b)
                self.assertEqual(total, dist[t])


if __name__ == "__main__":
    unittest.main()
