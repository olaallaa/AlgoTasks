# Hybrid Sort: Find the Cutoff

Merge sort that switches to insertion sort once a subarray has `k` or fewer
elements. This repo implements it, tests it, and measures which `k` is fastest.

## Layout

| Path | What it is |
|---|---|
| `hybrid_sort.py` | `hybrid_sort(a, k)` (in place), `hybrid_sorted(a, k)` (copy), `insertion_sort_range` |
| `tests/test_hybrid_sort.py` | Unit tests: edge cases, duplicates, stability, every cutoff, vs. `sorted()` |
| `benchmark.py` | Sweeps `k` over three input types and three sizes; writes `results/` |
| `cpp/benchmark.cpp` | Same algorithm in C++ to see how the best `k` changes with language |
| `results/` | `cutoff_results.csv`, `cutoff_analysis.png`, `cpp_results.txt` |

## Run it

```bash
pip install matplotlib                 # only needed for the plot
python3 -m unittest discover -s tests -v
python3 benchmark.py                   # ~1-2 min; add --quick for a fast pass

g++ -O2 -std=c++17 -o cpp/benchmark cpp/benchmark.cpp && ./cpp/benchmark
```

## How the algorithm works

`k = 1` is pure merge sort and `k >= n` is pure insertion sort, so one parameter
sweeps between the two. The merge step copies only the left half into a scratch
buffer, uses `<=` so the sort is stable, and skips the merge entirely when
`a[mid-1] <= a[mid]` (the halves are already in order).

## Method

- Input types: random permutation, nearly sorted (1% random swaps), reverse sorted.
- Sizes: n = 1,000 / 10,000 / 50,000 (Python); 10^4 / 10^5 / 10^6 (C++, random).
- `k` in {1, 2, 4, 8, 12, 16, 24, 32, 48, 64, 96, 128, 192, 256, 512}.
- Time is the median of 9 runs (5 for the largest n), with GC disabled; every run
  is checked against `sorted()`. A `k` counts as "as good as the best" if its time
  is within 5% of the minimum, because the minimum alone is noisy.

## Results

| Language | Input | Best k | Near-optimal range | Speedup vs. merge sort |
|---|---|---|---|---|
| Python | random | 12-16 | 8-24 | 1.3-1.4x (2.4x at n=1,000) |
| Python | reverse | 8-12 | 8-16 | 1.3-1.5x |
| Python | nearly sorted | 192-256 | 32-512 | 1.4x (2.9x at n=1,000) |
| C++ | random, n=10^5 | 192 | 24-256 | 1.45x |
| C++ | random, n=10^6 | 96 | 16-192 | 1.14x |

**Recommendation:** k around 16 in Python and around 64 in C++. The curve is a
wide, flat valley, so anything in the near-optimal range is within about 5% of
the best. Going too high is much worse than going too low: at k = 512 Python is
3-4x *slower than pure merge sort* on random data and up to 12x slower on
reverse data.

## Why a cutoff helps, and why it stops helping

Insertion sort costs about n^2/4 shifts on random data; merge sort costs about
n log n comparisons plus recursion and copying overhead. For tiny ranges the
quadratic term is small and the overhead dominates, so insertion sort wins. As
the range grows, the quadratic term overtakes the overhead and the gain turns
into a loss, which gives the U-shaped curves in `results/cutoff_analysis.png`.

The best k was lower in Python (about 16) than in C++ (about 64). A likely
reason, which this project did not test, is that C++ executes the inner shift
loop at a tiny, predictable cost, while Python pays full interpreter cost for
every shift, so the quadratic term starts to hurt earlier. Nearly sorted data
pushes the best k up because insertion sort runs in close to O(n) on such blocks.

## Limitations

- Python timings are noisy at small n (see the jagged `n = 1,000` curves).
- The C++ run covers random input only.
- Results are from one machine; the best k will shift on other hardware.
