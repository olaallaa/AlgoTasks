# Game Pathfinding ($A^*$ on a 2D Grid)

A grid-based character navigation engine that computes shortest paths around obstacles and demonstrates how the **$A^*$ (A-Star)** heuristic search reduces explored nodes compared to uninformed Dijkstra search.

## How It Works
- **Grid Representation (`GridMap`):** Models a 2D tile map where `0` is walkable terrain and `1` is an impassable obstacle, supporting 4-directional movement.
- **Baseline Search (`dijkstra_grid`):** Expands outward uniformly in all directions ($f(n) = g(n)$), guaranteeing the shortest path at the cost of exploring unnecessary tiles.
- **$A^*$ Optimization (`astar_grid`):** Guides exploration toward the target using the **Manhattan distance** heuristic $h(n) = \vert{}x_1 - x_2\vert{} + \vert{}y_1 - y_2\vert{}$, minimizing $f(n) = g(n) + h(n)$.

## Project Structure
```text
├── pathfinding.py        # GridMap, Dijkstra baseline, A* search, and ASCII visualizer
├── test_pathfinding.py   # Unit tests verifying optimality and unreachable goals
└── README.md             # Project documentation and usage guide