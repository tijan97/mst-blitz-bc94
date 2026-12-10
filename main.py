"""Minimum Spanning Tree solver (Kruskal + union-find), optimised for speed.

Reads the graph from /input/<id>.in (the only file in /input) and writes
the MST total weight, or -1 when the graph is not connected, to
/output/<id>.out.

Exact integer arithmetic throughout: weights go up to 2**62 - 1 and totals
can pass 2**63, so no floats anywhere.

Speed notes (CPU time is the ranking metric, caps ~1.05-1.28 s/test):
- Parse with C-level bytes.split + map(int, ...) consumed lazily.
- Edges are packed into one int each, (w << 34) | (u << 17) | v. Since
  n <= 50000 < 2**16, 17 bits per endpoint never overlap the weight in
  the high bits, so sorting the packed ints orders edges by weight
  (ties by u, then v) with a single fast integer comparison per pair
  instead of tuple compares -- measurably faster than (w, u, v) tuples.
- Union-find is iterative with path halving and union by size (no
  recursion: a long chain would blow Python's recursion limit), inlined
  in the scan loop; the scan stops as soon as n - 1 tree edges are taken.
- Loops (u == v) are skipped before any find.
"""

import os

INPUT_DIR = "/input"
OUTPUT_DIR = "/output"


def main():
    names = os.listdir(INPUT_DIR)
    name = names[0]
    stem = name[:-3] if name.endswith(".in") else name
    with open(os.path.join(INPUT_DIR, name), "rb") as f:
        data = f.read().split()
    it = map(int, data)
    n = next(it)
    next(it)  # m, not needed beyond the triples below
    # Pack each edge into a single int: weight in the high bits, then the
    # two endpoints. Sorting these sorts by weight first.
    edges = [(w << 34) | (u << 17) | v for u, v, w in zip(it, it, it)]
    edges.sort()
    parent = list(range(n))
    size = [1] * n
    total = 0
    taken = 0
    need = n - 1
    for e in edges:
        w = e >> 34
        u = (e >> 17) & 131071
        v = e & 131071
        if u == v:
            continue
        # find(u) with path halving
        while parent[u] != u:
            parent[u] = parent[parent[u]]
            u = parent[u]
        ru = u
        # find(v) with path halving
        while parent[v] != v:
            parent[v] = parent[parent[v]]
            v = parent[v]
        if ru != v:
            if size[ru] < size[v]:
                ru, v = v, ru
            parent[v] = ru
            size[ru] += size[v]
            total += w
            taken += 1
            if taken == need:
                break
    ans = total if taken == need else -1
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    with open(os.path.join(OUTPUT_DIR, stem + ".out"), "w") as f:
        f.write(str(ans))
        f.write("\n")


if __name__ == "__main__":
    main()
