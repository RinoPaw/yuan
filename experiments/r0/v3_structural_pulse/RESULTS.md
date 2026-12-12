# V3 matched geometric-opening structural pulse — development results (2026-12-12)

[Frozen protocol](PROTOCOL.md), 7121f53286d3f09e35486325b7eb57094ac90c9f. Native regional-v2 source unchanged, blob d579f1273ded8742583e7ab29db96218ddacd646, SHA256 be92d69012673e2d7a38f2881aee87ee2e920f146d79491f9188481f900cca97. Verified both prior ZIPs and all209 manifest payloads. No new basal law, previously denied V1 operation, formal seeds, B1/B2 or independent reviewer. Forced structural perturbation, not spontaneous emergence or repair.

## Support and execution
3600 historical L8 snapshots,24 parent trajectories. 2356 target candidates (gain>=1, loss=0 among stationary interior materials),8557 neutral candidates. Exactly45/3600 snapshots support matching material state (activation and orientation), integer energy change, and reciprocal contact count change, with both hop endpoints interior:4 same-source and41 different-source (prefer same source). Earliest up to3 per parent selected38 states from19 parents: EQ17, DRIVE21; same-source selected1/2 and different-source16/19 respectively. Parent mode counts EQ5/5/7, DRIVE9/8/4. Both baths meet >=4 state criterion. Support limited (1.25% of snapshots), different-source arms change distinct local environments, not an isolated mediation effect. Four paired fresh seeds per selected state, sham/opening/neutral all continue native C2 at parent bath, 456 primary branches x65536=29,884,416 proposals, two observer runs +131072, total30,015,488. 304 pulse endpoints independently checked,3192 complete snapshot audits, doubled region-v2 balance, exact common prestate, equal pulse energy and contact change, material/resource/chemical state inventory unchanged, work zero, both movements internal. Independent BFS and bitmask geometry agree at all456 post-pulse endpoints. Observer on/off final configuration, both ledgers, event hash and full RNG identical. No dynamics modified. Compiler warning for renamed unused CLI main retained; one unsupported tool parameter invocation failed to execute, then synchronous local execution completed.

## Outcomes
Equal seed-block means (four blocks), with parent/state/replica aggregation; differing mode coverage per block. Opening minus neutral geometry count of interior materials with >=1 reachable nonmaterial neighbor:
| ticks | EQ | DRIVE |
|---:|---:|---:|
|0|2.548611|1.777778|
|256|1.604167|1.178819|
|1024|.590278|-.550347|
|4096|-.706597|.071181|
|16384|.255208|.463542|
|65536|.862847|-.359375|

DRIVE opening advantage immediately present but no stable geometry contrast after 1024 ticks. Not proof that every newly opened path disappears; this is global observable, not tagged carrier identity or individual constraint lineage. Geometry uses material occupancy and potential connectivity (not actual conductance).

DRIVE cumulative means at65536, actual corrected regional-v2 metrics:
| quantity | sham | opening | neutral | opening-neutral | nominal descriptive t95 |
|---|---:|---:|---:|---:|---|
|net interior conversion|1.942708|1.703993|1.011285|+.692708|[-.434205,1.819622]|
|net F ingress|1.829861|1.698785|1.289063|+.409722|[-.518228,1.337673]|
|net W export|1.954861|1.877604|.915799|+.961806|[-.651404,2.575015]|
|gross resource crossings|45.076389|44.303819|46.265625|-1.961806|[-6.161695,2.238084]|
|whole-world net conversion|35.359375|33.75|33.744792|+.005208|[-3.223902,3.234319]|
|gross conversion|574.800347|588.545139|594.758681|-6.213542|[-44.238136,31.811053]|
|boundary work (1/20 kBT)|1235.048611|1183.673611|1196.638889|-12.965278|[-135.716458,109.785903]|

Three of four seed-block opening-neutral contrasts positive for corrected interior conversion/F ingress/W export, but all intervals span0, and all three opening means below sham. No robust gain or mediation; neutral may itself be harmful. Final EQ conversion difference -.711806 (interval [-3.023350,1.599739]), W export -.324653, F ingress -.078125, gross R +1.1875; no sustained current inferred. Same-source DRIVE two states/two parents only, parent-averaged conversion+1.0, F+.875,W+2.75,R-.875, access+.625; not independent confirmation. Different-source DRIVE19 states/10 parents, parent-averaged conversion+.46875,F+.1229,W+.3562,R-1.8917, access+.0208. Parent-mode and support-tier tables at all horizons retained; unequal support and small samples constrain inference. No post-hoc selection or thresholds. Result does not support persistent beneficial access feedback under tested forced hops, cannot rule out other structural constraints or a smaller finite-horizon benefit. No P3/A1 advance. Next avoid treating geometric access as the target function: identify actual sustained carrier delivery/processing and its endogenous causal dependence. Consider physical design review if supported mechanisms repeatedly lack functional benefit, no new law without owner approval.

## Reproduction
Verified local v3_structural_pulse_reference.zip,303883 bytes, SHA256 89951520466f47f5e2686809a360ea7099e7260b00c36451cf68b02f6ccf39c4, all21 payload hashes and ZIP integrity passed. prepare.py c87f95b44f770488bc902dd509032810051cd1b06b61bf18be27d9d6e17716b7; branch.cpp dccdc7093b5c5a4c05969e1c428207f56ce9b6c87563cac37f8d658cf2102e26; analyze.py 27aa5c6e4d542a4d3dfa71a4dce675eee5fb0ca879c3ca29f01475184160e427; results.json b2688819044de0121ab0adeaea9c171c2d8c8eeefe32a45c989f709a3c0af944; strata.json c6a768a2e5d3e1eb1568d8ac11d1589f1bf46cd09c40748538c48ac2166aba24; branches.tsv e51b96c5c30804e0f2e34d104aaa87214040e2cd11892150eacf04344eb6ea07. Adjacent verified P2 and regional-v2 ZIPs; run prepare.py, compile g++ -O3 -std=c++17 -Wall -Wextra branch.cpp -o branch, ./branch, analyze.py, strata.py. Archive includes exact selected initial states, support counts, snapshots, RNG comparisons, logs and instructions. Raw and wrapper source GitHub sync outstanding. Formal32 frozen.