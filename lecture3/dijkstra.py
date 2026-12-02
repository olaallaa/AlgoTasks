import heapq
import random
import time


class Graph:

    def __init__(self):
        # Adjacency list: {node: [(neighbor, weight), ...]}
        self.adj = {}

    def add_edge(self, u, v, weight, directed=False):
        if u not in self.adj:
            self.adj[u] = []
        if v not in self.adj:
            self.adj[v] = []
        self.adj[u].append((v, weight))
        if not directed:
            self.adj[v].append((u, weight))

    def get_nodes(self):
        return list(self.adj.keys())


def dijkstra_heap(graph, start):
    """Dijkstra's algorithm using a min-heap priority queue."""
    distances = {node: float('inf') for node in graph.get_nodes()}
    previous = {node: None for node in graph.get_nodes()}
    distances[start] = 0

    # Min-heap stores tuples of (current_distance, node)
    pq = [(0, start)]

    while pq:
        current_dist, u = heapq.heappop(pq)

        # Skip stale entries in the priority queue
        if current_dist > distances[u]:
            continue

        for v, weight in graph.adj.get(u, []):
            distance = current_dist + weight
            if distance < distances[v]:
                distances[v] = distance
                previous[v] = u
                heapq.heappush(pq, (distance, v))

    return distances, previous


def dijkstra_array(graph, start):
    """Dijkstra's algorithm using a plain array linear scan."""
    nodes = graph.get_nodes()
    distances = {node: float('inf') for node in nodes}
    previous = {node: None for node in nodes}
    visited = {node: False for node in nodes}
    distances[start] = 0

    for _ in range(len(nodes)):
        # Linear scan to find the unvisited node with the smallest distance: O(V)
        u = None
        min_dist = float('inf')
        for node in nodes:
            if not visited[node] and distances[node] < min_dist:
                min_dist = distances[node]
                u = node

        if u is None:
            break

        visited[u] = True

        for v, weight in graph.adj.get(u, []):
            if not visited[v]:
                distance = distances[u] + weight
                if distance < distances[v]:
                    distances[v] = distance
                    previous[v] = u

    return distances, previous


def reconstruct_path(previous, start, end):
    """Reconstructs the shortest path as a list of nodes."""
    path = []
    curr = end
    while curr is not None:
        path.append(curr)
        curr = previous[curr]
    path.reverse()
    return path if path and path[0] == start else []


def benchmark(sizes=[100, 500, 1000, 2500]):
    """Times both implementations on graphs of growing size."""
    print(f"{'Nodes (V)':<12} | {'Heap Time (s)':<15} | {'Array Time (s)':<15}")
    print('-' * 48)

    for n in sizes:
        g = Graph()
        # Generate a sparse random graph simulating a road network
        for i in range(n):
            for _ in range(3):  # Average degree ~3
                target = random.randint(0, n - 1)
                if target != i:
                    g.add_edge(i, target, random.randint(1, 20))

        start_time = time.perf_counter()
        dijkstra_heap(g, 0)
        heap_time = time.perf_counter() - start_time

        start_time = time.perf_counter()
        dijkstra_array(g, 0)
        array_time = time.perf_counter() - start_time

        print(f'{n:<12} | {heap_time:<15.6f} | {array_time:<15.6f}')


if __name__ == '__main__':
    # Run the project example
    city_map = Graph()
    edges = [
        ('A', 'B', 4),
        ('A', 'C', 1),
        ('C', 'B', 2),
        ('B', 'D', 1),
        ('C', 'D', 5),
    ]
    for u, v, w in edges:
        city_map.add_edge(u, v, w)

    dists, prevs = dijkstra_heap(city_map, 'A')
    path = reconstruct_path(prevs, 'A', 'D')
    print(f"Shortest path A to D: {' -> '.join(path)} (Length: {dists['D']})\n")

    # Run scalability benchmark
    benchmark()