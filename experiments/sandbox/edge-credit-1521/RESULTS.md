# A1: edge-local return credit survives matched accepted traffic in the sandbox

LEO-20261220-1521. Frozen protocol + source: 1742be6edd658838e41105130c1834c5c7767796 (before running). Baseline 87af6834. No old keys, formal seeds, native kernel changes, native tickets, P2/G1/A1 or emergence claims.

**Verdict: RETAIN_DEV.** At both scales the local E arm had lower rolling block inventory mean-square displacement at the matched accepted endpoint in every one of 32 new pairs against each of Z (exclusion), G (global anonymous pool) and S (shuffle credit locations). Both scrambled controls are practically equivalent to Z on the preregistered paired 90% interval criterion. Exact accepted single/joint counts and absolute crossings alone do not reproduce E under these controls. Do not extend this conclusion to matched event order, proposal time, site-resolved currents or other worlds.

| ring sites | paired contrast (particles²) | mean | positive | interval | gate |
|---|---|---:|---:|---|---|
| 64 | Z-E | 0.654296875 | 32/32 | [0.559644, 0.748949] | PASS |
| 64 | G-E | 0.708984375 | 32/32 | [0.600333, 0.817635] | PASS |
| 64 | S-E | 0.595703125 | 32/32 | [0.481521, 0.709885] | PASS |
| 64 | G-Z | 0.0546875 | 16/32 | [-0.061864, 0.171239] | PASS |
| 64 | S-Z | -0.05859375 | 13/32 | [-0.180527, 0.063339] | PASS |
| 128 | Z-E | 0.67724609375 | 32/32 | [0.607725, 0.746767] | PASS |
| 128 | G-E | 0.6416015625 | 32/32 | [0.551627, 0.731576] | PASS |
| 128 | S-E | 0.66748046875 | 32/32 | [0.587565, 0.747396] | PASS |
| 128 | G-Z | -0.03564453125 | 16/32 | [-0.130631, 0.059342] | PASS |
| 128 | S-Z | -0.009765625 | 14/32 | [-0.092178, 0.072647] | PASS |

Intervals: paired two-sided 95% for comparisons against E; paired 90% for equivalence to Z, bounded by ±0.25. Positive count is descriptive for the latter. Each pair is the replicate, not a block placement or ticket.

| N, block width | keys | accepted single / joint per arm, summed | absolute crossings per arm | attempts E/Z/G/S |
|---|---:|---:|---:|---|
| 64, 8 | 32 | 3675 / 421 | 4517 | 31520 / 15729 / 38585 / 38417 |
| 128, 16 | 32 | 7288 / 904 | 9096 | 60149 / 30471 / 75416 / 78245 |

The two integer quotas matched separately in each pair, not just in sums; 256/256 arms finished. Per-accept mass, degree-one occupancy bounds via inverse check, divergence/credit ledgers and end-of-arm clock identity asserted; no incomplete arms. Node execution exit 0. Raw stdout in rows.ndjson: 64 paired rows followed by one summary record. Independent arithmetic replay over the raw rows confirmed each per-pair quota, gross crossings and terminal accounting, as well as all 10 preregistered interval/gate decisions. No post-hoc exclusions or alternative endpoints.
