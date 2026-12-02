import unittest
from dijkstra import Graph, dijkstra_array, dijkstra_heap, reconstruct_path


class TestDijkstra(unittest.TestCase):

    def setUp(self):
        self.g = Graph()
        edges = [
            ('A', 'B', 4),
            ('A', 'C', 1),
            ('C', 'B', 2),
            ('B', 'D', 1),
            ('C', 'D', 5),
        ]
        for u, v, w in edges:
            self.g.add_edge(u, v, w)

    def test_example_shortest_path(self):
        dists_h, prevs_h = dijkstra_heap(self.g, 'A')
        dists_a, prevs_a = dijkstra_array(self.g, 'A')

        self.assertEqual(dists_h['D'], 4)
        self.assertEqual(dists_a['D'], 4)
        self.assertEqual(
            reconstruct_path(prevs_h, 'A', 'D'), ['A', 'C', 'B', 'D']
        )
        self.assertEqual(
            reconstruct_path(prevs_a, 'A', 'D'), ['A', 'C', 'B', 'D']
        )

    def test_disconnected_node(self):
        self.g.add_edge('E', 'F', 3)
        dists, _ = dijkstra_heap(self.g, 'A')
        self.assertEqual(dists['E'], float('inf'))
        self.assertEqual(reconstruct_path(_, 'A', 'E'), [])


if __name__ == '__main__':
    unittest.main()