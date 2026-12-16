# Explicit port competition: stoichiometric restrictions and exact static audit
2026-12-15. [Frozen scope](PROTOCOL.md), c3fcd99f4859c524664311c4cbcb4a462e723158. Follow-up to [the unapproved port proposal](../PORT_COMPETITION_DESIGN.md), source blob 91f813bcd1be9946153faa205dead1ef2f7a2863, R0 blob 3950dd7d91ee1094b44a2855e9f5358847fe32c4. Prior V3.2 is unchanged. This is a theoretical derivation and exact state/event enumeration, no new rate assignment, time evolution, stationary numerical solve, P2 pass, independent reviewer or formal32 use. No previously denied operation or delegation.

## 1. An exact restriction, independent of timescale separation

Let A be the number of activated material carriers. In the proposed rules there are precisely two channels that change A: fueled P+F <-> A+W, and S-catalyzed P <-> A. Define C_F, C_S as cumulative signed channel counts (+ for activation); reservoir material insertion/removal involves P only. Therefore on every event history

Delta A = C_F + C_S.

Separately the bound F inventory satisfies Delta N_F = I_F − C_F, and W satisfies Delta N_W = I_W + C_F; I denotes signed reservoir exchange. Neither high occupancy nor gross forward activity is net processing. On long stationary histories (with bounded stock), net fuel current must be balanced by opposite net S-catalyzed conversion. The finite-horizon identity holds exactly and does not require stationarity.

For a single carrier in a fixed graph with f=1 nonmaterial port, no S molecule can bind. Thus while it remains at this degree, C_F equals its binary activation change and lies between −1 and +1, regardless of actual ligand exchange rates, energy parameters, or binding history. With f=0 it cannot undergo either reaction. In particular fixed f=1 has zero time-asymptotic net fuel conversion, even if it has rapid gross turnover of F/W and activation, and even when the reservoirs differ. This does not exclude cycling over changing graph degrees.

Define dense class D by material degree >=2, A_D the number of activated carriers in it. At graph bond events define X_D as signed entries of currently active carriers into D (entry +1, exit −1; both endpoints counted). A material insertion/removal involves P so contributes zero to A_D. Chemistry does not change degree. S-bound activation is impossible in D. Hence the exact global trajectory ledger

Delta A_D = C_F,D + X_D.

At stationarity, positive net fuel conversion in D must be balanced by net departure of active carriers from D (equivalently, changing graph relationships around the carriers). This is a degree-class exchange, NOT spatial material transport, distinct-carrier turnover, or a demonstration of functional inheritance. It is a necessary signed accounting relation, not an upper bound on instantaneous local reaction rates. No claim that persistent dense structure is impossible. This restriction directly distinguishes protection/high occupancy from ongoing processing and suggests measuring a full dense–open activation/deactivation circuit before interpreting productive feedback.

## 2. Adiabatic comparison: a second restriction under explicit assumptions

Use original proposal's ideal fast ligand equilibration, fixed material graph/neighbor state, ligand binding independent of P/A, equal F/W binding energy and equal intrinsic per-match attempt rate kappa>0. Write a=min(1,exp(−d)), b=min(1,exp(d)), d the P-to-A energy gap. Conditional on f>=1, let mF,mW,mS denote equilibrium mean bound ligand counts. The averaged two-state forward/back rates are kappa*a*(mS+mF), kappa*b*(mS+mW). Solving the scalar stationarity equation gives
pA=a*(mS+mF)/[a*(mS+mF)+b*(mS+mW)],
J_F=kappa*a*b*mS*(mF−mW)/[a*(mS+mF)+b*(mS+mW)].

These are derived analytic limiting expressions, not new dynamic results. For f=0 there is no unique two-state stationary activation fraction, because no activation channel exists. Let u=1+zF+zW, s>0, zF>zW>0. Then
- f=1: mS=0, mF=zF/u, mW=zW/u, J=0.
- f=2: mS=s/(u^2+s), mF=2*zF*u/(u^2+s), mW=mF*zW/zF.
- f=3: mS=3*s/(u^2+3*s), mF=3*zF*(u^2+s)/(u*(u^2+3*s)), mW=mF*zW/zF.

For fixed d and kappa, mS and mF strictly increase from f2 to f3. For mF this follows from 3*(u^2+s)^2−2*u^2*(u^2+3*s)=u^4+3*s^2>0. J is proportional to mS*mF divided by a positive linear combination of mS and mF, hence strictly increasing in both; J3>J2>J1=0. At the same d, pA is maximal at f1 relative to f2 and f3 for positive s and zF>zW (no ordering asserted between f2 and f3). This is a clean example of greater activated occupancy with worse net throughput. Across actual graph states d may change with B_AA, material dynamics, and effective ligand free energies, and no ordering of full-world flux follows.

Reusing the previous report's illustrative zF=3,zW=1,s=2, and choosing d=0,kappa=1 solely as an explanatory limit:
| nonmaterial ports f | conditional pA | net fuel current (per time unit) | probability a specified nonmaterial port is empty |
|---|---:|---:|---:|
|1|.75|0|.2|
|2|.7272727273|.03367003367|.1851851852|
|3|.7109375|.08165322581|.1741935484|

