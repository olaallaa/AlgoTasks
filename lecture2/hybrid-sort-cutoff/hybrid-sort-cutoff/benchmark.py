"""Find the best insertion-sort cutoff k for hybrid_sort.

Usage:  python3 benchmark.py            (full run, ~1-2 minutes)
        python3 benchmark.py --quick    (smaller sizes, a few seconds)

Writes results/cutoff_results.csv and results/cutoff_analysis.png.
"""
import csv
import gc
import random
import statistics
import sys
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from hybrid_sort import hybrid_sort

QUICK = "--quick" in sys.argv
SIZES = [1_000, 5_000] if QUICK else [1_000, 10_000, 50_000]
KS = [1, 2, 4, 8, 12, 16, 24, 32, 48, 64, 96, 128, 192, 256, 512]
KINDS = ["random", "nearly_sorted", "reverse"]
PLATEAU = 0.05   # a k is "as good as the best" if within 5% of the minimum


def make(kind, n, rng):
    if kind == "random":
        return rng.sample(range(10 * n), n)
    if kind == "reverse":
        return list(range(n, 0, -1))
    a = list(range(n))                       # nearly sorted: 1% random swaps
    for _ in range(max(1, n // 100)):
        i, j = rng.randrange(n), rng.randrange(n)
        a[i], a[j] = a[j], a[i]
    return a


def timeit(data, k, repeats):
    gc.disable()
    times = []
    for _ in range(repeats):
        a = data[:]
        t0 = time.perf_counter()
        hybrid_sort(a, k)
        times.append(time.perf_counter() - t0)
    gc.enable()
    assert a == sorted(data)                 # correctness guard
    return statistics.median(times)


def main():
    rng = random.Random(2026)
    rows = []
    for kind in KINDS:
        for n in SIZES:
            data = make(kind, n, rng)
            repeats = 9 if n <= 10_000 else 5
            for k in KS:
                t = timeit(data, k, repeats)
                rows.append(dict(input=kind, n=n, k=k, seconds=t))
            best = min((r for r in rows if r["input"] == kind and r["n"] == n),
                       key=lambda r: r["seconds"])
            print(f"{kind:14s} n={n:6d} best k={best['k']:4d}  "
                  f"({best['seconds']*1000:8.2f} ms)", flush=True)

    with open("results/cutoff_results.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["input", "n", "k", "seconds"])
        w.writeheader()
        w.writerows(rows)

    # ---- summary: best k and the plateau of near-optimal k ----
    print("\nSummary (best k | k values within 5% of best | speedup vs pure merge sort)")
    summary = []
    for kind in KINDS:
        for n in SIZES:
            r = [x for x in rows if x["input"] == kind and x["n"] == n]
            tmin = min(x["seconds"] for x in r)
            t_merge = next(x["seconds"] for x in r if x["k"] == 1)
            plateau = [x["k"] for x in r if x["seconds"] <= tmin * (1 + PLATEAU)]
            bestk = next(x["k"] for x in r if x["seconds"] == tmin)
            summary.append((kind, n, bestk, plateau, t_merge / tmin))
            print(f"{kind:14s} n={n:6d}  best k={bestk:4d}  "
                  f"plateau={min(plateau)}-{max(plateau)}  speedup={t_merge/tmin:.2f}x")

    # ---- plot: time relative to k=1 (pure merge sort) ----
    fig, axes = plt.subplots(1, len(KINDS), figsize=(16, 4.4), sharey=False)
    for ax, kind in zip(axes, KINDS):
        for n in SIZES:
            r = [x for x in rows if x["input"] == kind and x["n"] == n]
            base = next(x["seconds"] for x in r if x["k"] == 1)
            ax.plot([x["k"] for x in r], [x["seconds"] / base for x in r],
                    "o-", ms=4, label=f"n = {n:,}")
        ax.axhline(1.0, color="gray", lw=.8, ls=":")
        ax.set_xscale("log", base=2)
        ax.set_xlabel("cutoff k (insertion sort for ranges ≤ k)")
        ax.set_ylabel("time relative to pure merge sort (k = 1)")
        ax.set_title(kind.replace("_", " "))
        ax.grid(alpha=.3, which="both")
        ax.legend()
    plt.tight_layout()
    plt.savefig("results/cutoff_analysis.png", dpi=150)


if __name__ == "__main__":
    main()
