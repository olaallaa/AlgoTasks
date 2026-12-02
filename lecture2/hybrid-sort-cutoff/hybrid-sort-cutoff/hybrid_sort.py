"""Hybrid merge sort / insertion sort.

Top-down merge sort that hands any subarray of size <= k to insertion sort.
  k = 1       -> pure merge sort (size-1 ranges are trivially sorted)
  k >= len(a) -> pure insertion sort
"""
from typing import List, MutableSequence


def insertion_sort_range(a: MutableSequence, lo: int, hi: int) -> None:
    """Sort a[lo:hi] in place (hi exclusive)."""
    for i in range(lo + 1, hi):
        key = a[i]
        j = i - 1
        while j >= lo and a[j] > key:
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = key


def _merge(a, aux, lo, mid, hi):
    """Merge sorted a[lo:mid] and a[mid:hi]; aux is scratch space."""
    # Skip the merge entirely if the halves are already in order.
    if a[mid - 1] <= a[mid]:
        return
    aux[lo:mid] = a[lo:mid]          # only the left half needs copying
    i, j, k = lo, mid, lo
    while i < mid and j < hi:
        if aux[i] <= a[j]:           # <= keeps the sort stable
            a[k] = aux[i]
            i += 1
        else:
            a[k] = a[j]
            j += 1
        k += 1
    while i < mid:                   # leftover left-half items; right-half
        a[k] = aux[i]                # leftovers are already in place
        i += 1
        k += 1


def _sort(a, aux, lo, hi, k):
    if hi - lo <= k:
        insertion_sort_range(a, lo, hi)
        return
    mid = (lo + hi) // 2
    _sort(a, aux, lo, mid, k)
    _sort(a, aux, mid, hi, k)
    _merge(a, aux, lo, mid, hi)


def hybrid_sort(a: MutableSequence, k: int = 32) -> None:
    """Sort list `a` in place using merge sort with insertion-sort cutoff k."""
    if k < 1:
        raise ValueError("cutoff k must be >= 1")
    n = len(a)
    if n < 2:
        return
    _sort(a, list(a), 0, n, k)


def hybrid_sorted(a, k: int = 32) -> List:
    """Return a new sorted list; the input is left untouched."""
    out = list(a)
    hybrid_sort(out, k)
    return out
