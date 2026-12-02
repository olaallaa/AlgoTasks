# Dependency Cycle Detector

A static analysis tool that parses Python codebases, constructs a directed import dependency graph, and detects circular imports using a three-color Depth-First Search (DFS) algorithm.

## How It Works
1. **AST Parsing:** Scans `.py` files using Python's built-in `ast` module to extract `import` and `from ... import` statements without executing code.
2. **Directed Graph:** Models modules as vertices and import statements as directed edges (`A -> B` means `A` imports `B`).
3. **Three-Color DFS:**
   - `WHITE` (0): Unvisited module.
   - `GRAY` (1): Module currently active on the recursion call stack.
   - `BLACK` (2): Module and all its dependencies fully explored.
   - Reaching a `GRAY` vertex identifies a **back edge**, revealing an exact circular dependency chain.
4. **Fix Suggestion (Extension):** Recommends which import edge to break based on module coupling (in-degree).

## Project Structure
```text
├── cycle_detector.py        # AST parser, directed graph, 3-color DFS, and fix recommender
├── test_cycle_detector.py   # Unit tests for cyclic, acyclic, and file-based graphs
└── README.md                # Documentation and usage instructions