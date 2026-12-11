"""Minimum Spanning Tree Blitz: fastest exact MST solver.

Reads the only file in /input (<id>.in): first line "n m", then m lines
"u v w" (0-based endpoints, 0 <= w < 2^62). Writes one line to
/output/<id>.out: the exact MST total weight, or -1 if disconnected
(a single vertex answers 0).

Algorithm: Kruskal. The whole input is parsed in C via
``list(map(int, data.split()))`` and split into strided endpoint/weight
lists. Edges are ordered by sorting bare indices with
``sorted(range(m), key=ws.__getitem__)`` -- the key extraction and the
integer comparisons both run in C, which benchmarks faster than sorting
(w, u, v) tuples, packed single-integer keys, weight tokens as bytes,
or a heap-based Prim (adjacency building and heap pushes are Python-level
work per edge). Union-find uses iterative path halving with union by
size, inlined in the scan loop; the scan stops as soon as n-1 edges are
taken, so connected graphs never look at the heavy tail, and self-loops
are rejected naturally because both ends resolve to the same root.
Weights and the total are exact Python integers throughout.

Two shapes skip the sort entirely. With m == n-1 edges (a chain, a star)
the graph is either already a tree -- answer ``sum(ws)``, summed in C --
or it contains a cycle/self-loop, leaving too few edges to connect n
vertices, so the answer is -1; one unsorted union-find pass decides.
With all weights equal (one C-level ``ws.count`` pass to check) every
spanning tree has the same total, so an unsorted scan suffices and the
answer is ``w * (n - 1)``. Locally these cut chain/star inputs by ~40%
and equal-weight inputs by ~10%, for a single extra comparison (tree)
or one C pass (equal weights) on general inputs.
"""

from os import listdir


def solve(data):
    vals = list(map(int, data.split()))
    n = vals[0]
    if n == 1:
        return 0
    m = vals[1]
    if m < n - 1:
        return -1
    us = vals[2::3]
    vs = vals[3::3]
    ws = vals[4::3]
    if m == n - 1:
        # Tree-shaped input: no sort needed. Acyclic with n-1 edges means
        # connected, so the MST is every edge; any cycle or self-loop
        # leaves too few edges to connect n vertices.
        parent = list(range(n))
        size = [1] * n
        for u, v in zip(us, vs):
            ru = u
            while parent[ru] != ru:
                parent[ru] = parent[parent[ru]]
                ru = parent[ru]
            rv = v
            while parent[rv] != rv:
                parent[rv] = parent[parent[rv]]
                rv = parent[rv]
            if ru == rv:
                return -1
            if size[ru] < size[rv]:
                ru, rv = rv, ru
            parent[rv] = ru
            size[ru] += size[rv]
        return sum(ws)
    if ws.count(ws[0]) == m:
        # All weights equal: any spanning tree is minimum, so scan in
        # input order instead of sorting.
        parent = list(range(n))
        size = [1] * n
        need = n - 1
        for u, v in zip(us, vs):
            ru = u
            while parent[ru] != ru:
                parent[ru] = parent[parent[ru]]
                ru = parent[ru]
            rv = v
            while parent[rv] != rv:
                parent[rv] = parent[parent[rv]]
                rv = parent[rv]
            if ru != rv:
                if size[ru] < size[rv]:
                    ru, rv = rv, ru
                parent[rv] = ru
                size[ru] += size[rv]
                need -= 1
                if not need:
                    return ws[0] * (n - 1)
        return -1
    order = sorted(range(m), key=ws.__getitem__)
    parent = list(range(n))
    size = [1] * n
    total = 0
    need = n - 1
    for i in order:
        u = us[i]
        v = vs[i]
        ru = u
        while parent[ru] != ru:
            parent[ru] = parent[parent[ru]]
            ru = parent[ru]
        rv = v
        while parent[rv] != rv:
            parent[rv] = parent[parent[rv]]
            rv = parent[rv]
        if ru != rv:
            if size[ru] < size[rv]:
                ru, rv = rv, ru
            parent[rv] = ru
            size[ru] += size[rv]
            total += ws[i]
            need -= 1
            if not need:
                return total
    return -1


def main():
    try:
        name = listdir("/input")[0]
        in_path = "/input/" + name
        out_path = "/output/" + name.rsplit(".", 1)[0] + ".out"
    except OSError:
        # Local fallback only; grading always provides /input and /output.
        name = listdir("input")[0]
        in_path = "input/" + name
        out_path = "output/" + name.rsplit(".", 1)[0] + ".out"
    with open(in_path, "rb") as f:
        answer = solve(f.read())
    with open(out_path, "w") as f:
        f.write(str(answer) + "\n")


if __name__ == "__main__":
    main()