The last column is Z_(f−1)/Z_f, because conditioning a specified port to be empty leaves the same partition function on f−1 ports. Ligand occupancy also competes with material bond formation; for distinct independent fast ligand equilibria at two nodes the eligibility probability for specified ends is the product of these vacancy probabilities. If binding energy/rate depends on remaining ligand configuration, this eligibility factor alone does not specify the effective rate. The corresponding equilibrium marginal free energy is H_material−sum_i log Z_fi; ligand exclusion can thus alter graph preferences without any chemical functional renewal. Do not interpret altered topology as evidence of nonequilibrium organization without a matched reference.

## 3. Exact static enumeration and inverse ledger audit

Executed audit.js (commit 6338f1667cf9c5fa60c28dc1ebed9c1fd31e090e), results.json (21e0958d6b18d22625030fcf03335ce05e1a73a8). Two labeled material slots, three labeled ports per slot, P/A/empty, all possible reciprocal interslot matchings plus ligand assignments. The original draft did not resolve whether parallel bonds between a material pair are allowed, so both interpretations checked, not selected. State/event counts:
| | simple pair | parallel permitted |
|---|---:|---:|
| states |8929|9601|
| directed events |82936|87832|
| inverse pairs |41468|43916|
| material exchange |292|292|
| single-ligand exchange |52320|54048|
| double-ligand exchange |6696|6696|
| fueled activation/reverse |13080|13512|
| S activation/reverse |3348|3348|
| material bond toggle |7200|9936|
| dense states |0|672|
| dense fuel events |0|432|
| dense S events |0|0|
| active degree-boundary crossings |0|1944|

Every one of 170768 directed events has a legal destination, one inverse with same physical key, exact opposite exchange and chemical ledger, matching integer energy feature differences (A,B,AA,F,W,S), and exact material/activation/dense activation ledger. No duplicate states or event keys. Energy antisymmetry here is a consistency check of feature counting on reversed states; it is not independent physical validation, calibrated heat/work accounting, numeric LDB or a mixing test. Reverse/destination logic reused in the same script, not an independent implementation. No failures observed. The dense-state audit in two-slot simple graph is vacuous; parallel variant exposes degree2/3 but cannot contain a heterogeneous dense/open neighboring pair. No multibond choice is authorized.

## 4. Exact size estimates and a possible symmetry reduction

Additional analytical combinatorial counts (no new physical dynamics): count_orbits.js, c0491fafa16679067405c4591d9daad6da61e711. For simple graphs on k occupied labeled slots, degree d_i<=3, f_i=3−d_i, each edge port assignment has product_i (3)_(d_i) possibilities (falling factorial). Local labeled ligand arrangements L(f)=3^f+binom(f,2)*3^(f−2), second term zero for f<2. Multiply by 2^k material activation states and choose occupied slots from total N; sum over all simple graph edge subsets. The result for N=2 matches direct enumeration.

For identical ports whose ordering has no energetic or kinetic effect, permutations independently at each material node act on the full graph state. A simple graph with fixed labeled nodes is retained; each node has ligand counts nF,nW,nS (S=0 or1), with nF+nW+2*nS<=f. Thus the number of local orbits is binom(f+2,2)+binom(f,2), and bond port assignments need not be stored. This does not quotient material slot or lineage labels. Orbit multiplicity is essential for Gibbs weights, total transition rates and any tagged extension. If all elementary rates are invariant under the port permutations (including collision counting, exchange and inverse matches), then the generator commutes with that group and the sum of rates to any target orbit is independent of source representative: strong lumpability. This is a conditional proof of lumpability, not yet an implementation or numeric validation. Port-dependent energies, orientation, additional motifs or asymmetric collision rates may invalidate it; verify every orbit transition against labeled enumeration before use.
| material slots N | labeled states | port-permutation orbits |
|---:|---:|---:|
|2|8929|925|
|3|1612873|39303|
|4|393269761|2031833|

Three slots with simple graph permits degree2 and heterogeneous degrees (path), and is a reasonable next finite reference size once the physical proposal is explicitly approved. Four slots additionally permits degree3. No finite parameter set or numerical solver chosen here. Do not silently select a simpler graph because of favorable results; symmetry assumptions are design choices requiring disclosure.

## Decision
The current port concept has a real exclusion-mediated mechanism, but its dense protection can block local net production. To evaluate whether a dynamic graph can use this constraint as a productive cycle instead of generic trapping, require channel-resolved net processing, signed dense activation exchange, actual distinct-carrier replacement, and downstream functional interventions; keep passive/effective-energy and identical-footprint controls. A local positive graph current or slow memory is insufficient. Prefer examining a three-slot simple-graph reference with demonstrably exact orbit aggregation as a development proposal; retain degree restrictions, no structural-role tags. Do not approve a new law by implication, solve the candidate dynamics yet, or advance P3/A1. V3.2 and formal32 remain frozen. Source and small machine-readable result committed directly; no redundant raw enumeration archive created (the exact integer enumeration is deterministic). The theoretical fixed-f comparison and orbit counts extend the frozen static audit, are explicitly ancillary, and are not treated as predeclared acceptance outcomes.