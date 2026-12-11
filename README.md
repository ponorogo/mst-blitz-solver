# Minimum Spanning Tree Blitz: Fastest Solver Wins

[![make.fun · u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/ponorogo/mst-blitz-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/ponorogo/mst-blitz-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)

An entry for the make.fun bounty "Minimum Spanning Tree Blitz: Fastest Solver Wins": an exact minimum-spanning-tree solver in Python. It reads the only file in `/input` (`<id>.in`: first line `n m`, then `m` lines `u v w` with 0-based endpoints and `0 <= w < 2^62`, up to 50,000 vertices and 100,000 edges) and writes one line to `/output/<id>.out`: the exact MST total weight, or `-1` when the graph is disconnected. A single vertex answers `0`.

## Approach

Kruskal's algorithm, tuned so the heavy work runs in C:

- The whole input is parsed with `list(map(int, data.split()))`, then split into strided endpoint/weight lists (`vals[2::3]`, `vals[3::3]`, `vals[4::3]`).
- Edges are ordered by sorting bare indices — `sorted(range(m), key=ws.__getitem__)` — so key extraction and integer comparisons stay in C. In local benchmarks on graphs shaped like the hidden suite (dense 390-vertex complete graph, many equal weights, long chain, star, disconnected, loops/repeated edges, 50k/100k sparse), this beat sorting `(w, u, v)` tuples, packed single-integer edge keys, sorting weight tokens as bytes, component-label small-to-large merging, and heap-based Prim.
- Union-find is iterative path halving with union by size, inlined in the scan loop. The scan stops the moment `n-1` edges are taken, so connected graphs never touch the heavy tail; self-loops reject themselves (both ends resolve to the same root); `m < n-1` answers `-1` immediately.
- Two shapes skip the sort entirely. With `m == n-1` edges (chain, star) the graph is either already a tree — answer `sum(ws)`, summed in C — or contains a cycle/self-loop and cannot connect `n` vertices (`-1`); one unsorted union-find pass decides (~40% faster locally on chain/star). With all weights equal (checked with one C-level `ws.count` pass) every spanning tree has the same total, so an unsorted scan answers `w * (n-1)` (~10% faster on equal-weight inputs, for one C pass of overhead otherwise).
- Weights and the total are exact Python integers end to end, so answers past 2^63 print in full.

## Run

```sh
python3 main.py
```

With `/input/<id>.in` present it writes `/output/<id>.out`. For local runs without those directories, it falls back to `./input/` and `./output/`.

## Requirements

Python 3.13, standard library only. No dependencies, no network access.

## License

MIT
