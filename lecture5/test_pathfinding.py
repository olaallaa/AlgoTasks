import unittest
from pathfinding import GridMap, astar_grid, dijkstra_grid


class TestGamePathfinding(unittest.TestCase):

    def setUp(self):
        self.grid = [
            [0, 0, 0, 0],
            [1, 1, 0, 1],
            [0, 0, 0, 0],
            [0, 1, 1, 0],
        ]
        self.game_map = GridMap(self.grid)

    def test_shortest_path_optimality(self):
        start, goal = (0, 0), (3, 3)
        d_path, d_explored = dijkstra_grid(self.game_map, start, goal)
        a_path, a_explored = astar_grid(self.game_map, start, goal)

        # Both must find an optimal path of equal length (6 steps -> 7 coordinates)
        self.assertEqual(len(d_path), 7)
        self.assertEqual(len(a_path), 7)
        self.assertEqual(a_path[0], start)
        self.assertEqual(a_path[-1], goal)
        # A* should explore fewer or equal nodes compared to Dijkstra
        self.assertLessEqual(a_explored, d_explored)

    def test_blocked_goal(self):
        blocked_grid = [
            [0, 1, 0],
            [1, 1, 0],
            [0, 0, 0],
        ]
        gmap = GridMap(blocked_grid)
        path, _ = astar_grid(gmap, (0, 0), (2, 2))
        self.assertEqual(path, [])


if __name__ == "__main__":
    unittest.main()