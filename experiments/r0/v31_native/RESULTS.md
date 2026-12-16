# V3.1 native spatial integration — development results

2026-12-12. [Frozen protocol](PROTOCOL.md) 067621e59b625c3b5a602644e12bde4706e2da43. Approved h=0 only. **Primary spatial P2 gate not passed:** exact channel, physical ledger and independent replay checks passed; frozen macro distribution criterion failed. No B1/B2, formal seeds, independent reviewer, P3/A1 promotion or earlier denied operation. Native implementation [v31.cpp](../../../continuous_life/substrate/v31.cpp) at 6500bfe6656460c7a24e2e2da719b49fb4d05294, local/remote identical Git blob 844d9d1cfdc0cad76971a4295f6a70c61ce6a08b, SHA256 6341f9328b7a97b3d70c9c0e5b745b32ff784d0f1b7109034d4ba19b476f7e16. Reuses unchanged v3.cpp SHA256 be92d69012673e2d7a38f2881aee87ee2e920f146d79491f9188481f900cca97. Verified elementary ZIP SHA256 967210146b6fcfb2969481291ba382c6efe9edc43fac6dc0e3f58f063f686931 and all13 manifest entries.

## Native design and validation
RelationWorld reuses V3 World site channels, energy and reversal-odd regional-v2 ledgers. Separate eight-slot ledger and relation event hash; pure bit events do not increment original site accepted count. Extra chemical slot is applied via original stationary conversion channel for site bookkeeping, actual slot7 counted separately. H=E/20+K log2 (K=0 for Rbase), symbolic integer E,K and heat Q,QK counters. Bits may not disappear from eligible carrier pairs; new eligible edges unbound. Each accepted event asserts reverse eligibility, weight, key and opposite energy/work differences; full recalc at checkpoints. No separate repair logic. Unchanged historical V3 executable.

Exhaustive native/reference comparisons of full key, target site/bit state, reverse key, exact q, dE,dK, work: Rbase252384, R0-bit810912, Rcap819552, R1-bit815232 per bath, total5,396,160 exact rows, zero mismatch. 32 main runs x500000, 4 observer check runs x100000, 16.4M proposal ticks (16.5M including separate initial smoke, not independent). 3276 full snapshot/terminal audits pass. Observer-on/off final files byte-identical in each bath, including full RNG state, site and relation hashes. Independent Python replay of 26843 accepted events (13334 EQ,13509 DRIVE),40 checkpoints: state/bits, exact E/K/work, region-v2 and true slot/bond/gross crossing ledgers agree. Rejected proposals not independently replayed. Compiler warning about renamed unused V3 CLI main falling through, original main unchanged. No physical assertion failed.

## Frozen statistical gate failed
L2 EQ two runs per mode, burn125000, every5000,150 retained snapshots pooled. Macro TV threshold .10:
| arm | M | R | A | W | bound |
|---|---:|---:|---:|---:|---:|
| Rbase |.09006|.04020|.05659|.07526|0|
| R0 |.04498|.03751|.06197|.03854|.00943|
| Rcap |.05749|.05459|.02863|.03956|.10799|
| R1 |.10507|.10273|.07484|.04499|.06958|
Three failures (Rcap bound, R1 M/R). Full-state TV .96632–.97028 descriptive only. With small sample budget, sampling error is a plausible rival to convergence or implementation error, not diagnosed quantitatively here. Do not retroactively pass. Exact elementary stationary calculations remain valid. Next freeze correlation/finite-sample-calibrated EQ validation using fresh dev seeds; no law changes or tuning. No L8 equilibrium convergence claim.

## Exploratory finite-window L8 DRIVE descriptors
Means over two seeds,375000 retained proposal ticks per branch (not stationary inference):
|arm|gross conversion|net conversion|bond births|bond deaths|regional-v2 net interior conversion|gross R crossings|
|---|---:|---:|---:|---:|---:|---:|
|Rbase|2210|149|0|0|8|151|
|R0|2972.5|136.5|5884.5|5881|8.75|208|
|Rcap|3979|157|5152.5|5146.5|3.25|262.5|
|R1|3165.5|135.5|7217.5|7213.5|2.75|163.5|

R1 exhibits bond turnover but lower gross/net conversion and R crossings vs Rcap; activity/work not matched. No functional advantage claim or causal organization evidence, two seeds descriptive only. Relation existence/turnover does not establish constraint production dependence. Do not advance P3 until spatial development gate resolved.

## Archive and reproducibility
Verified local v31_native_reference.zip 856448 bytes SHA256 36dcc3898fbfc130ca3c17f76c69dbc56900312626928592c4e604653e86c990,91 payload hashes and ZIP integrity. audit.py SHA256 4849f6650e6adff85792a99b8b1fddcc74d01dd3baf1ce9cf4bc41be58f31fcf; replay.py 52d35181054e6b9332f59edb494c010070baba22b27e3641439968fc8ee96a08; results.json 66a9756cd3ebe9b270d81618980a8cc088901dd9dc932e78e39734edfab31719. Archive contains actual source, independent previous check_spec/run.py, manifest, raw snapshots/observer traces, final RNG files, logs and README. Reproduce g++ -O3 -std=c++17 -Wall -Wextra v31.cpp -o v31; OPENBLAS_NUM_THREADS=1 python -u audit.py enum; python -u audit.py run; python -u audit.py analyze; python -u replay.py. EQ NPZ inputs from preceding verified archive at /mnt/data/v31_elementary, or adjust explicit input path only. Source synced and hash verified; audit/raw GitHub sync outstanding. No formal seeds. 