import heapq
import time


class GridMap:

    def __init__(self, grid):
        self.grid = grid
        self.rows = len(grid)
        self.cols = len(grid[0]) if self.rows > 0 else 0

    def in_bounds(self, pos):
        r, c = pos
        return 0 <= r < self.rows and 0 <= c < self.cols

    def is_walkable(self, pos):
        r, c = pos
        return self.grid[r][c] == 0

    def get_neighbors(self, pos):
        r, c = pos
        # 4-directional movement (Up, Down, Left, Right)
        directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        neighbors = []
        for dr, dc in directions:
            nxt = (r + dr, c + dc)
            if self.in_bounds(nxt) and self.is_walkable(nxt):
                neighbors.append(nxt)
        return neighbors


def manhattan_distance(a, b):
    """Admissible heuristic for 4-directional grid movement."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def reconstruct_path(came_from, start, goal):
    if goal not in came_from:
        return []
    path = []
    curr = goal
    while curr is not None:
        path.append(curr)
        curr = came_from[curr]
    path.reverse()
    return path if path[0] == start else []


def dijkstra_grid(grid_map, start, goal):
    """Baseline uniform-cost pathfinding without a heuristic."""
    pq = [(0, start)]
    came_from = {start: None}
    cost_so_far = {start: 0}
    nodes_explored = 0

    while pq:
        current_cost, current = heapq.heappop(pq)
        nodes_explored += 1

        if current == goal:
            break

        if current_cost > cost_so_far[current]:
            continue

        for nxt in grid_map.get_neighbors(current):
            new_cost = cost_so_far[current] + 1
            if nxt not in cost_so_far or new_cost < cost_so_far[nxt]:
                cost_so_far[nxt] = new_cost
                came_from[nxt] = current
                heapq.heappush(pq, (new_cost, nxt))

    return reconstruct_path(came_from, start, goal), nodes_explored


def astar_grid(grid_map, start, goal):
    """Optimized A* pathfinding using f(n) = g(n) + h(n)."""
    pq = [(manhattan_distance(start, goal), 0, start)]
    came_from = {start: None}
    cost_so_far = {start: 0}
    nodes_explored = 0

    while pq:
        _, current_cost, current = heapq.heappop(pq)
        nodes_explored += 1

        if current == goal:
            break

        if current_cost > cost_so_far[current]:
            continue

        for nxt in grid_map.get_neighbors(current):
            new_cost = cost_so_far[current] + 1
            if nxt not in cost_so_far or new_cost < cost_so_far[nxt]:
                cost_so_far[nxt] = new_cost
                priority = new_cost + manhattan_distance(nxt, goal)
                came_from[nxt] = current
                heapq.heappush(pq, (priority, new_cost, nxt))

    return reconstruct_path(came_from, start, goal), nodes_explored


def render_grid_with_path(grid_map, path, start, goal):
    path_set = set(path)
    for r in range(grid_map.rows):
        row_str = []
        for c in range(grid_map.cols):
            pos = (r, c)
            if pos == start:
                row_str.append("S")
            elif pos == goal:
                row_str.append("G")
            elif pos in path_set:
                row_str.append("*")
            elif grid_map.grid[r][c] == 1:
                row_str.append("#")
            else:
                row_str.append(".")
        print(" ".join(row_str))


if __name__ == "__main__":
    # 0 = walkable tile, 1 = wall/obstacle
    level_data = [
        [0, 0, 0, 0, 0, 0, 0, 0],
        [0, 1, 1, 1, 0, 1, 1, 0],
        [0, 0, 0, 1, 0, 0, 0, 0],
        [0, 1, 0, 1, 1, 1, 1, 0],
        [0, 1, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 1, 1, 1, 0, 0],
    ]

    game_map = GridMap(level_data)
    start_pos = (0, 0)
    goal_pos = (5, 7)

    d_path, d_explored = dijkstra_grid(game_map, start_pos, goal_pos)
    a_path, a_explored = astar_grid(game_map, start_pos, goal_pos)

    print(
        f"Dijkstra -> Path length: {len(d_path) - 1} | Nodes explored:"
        f" {d_explored}"
    )
    print(
        f"A*       -> Path length: {len(a_path) - 1} | Nodes explored:"
        f" {a_explored}\n"
    )
    print("Character Path Visualization (S=Start, G=Goal, *=Path, #=Wall):")
    render_grid_with_path(game_map, a_path, start_pos, goal_pos)