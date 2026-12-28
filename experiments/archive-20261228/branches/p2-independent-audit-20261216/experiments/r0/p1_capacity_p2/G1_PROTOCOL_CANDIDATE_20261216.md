# G1 protocol candidate — L-hidden opportunity generation

**Date:** 2026-12-16  
**Status:** candidate only; not frozen; no dynamics authorized by this document.  
**Execution gate:** all P2-1 and P2-2 gates applicable to the selected implementation must pass before G1 execution. This document does not waive P2.

## 1. Question and scope

Test whether state-dependent coordination capacity \(v_i=2+\mathbf1(s_i=A)\) causes chemical events to increase the set of geometrically legal free relation channels, and whether those channels are actually used by slot 6.

Keep three claims separate:

- G1-PHYS: chemical conversion changes legal matching opportunity.
- G1-REAL: the added opportunity is realized as relation births at the predicted rate.
- G1-UNIQUE: the state-dependent rule has an effect not reproduced by fixed high capacity or passive site-occupancy controls.

Passing G1 does not establish G2 production dependence or G3 closure.

## 2. Primary arms

| Arm | Capacity / site rule | Purpose |
|---|---|---|
| A | P=2, A=3; A→P requires site 2 empty | Main mechanism |
| A2 | Fixed 2 for P and A | Low-capacity ablation |
| A3 | Fixed 3 for P and A; flips never open/close sites | Fixed-high-capacity sufficiency reference |
| A-inert | Site-2 inert latch, no relation edge; replay/yoke occupancy from a paired A development history | Strong passive-occupancy sufficiency control |
| A-random | Site-2 inert latch, no relation edge; independent stochastic occupancy with frozen matched dwell-time and occupancy statistics | Passive timing/statistics control |

A-inert and A-random are causal counterfactual controls, not alternative thermodynamic models and not evidence of autonomous constraint closure. They add an external latch process. Their role is to test whether the A result is fully explained by passive blocking of A→P.

### 2.1 A-inert implementation

Record, per node and time, whether the A model's third site is occupied. In a paired counterfactual branch, replace each such relation occupancy with a non-relational inert blocker that has exactly the same site-2 occupancy history. The blocker only affects the A→P support condition. It creates no B edge, has no geometric endpoint, and contributes no catalytic or binding effect.

The replay is explicitly exogenous/yoked. It is a passive-sufficiency upper bound, not an autonomous mechanism. If the replayed state conflicts with a P node, the latent blocker remains dormant and becomes effective only while the site is physically open; record the dormant/active distinction.

### 2.2 A-random implementation

Use an independent two-state inert-latch process, independent of B, spatial contacts, reaction eligibility and the current chemical history. Calibrate its stationary occupancy fraction and dwell-time distribution using development data only. Freeze transition rates before confirmation. The latch is effective only while the node is A; it blocks A→P while active and never creates a relation.

Report the mismatch between the random latch and A's occupancy autocorrelation, conditional dwell times and node heterogeneity. Do not post-hoc tune the process to improve the null's match.

## 3. Frozen event and accounting rules

Retain Draft 0.3 event slots, proposal envelope and LDB exactly. In particular:

- Slots 2 and 3 have the same site-2 reverse-support rule in A.
- Slot 5 is decomposed into carrier displacement and chemical/capacity changes.
- Slot 6 uses the fixed nine-channel envelope, with each microstate channel counted separately.
- Jb=0; slot 7 remains disabled.
- Observers remain passive and must not read or modify the microstate RNG state.

Any control-specific latch transition is logged in a separate counterfactual ledger and must not be folded into the primary A thermodynamic ledger.

## 4. Primary measures

For each pre-proposal microstate:

\[
M_{\rm port}(x)=\sum_{(i,j)\in A_M\setminus B}r_i r_j
\]

\[
M_{\rm legal}(x)=\sum_{(i,j)\in C\setminus B}r_i r_j
\]

Report both, plus unweighted pair counts. Never substitute \(M_{\rm port}\) for \(M_{\rm legal}\).

For each accepted event, record \(\Delta M_{\rm port}\), \(\Delta M_{\rm legal}\), \(\Delta M_{\rm pair}\), split by slot and direction.

