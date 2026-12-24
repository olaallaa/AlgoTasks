"""How much does a better heuristic help A* on the 8-puzzle?

Usage:  python3 benchmark.py            (about 1-2 minutes)
        python3 benchmark.py --quick    (fewer puzzles)

Writes results/heuristic_results.csv and results/heuristic_comparison.png.
"""
import csv
import random
import statistics
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from puzzle import HEURISTICS, random_solvable, scramble, solve

QUICK = "--quick" in sys.argv
PER_GROUP = 6 if QUICK else 15
SCRAMBLES = [6, 10, 14, 18, 22, 26]
NAMES = list(HEURISTICS)                                  # zero, misplaced, manhattan, linear
COLORS = {"zero": "#6b7280", "misplaced": "#dc2626", "manhattan": "#0d9488", "linear": "#4f46e5"}
LABELS = {"zero": "no heuristic (h = 0)", "misplaced": "misplaced tiles",
          "manhattan": "Manhattan distance", "linear": "Manhattan + linear conflict"}


def main():
    rng = random.Random(2026)
    rows = []

    # ---- Experiment 1: puzzles grouped by how far they were scrambled ----
    for depth in SCRAMBLES:
        states = [scramble(depth, rng) for _ in range(PER_GROUP)]
        for name in NAMES:
            res = [solve(s, name) for s in states]
            rows.append(dict(experiment="by_scramble", group=depth, heuristic=name, puzzles=len(states),
                             mean_cost=statistics.mean(r.cost for r in res),
                             mean_expanded=statistics.mean(r.expanded for r in res),
                             mean_generated=statistics.mean(r.generated for r in res),
                             mean_max_open=statistics.mean(r.max_open for r in res),
                             mean_ms=1000 * statistics.mean(r.seconds for r in res)))
        costs = {name: [solve(s, name).cost for s in states] for name in ("manhattan", "linear")}
        assert costs["manhattan"] == costs["linear"]       # same optimal answers
        print(f"scramble {depth:2d} done", flush=True)

    # ---- Experiment 2: uniformly random solvable puzzles (typical optimal length ~22) ----
    n_random = 30 if QUICK else 100
    states = [random_solvable(rng) for _ in range(n_random)]
    for name in ("misplaced", "manhattan", "linear"):
        res = [solve(s, name) for s in states]
        rows.append(dict(experiment="uniform_random", group=n_random, heuristic=name, puzzles=n_random,
                         mean_cost=statistics.mean(r.cost for r in res),
                         mean_expanded=statistics.mean(r.expanded for r in res),
                         mean_generated=statistics.mean(r.generated for r in res),
                         mean_max_open=statistics.mean(r.max_open for r in res),
                         mean_ms=1000 * statistics.mean(r.seconds for r in res)))
        print(f"random {name:10s} done", flush=True)

    with open("results/heuristic_results.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    print("\nUniform random solvable puzzles (%d):" % n_random)
    for r in rows:
        if r["experiment"] == "uniform_random":
            print(f"  {r['heuristic']:10s} cost={r['mean_cost']:.1f}  expanded={r['mean_expanded']:9.0f}  "
                  f"open peak={r['mean_max_open']:8.0f}  time={r['mean_ms']:8.1f} ms")
    print("\nBy scramble depth (mean nodes expanded):")
    print("  depth  cost  " + "  ".join(f"{n:>10s}" for n in NAMES))
    for d in SCRAMBLES:
        g = {r["heuristic"]: r for r in rows if r["experiment"] == "by_scramble" and r["group"] == d}
        print(f"  {d:5d}  {g['zero']['mean_cost']:4.1f}  " + "  ".join(f"{g[n]['mean_expanded']:10.0f}" for n in NAMES))

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.6))
    for ax, key, ylabel in ((axes[0], "mean_expanded", "mean nodes expanded (log scale)"),
                            (axes[1], "mean_ms", "mean time in ms (log scale)")):
        for name in NAMES:
            pts = [r for r in rows if r["experiment"] == "by_scramble" and r["heuristic"] == name]
            ax.plot([r["mean_cost"] for r in pts], [r[key] for r in pts], "o-",
                    color=COLORS[name], label=LABELS[name])
        ax.set_yscale("log")
        ax.set_xlabel("optimal solution length (moves)")
        ax.set_ylabel(ylabel)
        ax.grid(alpha=.3, which="both")
        ax.legend()
    axes[0].set_title("Search effort of A* on the 8-puzzle")
    axes[1].set_title("Running time (Python)")
    plt.tight_layout()
    plt.savefig("results/heuristic_comparison.png", dpi=150)


if __name__ == "__main__":
    main()
