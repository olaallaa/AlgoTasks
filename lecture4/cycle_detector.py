import ast
import os
from collections import defaultdict

WHITE, GRAY, BLACK = 0, 1, 2


class DependencyGraph:

    def __init__(self):
        self.adj = defaultdict(list)
        self.nodes = set()

    def add_dependency(self, source_module, imported_module):
        self.nodes.add(source_module)
        self.nodes.add(imported_module)
        if imported_module not in self.adj[source_module]:
            self.adj[source_module].append(imported_module)


def parse_directory(directory_path):
    """Milestone 1 & 2: Parse Python files in a directory and build the directed graph."""
    graph = DependencyGraph()
    py_files = {}

    # Map module names to file paths
    for root, _, files in os.walk(directory_path):
        for file in files:
            if file.endswith(".py"):
                full_path = os.path.join(root, file)
                rel_path = os.path.relpath(full_path, directory_path)
                module_name = os.path.splitext(rel_path)[0].replace(os.sep, ".")
                py_files[module_name] = full_path
                graph.nodes.add(module_name)

    # Parse AST of each file to extract local imports
    for module_name, file_path in py_files.items():
        with open(file_path, "r", encoding="utf-8") as f:
            tree = ast.parse(f.read(), filename=file_path)

        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name in py_files:
                        graph.add_dependency(module_name, alias.name)
            elif isinstance(node, ast.ImportFrom) and node.module:
                if node.module in py_files:
                    graph.add_dependency(module_name, node.module)

    return graph


def find_cycles(graph):
    """Milestone 3 & 4: Run 3-color DFS and return all detected cycles."""
    color = {node: WHITE for node in graph.nodes}
    path = []
    cycles = []

    def dfs(u):
        color[u] = GRAY
        path.append(u)

        for v in graph.adj[u]:
            if color[v] == GRAY:
                # Back edge detected: slice recursion path from v to u and close the loop
                cycle_start_idx = path.index(v)
                cycle = path[cycle_start_idx:] + [v]
                cycles.append(cycle)
            elif color[v] == WHITE:
                dfs(v)

        path.pop()
        color[u] = BLACK

    for node in sorted(graph.nodes):
        if color[node] == WHITE:
            dfs(node)

    return cycles


def suggest_fix(graph, cycle):
    """Extension: Suggest removing the edge whose target has the lowest in-degree (least coupled),

    or the closing back-edge if all nodes are equally coupled.
    """
    in_degree = {node: 0 for node in graph.nodes}
    for u in graph.adj:
        for v in graph.adj[u]:
            in_degree[v] += 1

    edges = [(cycle[i], cycle[i + 1]) for i in range(len(cycle) - 1)]
    # Prefer breaking the back edge (last edge in the cycle) unless an earlier edge targets a leaf-like module
    best_edge = min(edges, key=lambda edge: in_degree[edge[1]])
    return f"Remove import '{best_edge[1]}' from '{best_edge[0]}' (edge {best_edge[0]} -> {best_edge[1]})"


if __name__ == "__main__":
    # Run the project example: a imports b, b imports c, c imports a
    g = DependencyGraph()
    g.add_dependency("a", "b")
    g.add_dependency("b", "c")
    g.add_dependency("c", "a")

    detected = find_cycles(g)
    for cycle in detected:
        print(f"Cycle: {' -> '.join(cycle)}")
        print(f"Suggestion: {suggest_fix(g, cycle)}")