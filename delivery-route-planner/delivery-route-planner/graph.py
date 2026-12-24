"""Weighted graph stored as an adjacency list (Milestone 1)."""
from typing import Dict, Iterable, List, Tuple


class Graph:
    """Nodes have string names and integer ids 0..n-1; adj[u] = [(v, weight), ...]."""

    def __init__(self, directed: bool = False):
        self.directed = directed
        self.names: List[str] = []
        self.ids: Dict[str, int] = {}
        self.adj: List[List[Tuple[int, float]]] = []

    def __len__(self) -> int:
        return len(self.names)

    def node(self, name: str) -> int:
        """Id of `name`, creating the node if it is new."""
        if name not in self.ids:
            self.ids[name] = len(self.names)
            self.names.append(name)
            self.adj.append([])
        return self.ids[name]

    def add_edge(self, u: str, v: str, w: float) -> None:
        if w < 0:
            raise ValueError(f"negative weight on edge {u}-{v}: Dijkstra needs w >= 0")
        a, b = self.node(u), self.node(v)
        self.adj[a].append((b, w))
        if not self.directed:
            self.adj[b].append((a, w))

    def num_edges(self) -> int:
        total = sum(len(x) for x in self.adj)
        return total if self.directed else total // 2

    @classmethod
    def from_edges(cls, edges: Iterable[Tuple[str, str, float]], directed: bool = False):
        g = cls(directed)
        for u, v, w in edges:
            g.add_edge(u, v, w)
        return g

    @classmethod
    def from_text(cls, text: str, directed: bool = False):
        """Parse lines of 'NodeA NodeB weight'; '#' starts a comment.
        Names containing spaces can be written with underscores."""
        g = cls(directed)
        for lineno, raw in enumerate(text.splitlines(), 1):
            line = raw.split("#", 1)[0].strip()
            if not line:
                continue
            parts = line.split()
            if len(parts) != 3:
                raise ValueError(f"line {lineno}: expected 'A B weight', got {raw!r}")
            try:
                w = float(parts[2])
            except ValueError:
                raise ValueError(f"line {lineno}: weight {parts[2]!r} is not a number")
            g.add_edge(parts[0], parts[1], w)
        return g

    @classmethod
    def from_file(cls, path: str, directed: bool = False):
        with open(path, encoding="utf-8") as f:
            return cls.from_text(f.read(), directed)
