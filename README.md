# 32 Road Networks: Fastest Python Shortest Paths

[![make.fun](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/huttey/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/huttey/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

Entry for the make.fun bounty `u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5`:
for each of up to 32 directed road maps, report how many nodes are reachable
from the nearest hub and the sum of those shortest distances. Lowest CPU
time wins. Referral: https://make.fun/r/rsq9xkyh

## Approach

`main.py` reads the `.in` file from the input directory (`MAKEFUN_INPUT_DIR`,
default `/input`) and writes the matching `.out` file to the output directory
(`MAKEFUN_OUTPUT_DIR`, default `/output`), one `count sum` line per map.

- Parse once with `list(map(int, data.split()))` — parsing is roughly 45% of
  runtime at hidden-test size, so nothing fancier pays for itself in pure
  Python.
- Edges are packed into single ints, `(w << 13) | v` (N ≤ 5000 < 8192), and
  heap keys are `(dist << 13) | node`, so relaxing an edge is one integer
  add: `push(base + e)` where `base = key & -8192`.
- Per-map dispatch, chosen by benchmarking variants on the practice file and
  synthetic 78k–80k-road maps (mixed weights, small weights, 32 small maps):
  - Max weight ≤ 16 on a large, non-thin map: Dial's algorithm with
    `wmax + 1` circular buckets (queued distances span at most `wmax`),
    modulo-free bucket indexing. The size/density guard keeps long thin
    chains — where empty-bucket scanning dominates — on the heap path.
  - Dense maps (roads ≥ 4× nodes): Dijkstra with a distance array, pushing
    only on improvement; duplicate pushes hurt the simpler variant there.
  - Otherwise: settled-only packed heap — first pop of a node is final, no
    distance array at all. Fastest on sparse maps.
- Zero weights, duplicate hubs, self-loops, unreachable nodes and
  `N = 1, M = 0` are handled by construction (hubs enter at distance 0,
  settled/dist checks absorb duplicates) and covered by fuzzing against a
  reference Dijkstra.

## Benchmarks (local, best of 5×5 runs, solve only)

| Input | Settled heap only | Final hybrid |
|---|---|---|
| Practice file (20 maps, ~43k roads) | 46.0 ms | 44.4 ms |
| Synthetic mixed weights, 80k roads | 86.5 ms | 85.0 ms |
| Synthetic small weights (≤16), 78k roads | 74.1 ms | 66.0 ms |
| Synthetic 32 maps × 2.5k roads | 90.3 ms | 89.4 ms |

All three example inputs reproduce the reference outputs byte-for-byte.
