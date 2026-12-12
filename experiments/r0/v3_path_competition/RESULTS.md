# V3 local path competition — retrospective diagnostic, 2026-12-12

[Frozen protocol](PROTOCOL.md) d6c3374d82b0e20068f07440a043971da0b6c187. Read-only analysis of all24 L8 V3 P2 parents and3600 postburn snapshots. Verified native P2 and displacement-decomposition ZIP hashes and all116 payloads. Actual native v3.cpp SHA256 e433dcc0391a293e62f6b3609006515cb2281ae2c47e38d125d3c313a50e2832 unchanged, included with CLI main renamed and never invoked. g++ C++17 compiler warning for renamed nonvoid main lacking explicit return (implicit return applies to actual main); no error, no native edit. No new physical trajectories, formal seeds, independent confirmation, B1/B2 or earlier denied action retry.

For each10630 C2 legal template, define footprint of three original sites. Freeze exterior configuration; treat accepted events not changing any footprint site as self-loops, and any other footprint-changing event as interruption of the specified sequence. Include competitor events that change both footprint and exterior, with correct reservoir work. Sum actual Metropolis probabilities to get local hazards h0 and h2 on same six-slot clock. For two specified ordinary three-step paths, completion probability without interruption is product of specified-step probability/h at each successive state. First steps distinct, hence union is sum. Direct C2 probability is designated template probability/h2, not all endpoint-equivalent channels. Expected waiting conditional on successful sequence is sum 1/h (geometric waiting), not unconditional mean first-passage time. Exterior-only events would affect energies in actual dynamics; this is a frozen-environment counterfactual. Other interrupted paths may eventually reach same endpoint. No assertion about all possible paths or actual throughput.

## Results

All10630 events (4704 forward,5926 reverse) evaluated. 21371 local/full-grid hazard comparisons across start and path states for first eligible template per snapshot, zero residual (3053 snapshots with templates). All endpoint, exact reverse, energy telescope, ordinary step rate equivalence, h2>=h0, path union/probability and C2 path union<=C0 assertions pass. Each individual direct C2 race probability exceeds C0 two-path uninterrupted union (ratio range8.48116–50.04966). All six parent/bath group ratios of propensity-weighted parent means lie24.7317–25.5494 across directions. Not stochastic replicates or estimate of actual event time.

C2 DRIVE own-state four-parent means (weight actual direct event propensity):
| direction | direct C2 | two C0 paths | same paths C2 | conditional direct wait | conditional C0 path wait |
|---|---:|---:|---:|---:|---:|
|forward|.0235229383|.00092068465|.00084859061|128.46815|407.30595|
|reverse|.0197936257|.00079069503|.00073240124|126.73101|406.10949|

Ratios of means25.5494/25.0332; means of event-level ratios26.9036/26.5723, distinct statistics. C2 extra competition reduces probability of the same uninterrupted ordinary paths ~7.83%/7.37%. Probability of not completing either nominated C0 path without interruption .9990793/.9992093; not probability of eventual endpoint failure. Conditional waits in native proposal ticks, no claim of actual acceleration by factor25.

C2 DRIVE own-state geometry categories:
|direction/category|candidate count|direct / C0 two-path probability ratio|
|---|---:|---:|
|forward opening|211|24.6760|
|forward neutral|369|25.5502|
|forward closing|112|27.1750|
|reverse opening|102|26.0539|
|reverse neutral|428|24.8965|
|reverse closing|249|24.9233|

Opening and closing are changes in reachable-neighbor geometry of stationary interior materials, not measured function. The large advantage extends to both directions, EQ and DRIVE. It is partly inherent in comparing one specified event to two exact three-event sequences amid competitors; it does not establish that C2 improves total endpoint reachability or functional recovery. In forward category closing has larger ratio than opening; no directional resource-access selectivity established. Next prioritize actual native shared-state prospective trajectories and downstream resource transport, including explicit control for accepted reaction/chemical work exposure, not more frozen-path diagnostics. No P3/A1 promotion, no new law justified by this diagnostic. Reserved32 frozen.

## Archive
Local v3_path_competition_reference.zip 1413968 bytes SHA256 47e23fc2b69c1782a3102c298d7ca82229f1fc5538a24a0e1e9faf13a508a2e5, all9 payload hashes and ZIP integrity verified. race.cpp SHA256 18bd8500ee5924ecc614acc4e7d7e7c7218f3a0a37b18b4383c18825d302d909, run.py 21cfb6eba7e5c35c2bf8b62932b4970915acc5562ab4f84bbe9df57581261473, results.json b80083e4fae8ccd3902ba8a930667e6b79c1cb619ac51261e7aab52df94a0e32, events.tsv 2e5b33747f3ac3073d64d1803388016da7d98147da44c12cccf9439db8addabe. Full per-event probabilities and waits, extracted historical states, source, results, logs, README included. Reproduce python -u run.py with verified prior ZIPs adjacent to directory; standard library and g++ required. Source/raw GitHub sync outstanding.