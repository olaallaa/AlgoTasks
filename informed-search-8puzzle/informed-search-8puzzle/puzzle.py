"""8-puzzle solved with A* (informed search) and three heuristics.

A state is a tuple of 9 numbers, row by row. 0 is the empty square.
Goal:  1 2 3 / 4 5 6 / 7 8 0

Heuristics (all admissible AND consistent, so A* with a closed set is optimal):
  zero       h = 0                  -> A* becomes uniform-cost search (no information)
  misplaced  number of tiles not on their goal square
  manhattan  sum of each tile's row distance + column distance to its goal square
  linear     manhattan + 2 for every tile that must leave its row/column
             to let two tiles in conflict pass each other ("linear conflict")
"""
import heapq
import itertools
import math
import random
import sys
import time
from dataclasses import dataclass
from typing import Callable, Dict, List, Tuple

State = Tuple[int, ...]
GOAL: State = (1, 2, 3, 4, 5, 6, 7, 8, 0)
SIZE = 3

# Index of the empty square -> indexes it can swap with.
MOVES: List[List[int]] = []
for _i in range(SIZE * SIZE):
    _r, _c = divmod(_i, SIZE)
    MOVES.append([rr * SIZE + cc for rr, cc in ((_r - 1, _c), (_r + 1, _c), (_r, _c - 1), (_r, _c + 1))
                  if 0 <= rr < SIZE and 0 <= cc < SIZE])

GOAL_POS = {tile: divmod(i, SIZE) for i, tile in enumerate(GOAL)}
# MD[tile][square] = Manhattan distance of `tile` standing on `square`
MD = [[0] * 9 for _ in range(9)]
for _t in range(1, 9):
    for _sq in range(9):
        _r, _c = divmod(_sq, SIZE)
        MD[_t][_sq] = abs(_r - GOAL_POS[_t][0]) + abs(_c - GOAL_POS[_t][1])


# ---------------------------------------------------------------- basics
def is_solvable(s: State) -> bool:
    """On a 3x3 board a state is solvable exactly when the number of inversions is even."""
    tiles = [t for t in s if t]
    inversions = sum(1 for i in range(len(tiles)) for j in range(i + 1, len(tiles)) if tiles[i] > tiles[j])
    return inversions % 2 == 0


def neighbors(s: State) -> List[State]:
    b = s.index(0)
    out = []
    for j in MOVES[b]:
        t = list(s)
        t[b], t[j] = t[j], 0
        out.append(tuple(t))
    return out


def validate(s: State) -> None:
    if sorted(s) != list(range(9)):
        raise ValueError("a state must contain each of 0..8 exactly once")


# ----------------------------------------------------------- heuristics
def h_zero(s: State) -> int:
    return 0


def h_misplaced(s: State) -> int:
    return sum(1 for i, t in enumerate(s) if t and t != GOAL[i])


def h_manhattan(s: State) -> int:
    return sum(MD[t][i] for i, t in enumerate(s) if t)


def _conflicts(line: List[int]) -> int:
    """Tiles (given by their goal index along this line) that sit in their goal line.
    Return how many must leave the line so the rest are in the right order."""
    k = len(line)
    if k < 2:
        return 0
    best = [1] * k                              # longest increasing subsequence
    for i in range(k):
        for j in range(i):
            if line[j] < line[i]:
                best[i] = max(best[i], best[j] + 1)
    return k - max(best)


def h_linear(s: State) -> int:
    h = h_manhattan(s)
    for r in range(SIZE):                       # rows
        line = [GOAL_POS[t][1] for t in s[r * SIZE:(r + 1) * SIZE] if t and GOAL_POS[t][0] == r]
        h += 2 * _conflicts(line)
    for c in range(SIZE):                       # columns
        line = [GOAL_POS[t][0] for t in s[c::SIZE] if t and GOAL_POS[t][1] == c]
        h += 2 * _conflicts(line)
    return h


