# V3 displacement support decomposition and sequential paths — 2026-12-12

[Frozen protocol](PROTOCOL.md) 40a47fd17625592da5e9a46eb61a6f9b0c26e595; [support correction](AMENDMENT.md) 7958254c04ce96eef31b9c12910c42318fb78bcc before numerical decomposition; [secondary path protocol](SHORTCUT_PROTOCOL.md) ffc6d6e64525e945066faa5149b97b1d4328f251 after primary results, before secondary computation. Read-only retrospective V3 P2 analysis, all24 L8 parents and3600 stored snapshots; no native law change, new trajectories, formal seeds, B1/B2, independent reviewer or previously denied pilot retry. Verified both input archives and all111 payload checksums. No P3/P4 promotion.

## Support and primary decomposition

All42834 candidate energy deltas agree with full energy. All4704 forward C2 templates have same-state legal P hop with identical carrier displacement and geometric/contact change; collapse to4279 unique supported hops. All5926 reverse templates move A into a W-occupied site and have zero same-state ordinary-hop support. The original assumed bidirectional pairing fails structurally; reverse effect cannot be split into matched energy and geometry components, and must not be imputed from a state with W removed. Retain this failure.

Forward-only decomposition uses H=all P-hop propensity weighted mean; S=unique supported P hops weighted by ordinary hop acceptance; T=supported templates weighted by ordinary hop acceptance (includes multiplicity); C=templates weighted by their actual concerted acceptance. C-H=(S-H)+(T-S)+(C-T). Total mean difference adds change in direction mixture and unmatched reverse-minus-A-hop term, weighting each direction by actual C2 propensity fraction. Exact reconstruction maximum1.1102230246251565e-16; original review reproduced within1.4432899320127035e-15. All24 parents have direction support when pooled, no empty individual snapshots imputed.

C2 DRIVE parent-mean net geometry (number of stationary interior materials gaining minus losing boundary-connected nonmaterial-neighbor access):
| component | contribution |
|---|---:|
| direction mix | +.001665278 |
| forward support selection | +.136830339 |
| forward template multiplicity | +.018203797 |
| forward energetic weighting | -.002537749 |
| unmatched reverse difference | -.194261005 |
| total C2 minus ordinary hop | -.040099341 |

Forward support contributes positively in4/4 C2 DRIVE parents, energy term positive2/4; unmatched reverse term negative4/4. Forward H/S/T/C means -.010961/.233558/.266366/.261733. Only21.43% of P hops by count and24.81% of their gross propensity have forward C2 support (equal parent means). Pooled count fractions opening among all P hops18.61%, unique supported hops30.33%; for C2 forward templates30.49%, weighted opening fraction29.89%. Reverse openings13.09%, closing31.96%, weighted closing31.29%. Reverse support differs intrinsically, not microscopic violation of reversibility. Decomposition order-dependent and descriptive, not independent causal effects. Contacts: forward energy contribution+.042821, access-.002538, consistent with preferential binding rather than access enhancement. Forward fraction of total C2 propensity .554903 (range .541524..572381). Frozen-state mixture arithmetic requires mean .623174 for zero net geometry and .625471 to match ordinary hop; each parent observed fraction below both thresholds. This is not a physically attainable-rate proposal, since altering the direction ratio independently would violate the law or change states. In groups where algebraic threshold is outside[0,1] it is simply outside the feasible mixture interval. No claim of actual current or useful function.

## Sequential alternatives

Every C2 endpoint is reachable via two explicit three-event sequences of ordinary C0 channels: convert then move material then move resource, or move material then move resource then convert. Both reverse paths checked from exact endpoint. 10630 events,21260 paths,127560 elementary forward/reverse eligibility steps; all endpoints, moieties, net conversion, energy telescoping and reversal invariance of path excess passed. Two original whole-grid lookup attempts timed out (partial logs preserved); optimized checker uses exact local eligibility for slot0/3, not independent native enumeration; no change to physical rule, sample or thresholds.

Propensity-weighted per-parent means, equal average across the four C2 DRIVE parents, energy units1/20 kBT:
| direction | minimum extra peak above higher endpoint | minimum extra sum of uphill steps vs direct endpoint change | probability both paths have positive extra peak |
|---|---:|---:|---:|
| forward | .099383 | 2.976292 | .042330 |
| reverse | .146898 | 2.750687 | .058644 |

Minimum extra peak and minimum excess uphill sum may be attained by different paths. Peak excess is reverse-invariant on each specific path. Minimum uphill excess is positive for weighted fractions .595724/.597198 forward/reverse. Values for all six parent groups and opening/neutral/closing classes retained. These small extra state-energy peaks and similar uphill penalties do not support a large direction-specific energetic shortcut as an explanation of the observed geometry imbalance. They are not transition-state barrier heights; sequence time, kinetic competition and full path ensembles unmeasured. Neither pair of paths is claimed exhaustive. No estimate of actual speed or directional causal acceleration.

## Decision

The C2 limitation is principally associated with support/exposure and unmatched reverse geometry in this accounting, not a demonstrated excessive forward energy barrier. The next useful discriminating study should compare direct C2 events with equivalent sequential paths on shared state histories, including interruption, competing transitions and subsequent resource flux, with explicitly supported controls. No new law justified solely by this analysis; no independent physical repair or closure established. A1 remains unpassed. Formal32 frozen.

## Reproducibility

Verified local v3_access_decomposition_reference.zip,135106 bytes,SHA256 a9ebc2910a43591815ff9f71c1638b53149ccfde312ba89eacac96bef098267b,12 payload hashes and ZIP integrity passed. decompose.py SHA256 1f46e6929f9400627128a2963477edc34bd17a3b355cfb3b570db751298001f9; shortcut.py 4e7c0a6dae2349959190e0115080f8bca1c5e415accacda888e2b4dac1e10e3c; results.json 57282e0d19e90a00680ac933406e4b575ce1de8f03dec2d45ac3a50d792579f9; shortcut.json ca10b173f07bfe677b7be051415e6d7ce1c2decfbf3f9b6c96dc6427a3f57d94. Preserve two timeout logs and original code. Inputs are prior verified native P2 and access-review archives, placed adjacent to extracted directory. Run OPENBLAS_NUM_THREADS=1 python -u decompose.py then OPENBLAS_NUM_THREADS=1 python -u shortcut.py. Source/raw synchronization to GitHub outstanding.