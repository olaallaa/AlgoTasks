import os
import tempfile
import unittest
from cycle_detector import DependencyGraph, find_cycles, parse_directory, suggest_fix


class TestDependencyCycleDetector(unittest.TestCase):

    def test_example_cycle(self):
        g = DependencyGraph()
        g.add_dependency("a", "b")
        g.add_dependency("b", "c")
        g.add_dependency("c", "a")

        cycles = find_cycles(g)
        self.assertEqual(cycles, [["a", "b", "c", "a"]])
        self.assertIn("Remove import", suggest_fix(g, cycles[0]))

    def test_acyclic_graph(self):
        g = DependencyGraph()
        g.add_dependency("main", "utils")
        g.add_dependency("main", "models")
        g.add_dependency("models", "utils")

        self.assertEqual(find_cycles(g), [])

    def test_directory_parsing(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            with open(os.path.join(tmpdir, "mod_a.py"), "w") as f:
                f.write("import mod_b\n")
            with open(os.path.join(tmpdir, "mod_b.py"), "w") as f:
                f.write("from mod_a import something\n")

            graph = parse_directory(tmpdir)
            cycles = find_cycles(graph)
            self.assertEqual(cycles, [["mod_a", "mod_b", "mod_a"]])


if __name__ == "__main__":
    unittest.main()