HEURISTICS: Dict[str, Callable[[State], int]] = {
    "zero": h_zero, "misplaced": h_misplaced, "manhattan": h_manhattan, "linear": h_linear,
}


# ------------------------------------------------------------------ A*
@dataclass
class Result:
    path: List[State]        # start ... goal
    cost: int                # number of moves
    expanded: int            # nodes taken out of the open list and expanded
    generated: int           # nodes put into the open list
    max_open: int            # biggest size of the open list (memory use)
    seconds: float


def solve(start: State, heuristic: str = "manhattan") -> Result:
    validate(start)
    if not is_solvable(start):
        raise ValueError("this puzzle cannot be solved (odd number of inversions)")
    h = HEURISTICS[heuristic]
    t0 = time.perf_counter()
    tie = itertools.count()
    h0 = h(start)
    open_heap = [(h0, h0, next(tie), start)]    # (f, h, tie-breaker, state)
    g = {start: 0}
    parent: Dict[State, State] = {}
    closed = set()
    expanded = generated = 0
    max_open = 1
    while open_heap:
        _, _, _, s = heapq.heappop(open_heap)
        if s in closed:                         # old, worse copy of a state
            continue
        closed.add(s)
        expanded += 1
        if s == GOAL:
            path = [s]
            while path[-1] in parent:
                path.append(parent[path[-1]])
            path.reverse()
            return Result(path, len(path) - 1, expanded, generated, max_open,
                          time.perf_counter() - t0)
        gs = g[s] + 1
        for t in neighbors(s):
            if t in closed:
                continue
            if gs < g.get(t, math.inf):
                g[t] = gs
                parent[t] = s
                ht = h(t)
                heapq.heappush(open_heap, (gs + ht, ht, next(tie), t))
                generated += 1
        max_open = max(max_open, len(open_heap))
    raise RuntimeError("search ended without reaching the goal")   # cannot happen if solvable


# --------------------------------------------------------- helpers
def scramble(depth: int, rng: random.Random) -> State:
    """Random walk of `depth` moves from the goal (never undoing the last move)."""
    s, last = GOAL, None
    for _ in range(depth):
        options = [t for t in neighbors(s) if t != last]
        last, s = s, rng.choice(options)
    return s


def random_solvable(rng: random.Random) -> State:
    while True:
        tiles = list(range(9))
        rng.shuffle(tiles)
        s = tuple(tiles)
        if is_solvable(s):
            return s


def move_name(a: State, b: State) -> str:
    i, j = a.index(0), b.index(0)               # the blank goes from i to j; tile b[i] goes j -> i
    direction = {-SIZE: "down", SIZE: "up", -1: "right", 1: "left"}[j - i]
    return f"slide {b[i]} {direction}"


def board(s: State) -> str:
    return "\n".join(" ".join(str(t) if t else "_" for t in s[r * SIZE:(r + 1) * SIZE]) for r in range(SIZE))


def main(argv):
    if len(argv) not in (10, 11) or (len(argv) == 11 and argv[10] not in HEURISTICS):
        print("usage: python3 puzzle.py T1 T2 ... T9 [zero|misplaced|manhattan|linear]")
        print("example: python3 puzzle.py 8 6 7 2 5 4 3 0 1     (0 = empty square)")
        return 2
    try:
        start = tuple(int(x) for x in argv[1:10])
        res = solve(start, argv[10] if len(argv) == 11 else "manhattan")
    except ValueError as e:
        print(f"Error: {e}")
        return 1
    for step, state in enumerate(res.path):
        print(f"\nStep {step}" + (f": {move_name(res.path[step - 1], state)}" if step else ": start"))
        print(board(state))
    print(f"\nSolved in {res.cost} moves. Expanded {res.expanded} nodes, "
          f"generated {res.generated}, open list peak {res.max_open}, {res.seconds * 1000:.1f} ms.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
