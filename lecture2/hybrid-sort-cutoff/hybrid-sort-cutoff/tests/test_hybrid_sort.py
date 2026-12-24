import os
import random
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from hybrid_sort import hybrid_sort, hybrid_sorted, insertion_sort_range  # noqa: E402

CUTOFFS = [1, 2, 3, 7, 16, 32, 100, 10_000]


class TestHybridSort(unittest.TestCase):
    def check(self, data, k):
        expected = sorted(data)
        got = list(data)
        hybrid_sort(got, k)
        self.assertEqual(got, expected, f"k={k}, input={data[:20]}...")

    def test_empty_and_single(self):
        for k in CUTOFFS:
            self.check([], k)
            self.check([5], k)

    def test_two_elements(self):
        for k in CUTOFFS:
            self.check([2, 1], k)
            self.check([1, 2], k)
            self.check([1, 1], k)

    def test_random_many_sizes(self):
        rng = random.Random(0)
        for n in [3, 4, 5, 15, 16, 17, 31, 32, 33, 100, 257, 1000]:
            for k in CUTOFFS:
                self.check([rng.randint(-1000, 1000) for _ in range(n)], k)

    def test_sorted_reverse_and_constant(self):
        for k in CUTOFFS:
            self.check(list(range(500)), k)
            self.check(list(range(500, 0, -1)), k)
            self.check([7] * 500, k)

    def test_many_duplicates(self):
        rng = random.Random(1)
        for k in CUTOFFS:
            self.check([rng.randint(0, 3) for _ in range(600)], k)

    def test_strings_and_floats(self):
        for k in (1, 8, 64):
            self.check(["pear", "apple", "fig", "kiwi", "banana"] * 20, k)
            self.check([random.Random(2).random() for _ in range(200)], k)

    def test_stability(self):
        class Item:
            def __init__(self, key, tag):
                self.key, self.tag = key, tag
            def __lt__(self, o): return self.key < o.key
            def __gt__(self, o): return self.key > o.key
            def __le__(self, o): return self.key <= o.key
            def __ge__(self, o): return self.key >= o.key

        rng = random.Random(3)
        items = [Item(rng.randint(0, 5), i) for i in range(400)]
        for k in (1, 8, 64, 1000):
            out = hybrid_sorted(items, k)
            for x, y in zip(out, out[1:]):
                self.assertTrue(x.key < y.key or (x.key == y.key and x.tag < y.tag))

    def test_hybrid_sorted_does_not_mutate_input(self):
        data = [3, 1, 2]
        self.assertEqual(hybrid_sorted(data, 2), [1, 2, 3])
        self.assertEqual(data, [3, 1, 2])

    def test_invalid_cutoff(self):
        with self.assertRaises(ValueError):
            hybrid_sort([2, 1], 0)

    def test_insertion_sort_range_only_touches_range(self):
        a = [9, 5, 4, 3, 2, 1, 0]
        insertion_sort_range(a, 1, 5)
        self.assertEqual(a, [9, 2, 3, 4, 5, 1, 0])


if __name__ == "__main__":
    unittest.main()
