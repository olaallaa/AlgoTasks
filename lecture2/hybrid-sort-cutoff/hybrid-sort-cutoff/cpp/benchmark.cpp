// C++ version of the cutoff experiment, for comparison with the Python results.
// Build:  g++ -O2 -std=c++17 -o cpp/benchmark cpp/benchmark.cpp
// Run:    ./cpp/benchmark
#include <algorithm>
#include <chrono>
#include <cstdio>
#include <numeric>
#include <random>
#include <vector>

static void insertion_sort(int* a, int lo, int hi) {
    for (int i = lo + 1; i < hi; ++i) {
        int key = a[i], j = i - 1;
        while (j >= lo && a[j] > key) { a[j + 1] = a[j]; --j; }
        a[j + 1] = key;
    }
}

static void merge(int* a, int* aux, int lo, int mid, int hi) {
    if (a[mid - 1] <= a[mid]) return;
    std::copy(a + lo, a + mid, aux + lo);
    int i = lo, j = mid, k = lo;
    while (i < mid && j < hi) a[k++] = (aux[i] <= a[j]) ? aux[i++] : a[j++];
    while (i < mid) a[k++] = aux[i++];
}

static void sort_rec(int* a, int* aux, int lo, int hi, int cutoff) {
    if (hi - lo <= cutoff) { insertion_sort(a, lo, hi); return; }
    int mid = lo + (hi - lo) / 2;
    sort_rec(a, aux, lo, mid, cutoff);
    sort_rec(a, aux, mid, hi, cutoff);
    merge(a, aux, lo, mid, hi);
}

static void hybrid_sort(std::vector<int>& v, int cutoff) {
    if (v.size() < 2) return;
    std::vector<int> aux(v);
    sort_rec(v.data(), aux.data(), 0, (int)v.size(), cutoff);
}

int main() {
    std::mt19937 rng(2026);
    const int ks[] = {1, 2, 4, 8, 12, 16, 24, 32, 48, 64, 96, 128, 192, 256, 512};
    for (int n : {10000, 100000, 1000000}) {
        std::vector<int> data(n);
        std::iota(data.begin(), data.end(), 0);
        std::shuffle(data.begin(), data.end(), rng);
        std::vector<double> best_times;
        int repeats = n >= 1000000 ? 5 : 15;
        double tmin = 1e18, t_merge = 0;
        std::vector<std::pair<int, double>> res;
        for (int k : ks) {
            double best = 1e18;
            for (int r = 0; r < repeats; ++r) {
                std::vector<int> v = data;
                auto t0 = std::chrono::steady_clock::now();
                hybrid_sort(v, k);
                auto t1 = std::chrono::steady_clock::now();
                best = std::min(best, std::chrono::duration<double>(t1 - t0).count());
                if (!std::is_sorted(v.begin(), v.end())) { std::puts("BUG"); return 1; }
            }
            res.push_back({k, best});
            tmin = std::min(tmin, best);
            if (k == 1) t_merge = best;
        }
        std::printf("n=%d  (ms per sort; * = within 5%% of best)\n", n);
        int bestk = 0;
        for (auto& [k, t] : res) {
            if (t == tmin) bestk = k;
            std::printf("  k=%4d  %9.3f ms %s\n", k, t * 1000, t <= tmin * 1.05 ? "*" : "");
        }
        std::printf("  -> best k=%d, speedup vs pure merge sort = %.2fx\n\n", bestk, t_merge / tmin);
    }
}
