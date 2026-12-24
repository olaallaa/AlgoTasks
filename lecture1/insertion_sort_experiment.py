import random
import time
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

random.seed(42)

# ---------- Step 1: Implement ----------
def insertion_sort(a):
    """Plain version used for timing."""
    for i in range(1, len(a)):
        key = a[i]
        j = i - 1
        while j >= 0 and a[j] > key:
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = key

def insertion_sort_counted(a):
    """Same algorithm, but counts key comparisons and element shifts."""
    comparisons = shifts = 0
    for i in range(1, len(a)):
        key = a[i]
        j = i - 1
        while j >= 0:
            comparisons += 1
            if a[j] > key:
                a[j + 1] = a[j]
                shifts += 1
                j -= 1
            else:
                break
        a[j + 1] = key
    return comparisons, shifts

def merge_sort(a):
    """Returns (sorted_list, comparisons)."""
    if len(a) <= 1:
        return a, 0
    mid = len(a) // 2
    left, cl = merge_sort(a[:mid])
    right, cr = merge_sort(a[mid:])
    out, i, j, c = [], 0, 0, 0
    while i < len(left) and j < len(right):
        c += 1
        if left[i] <= right[j]:
            out.append(left[i]); i += 1
        else:
            out.append(right[j]); j += 1
    out.extend(left[i:]); out.extend(right[j:])
    return out, cl + cr + c

# ---------- Step 2: Experiment ----------
SIZES = [100, 250, 500, 1000, 1500, 2000, 3000, 4000, 5000]
REPEATS = 5

def make_input(kind, n):
    if kind == "sorted":
        return list(range(n))
    if kind == "reverse":
        return list(range(n, 0, -1))
    return random.sample(range(n * 10), n)

def best_time(fn, data):
    best = float("inf")
    for _ in range(REPEATS):
        a = data[:]
        t0 = time.perf_counter()
        fn(a)
        best = min(best, time.perf_counter() - t0)
    return best

rows = []
for kind in ("sorted", "reverse", "random"):
    for n in SIZES:
        data = make_input(kind, n)
        t_ins = best_time(insertion_sort, data)
        t_mrg = best_time(lambda a: merge_sort(a), data)
        comps, shifts = insertion_sort_counted(data[:])
        _, mcomps = merge_sort(data[:])
        rows.append(dict(input=kind, n=n, ins_time=t_ins, merge_time=t_mrg,
                         ins_comparisons=comps, ins_shifts=shifts,
                         merge_comparisons=mcomps))
        print(f"{kind:8s} n={n:5d}  ins={t_ins*1000:9.2f} ms  merge={t_mrg*1000:7.2f} ms  "
              f"cmp={comps:9d}  shifts={shifts:9d}  merge_cmp={mcomps}")

with open("results.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys())
    w.writeheader(); w.writerows(rows)

# ---------- Step 3: Analyze ----------
def series(kind, key):
    r = [x for x in rows if x["input"] == kind]
    return [x["n"] for x in r], [x[key] for x in r]

fig, axes = plt.subplots(1, 3, figsize=(16, 4.6))
colors = {"sorted": "#16a34a", "reverse": "#dc2626", "random": "#2563eb"}

# (a) running time for all three inputs
ax = axes[0]
for kind in colors:
    ns, ts = series(kind, "ins_time")
    ax.plot(ns, ts, "o-", label=kind, color=colors[kind])
ax.set_title("Insertion sort running time")
ax.set_xlabel("n"); ax.set_ylabel("seconds"); ax.legend(); ax.grid(alpha=.3)

# (b) measured vs O(n) fit (sorted) and O(n^2) fit (reverse), scaled to last point
ax = axes[1]
ns, t_sorted = series("sorted", "ins_time")
_, t_rev = series("reverse", "ins_time")
c_lin = t_sorted[-1] / ns[-1]
c_quad = t_rev[-1] / ns[-1] ** 2
ax.plot(ns, t_sorted, "o", color=colors["sorted"], label="sorted (measured)")
ax.plot(ns, [c_lin * n for n in ns], "--", color=colors["sorted"], label="c·n")
ax.plot(ns, t_rev, "s", color=colors["reverse"], label="reverse (measured)")
ax.plot(ns, [c_quad * n * n for n in ns], "--", color=colors["reverse"], label="c·n²")
ax.set_title("Measured vs. O(n) and O(n²) fits")
ax.set_xlabel("n"); ax.set_ylabel("seconds"); ax.legend(); ax.grid(alpha=.3)

# (c) log-log: slope ≈ exponent
ax = axes[2]
for kind in colors:
    ns, ts = series(kind, "ins_time")
    ax.loglog(ns, ts, "o-", label=kind, color=colors[kind])
ns, mt = series("random", "merge_time")
ax.loglog(ns, mt, "^-", label="merge sort (random)", color="#7c3aed")
ax.set_title("Log–log view (slope ≈ exponent)")
ax.set_xlabel("n"); ax.set_ylabel("seconds"); ax.legend(); ax.grid(alpha=.3, which="both")

plt.tight_layout()
plt.savefig("running_time_analysis.png", dpi=150)

# Estimated exponent from log-log slope between smallest and largest n
import math
print("\nEstimated growth exponents (log-log slope, n=%d -> %d):" % (SIZES[0], SIZES[-1]))
for kind in ("sorted", "reverse", "random"):
    ns, ts = series(kind, "ins_time")
    k = math.log(ts[-1] / ts[0]) / math.log(ns[-1] / ns[0])
    print(f"  insertion sort, {kind:8s}: {k:.2f}")
ns, mt = series("random", "merge_time")
print(f"  merge sort,     random  : {math.log(mt[-1]/mt[0]) / math.log(ns[-1]/ns[0]):.2f}")

# Sanity check on counts
n = 5000
r = {x["input"]: x for x in rows if x["n"] == n}
print("\nChecks at n=5000:")
print("  sorted comparisons  =", r["sorted"]["ins_comparisons"], "(expected n-1 =", n - 1, ")")
print("  reverse shifts      =", r["reverse"]["ins_shifts"], "(expected n(n-1)/2 =", n * (n - 1) // 2, ")")
print("  random shifts       =", r["random"]["ins_shifts"], "(expected ~ n²/4 =", n * n // 4, ")")
