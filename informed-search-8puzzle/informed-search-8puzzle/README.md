# Informed Search: the 8-Puzzle with A*

**Application chosen:** Puzzles (8-puzzle, 15-puzzle and Rubik's cube solvers).
**Question:** A* uses a heuristic to guess how far the goal is. How much does a better guess help?

## Files

| Path | What it is |
|---|---|
| `puzzle.py` | The 8-puzzle, four heuristics, A* search, and a command-line solver |
| `tests/test_puzzle.py` | 11 unit tests (they check the heuristics against the exact answer for all 181,440 states) |
| `benchmark.py` | Compares the heuristics on many puzzles |
| `results/` | `heuristic_results.csv`, `heuristic_comparison.png` |

## Run it

```bash
python3 -m unittest discover -s tests -v             # about 20 seconds
python3 puzzle.py 8 6 7 2 5 4 3 0 1                  # hardest puzzle, 31 moves (0 = empty square)
python3 puzzle.py 8 6 7 2 5 4 3 0 1 linear           # choose the heuristic
pip install matplotlib && python3 benchmark.py       # about 1-2 minutes
```

## The four heuristics

| Name | Guess for "moves left" |
|---|---|
| `zero` | 0. No information. A* becomes uniform-cost search. |
| `misplaced` | The number of tiles that are not on their goal square. |
| `manhattan` | For each tile, the rows and columns it is away from its goal square, added up. |
| `linear` | Manhattan, plus 2 for each tile that must leave its row or column so that two tiles can pass each other. |

All four never guess too high (admissible) and never drop by more than 1 per move
(consistent). So A* always finds a shortest solution. The tests prove this: they compare
every heuristic with the true distance of every reachable state.

## Results

**100 random solvable puzzles** (average shortest solution: 22.4 moves):

| Heuristic | Nodes expanded | Biggest open list | Time |
|---|---:|---:|---:|
| misplaced | 11,138 | 5,474 | 52 ms |
| manhattan | 783 | 458 | 3.1 ms |
| linear | 409 | 250 | 4.2 ms |

**By puzzle difficulty** (mean nodes expanded; 15 puzzles per row):

| Moves needed | zero | misplaced | manhattan | linear |
|---:|---:|---:|---:|---:|
| 6.0 | 89 | 8 | 7 | 7 |
| 9.9 | 602 | 28 | 13 | 13 |
| 13.3 | 3,316 | 152 | 45 | 30 |
| 15.3 | 13,481 | 559 | 93 | 56 |
| 19.2 | 50,921 | 2,957 | 347 | 176 |
| 19.3 | 46,883 | 3,260 | 305 | 163 |

(The last two rows are almost the same difficulty. A random walk of 26 moves often
walks back over itself, so it is not harder than a walk of 22.)

## What this shows

- A better heuristic helps a lot. Misplaced tiles to Manhattan: about **14 times fewer nodes**
  and 17 times faster on typical puzzles. With no heuristic at all, search needs 70 to 150 times
  more nodes than Manhattan on puzzles of 13 to 19 moves.
- Every optimal answer was the same for all heuristics. Only the amount of work changed.
- **More nodes saved is not always more time saved.** Linear conflict expands about half as many
  nodes as Manhattan, but each node costs more to evaluate, so in Python it is about 35% slower
  on typical puzzles. In these tests it never won on time, even on the hardest groups. It might win
  on harder puzzles, but I did not test that.
- The nodes saved also mean less memory: the open list is about 12 times smaller with Manhattan
  than with misplaced tiles.

## Limits

- Python timings only. A faster language would change the time results, but the node counts
  would stay the same.
- Only the 3x3 board. The 15-puzzle (4x4) is much bigger and needs stronger heuristics,
  such as pattern databases.
- 15 to 100 puzzles per experiment, one random seed. The averages are steady, but single
  puzzles vary a lot.
