import os
import random
import sys
import unittest
from collections import deque

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from puzzle import (GOAL, HEURISTICS, h_linear, h_manhattan, h_misplaced, is_solvable,  # noqa: E402
                    neighbors, random_solvable, scramble, solve)


def distances_from_goal():
    """Exact distance to the goal for every reachable state (breadth-first search)."""
    dist = {GOAL: 0}
    queue = deque([GOAL])
    while queue:
        s = queue.popleft()
        for t in neighbors(s):
            if t not in dist:
                dist[t] = dist[s] + 1
                queue.append(t)
    return dist


class TestBasics(unittest.TestCase):
    def test_solvability(self):
        self.assertTrue(is_solvable(GOAL))
        self.assertFalse(is_solvable((1, 2, 3, 4, 5, 6, 8, 7, 0)))      # two tiles swapped
        self.assertTrue(is_solvable((8, 6, 7, 2, 5, 4, 3, 0, 1)))

    def test_neighbor_counts(self):
        self.assertEqual(len(neighbors((0, 1, 2, 3, 4, 5, 6, 7, 8))), 2)   # corner
        self.assertEqual(len(neighbors((1, 0, 2, 3, 4, 5, 6, 7, 8))), 3)   # edge
        self.assertEqual(len(neighbors((1, 2, 3, 4, 0, 5, 6, 7, 8))), 4)   # centre

    def test_heuristics_at_goal_and_simple_cases(self):
        for h in HEURISTICS.values():
            self.assertEqual(h(GOAL), 0)
        one_move = (1, 2, 3, 4, 5, 6, 7, 0, 8)
        self.assertEqual((h_misplaced(one_move), h_manhattan(one_move), h_linear(one_move)), (1, 1, 1))
        # 1 and 2 are swapped inside their own row: Manhattan says 2, linear conflict adds 2
        swapped_row = (2, 1, 3, 4, 5, 6, 7, 8, 0)
        self.assertEqual(h_manhattan(swapped_row), 2)
        self.assertEqual(h_linear(swapped_row), 4)

    def test_invalid_input(self):
        with self.assertRaises(ValueError):
            solve((1, 2, 3, 4, 5, 6, 8, 7, 0))
        with self.assertRaises(ValueError):
            solve((1, 1, 3, 4, 5, 6, 7, 8, 0))

    def test_already_solved(self):
        res = solve(GOAL)
        self.assertEqual((res.cost, res.path, res.expanded), (0, [GOAL], 1))


class TestAgainstExactDistances(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dist = distances_from_goal()

    def test_state_space(self):
        self.assertEqual(len(self.dist), 181_440)          # 9! / 2 solvable states
        self.assertEqual(max(self.dist.values()), 31)      # hardest 8-puzzle needs 31 moves

    def test_heuristics_are_admissible_for_every_state(self):
        for s, d in self.dist.items():
            for name, h in HEURISTICS.items():
                self.assertLessEqual(h(s), d, f"{name} overestimates for {s}")

    def test_heuristics_are_consistent_on_a_sample(self):
        rng = random.Random(1)
        for s in rng.sample(sorted(self.dist), 15_000):
            for name, h in HEURISTICS.items():
                for t in neighbors(s):
                    self.assertLessEqual(h(s), 1 + h(t), f"{name} inconsistent at {s}")

    def test_astar_is_optimal_with_every_heuristic(self):
        rng = random.Random(2)
        for _ in range(25):
            s = random_solvable(rng)
            for name in HEURISTICS:
                res = solve(s, name)
                self.assertEqual(res.cost, self.dist[s], f"{name} not optimal for {s}")
                self.assertEqual(res.path[0], s)
                self.assertEqual(res.path[-1], GOAL)
                for a, b in zip(res.path, res.path[1:]):           # every step is a legal move
                    self.assertIn(b, neighbors(a))

    def test_hardest_instance(self):
        for name in ("misplaced", "manhattan", "linear"):
            self.assertEqual(solve((8, 6, 7, 2, 5, 4, 3, 0, 1), name).cost, 31)

    def test_better_heuristic_expands_fewer_nodes(self):
        rng = random.Random(3)
        states = [scramble(20, rng) for _ in range(30)]
        total = {n: sum(solve(s, n).expanded for s in states) for n in HEURISTICS}
        self.assertLess(total["linear"], total["manhattan"])
        self.assertLess(total["manhattan"], total["misplaced"])
        self.assertLess(total["misplaced"], total["zero"])


if __name__ == "__main__":
    unittest.main()