- Slot 2: spontaneous P↔A contribution.
- Slot 3: fuel-coupled P+F↔A+W contribution.
- Slot 5: carrier-motion contribution and capacity contribution separately.
- Slot 6: relation births and deaths, including the precise endpoint site pair.

For slot 5, calculate a counterfactual capacity term with the pre-event geometry and a geometry/transport term with pre-event capacity; verify that their sum equals the observed full-event change.

## 5. Φ measures and the L8 exposure unit

For L8:

\[
D=8\times64\times84\times9=387072.
\]

Each undirected free legal site pair is represented by two anchor channels, each with proposal weight 21. With Jb=0 and no slot-6 energy or K change:

\[
\lambda_{6+}(x)=\frac{42}{D}M_{\rm legal}(x)
=\frac{M_{\rm legal}(x)}{9216}.
\]

Define:

\[
\Phi_{\rm match}=
\frac{N_{B+}}{\sum_t M_{\rm port}(x_t)},\qquad
\Phi_{\rm match,legal}=
\frac{N_{B+}}{\sum_t M_{\rm legal}(x_t)}
\]

\[
\Phi_{\rm prop}=
\frac{N_{B+}}{\sum_t\lambda_{6+}(x_t)}.
\]

The latter is an implementation-calibration statistic, not an organization score. Report the predeclared martingale residual and a valid concentration bound; do not treat accepted events as independent samples.

### δ_E = 9216 channel-ticks

One additional free legal site-pair sustained for 9216 global proposal ticks contributes one expected accepted positive slot-6 relation birth under the frozen A envelope. Define the integrated exposure difference:

\[
\Delta\mathcal E=
\sum_t\left(M_{\rm legal}^{A}(x_t)-M_{\rm legal}^{A2}(x_t)\right).
\]

The minimum physically resolvable exposure increment is:

\[
\boxed{\delta_E=9216\ \text{legal-pair proposal ticks}}
\]

This is a kinetic resolution unit, not a universal biological effect size and not a G2 production threshold. Also report the smallest local structural increment \(\delta_M=1\) free legal site pair.

## 6. Contrasts

Primary contrasts:

1. A−A2: state-dependent capacity contribution.
2. A−A3: state-dependent capacity versus fixed high capacity.
3. A−A-inert: relational occupancy versus passive occupancy with the exact same site-2 history.
4. A−A-random: relational occupancy versus independent passive blocking with matched occupancy/dwell statistics.

For each contrast, report time-integrated \(M_{\rm legal}\), \(N_{B+}\), \(\Phi_{\rm match,legal}\), \(\Phi_{\rm prop}\), slot-specific \(\Delta M\), chemical-ready time, F/W flux, boundary work and relation lifetimes.

Use paired seed blocks and seed-level summaries. Time points and event counts are not independent replicates. Use the development split to estimate variance and validate the observer; freeze all thresholds before a new confirmation seed block. Do not use the P2 frozen seeds for G1.

## 7. Interpretation

- A−A2 positive, but A≈A3: capacity feedback exists; fixed high capacity reproduces the effect. No unique state-dependent advantage.
- A≈A-inert: passive site-2 blocking is sufficient to explain the result. Do not attribute the effect to relational functionality.
- A≈A-random: marginal occupancy/dwell statistics may suffice; spatial and chemical correlation may be unnecessary.
- A exceeds all passive controls and A3 on legal exposure and realized births: evidence for a specific relation-dependent opportunity effect, still only G1.
- \(M_{\rm port}\) rises but \(M_{\rm legal}\) does not: G1 fails.
- \(M_{\rm legal}\) rises but births do not match \(\lambda_{6+}\): implementation or channel-support failure; stop physical interpretation.
- Slot 2 alone drives the effect: spontaneous activation, not fuel-coupled chemical opportunity generation.
- Chemical activity, work, resource balances or latch exposure are unmatched: report the mismatch; no post-hoc normalization can turn it into a pass.

## 8. Admission and archive

This candidate is not frozen. P2-1 microstate enumeration, LDB and L3/L8 local templates must pass first; P2-2 remains a separate gate. Then review the A-inert/A-random implementation and the seed/statistical plan before freezing G1.

No G1 dynamics, parameter sweep, or formal-seed use is authorized by this document. Preserve source, environment, event traces, microstate assignments, ledgers, failed runs and SHA256 manifests.
