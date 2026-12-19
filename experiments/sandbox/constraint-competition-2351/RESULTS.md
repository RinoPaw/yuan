# LEO-2351 A | development screen; all arms retained in the archive
Run after preregistration ea942066e9de58531329001ffee5878e857a04f9. The registered competition.cjs was read back at that exact commit, compared byte-for-byte with the frozen source, and its runCompetition() executed in JavaScript V8 (no dependencies). Reproduce locally with `node competition.cjs`; full unrounded paired data and all counters are in rows.json. Same 8 named dev tapes for all 4 arms, 8192 proposals/arm/tape, 262144 total proposed events. All 32 arm trajectories reached accepted event 128; these are 8 dev tapes, not 32 independent seeds. No seed selection, planted motif, padding, native code or frozen formal seeds.
  
| candidate and registered endpoint | over Z (mean; positive pairs) | over registered rival (mean; positive pairs) | decision |
|---|---:|---:|---|
| Q: excess never-toggled share U after 128 accepted moves | Q−Z +0.322265625; 8/8 | Q−E −0.0078125; 3/8 | **ELIMINATE**: fails magnitude 0.05 and sign 7/8 against E |
| E: reduced 8-cell block redistribution D at accepted move 128 (tokens²) | Z−E +0.72265625; 8/8 | C−E +0.46875; 8/8 | retain for dev falsification (both ≥0.25; ≥7/8) |
| C: excess late 8-cell block inventory variance V (tokens²) | C−Z +1.33837890625; 7/8 | C−E +1.141845703125; 7/8 | retain for dev falsification (both ≥0.50; ≥7/8) |

The Q null contrast alone would have advanced the wrong hypothesis: the history-dependent edge credit left equally many untouched sites. Q's local rule and modular conservation hold; its proposed *diagnostic* failed. E's result is a kinetic contrast at a fixed count of accepted movements; it does not identify the cause independent of the distribution of single versus concerted moves. C's signal is compatible with ordinary equilibrium attraction, not a finding of constraint closure. One possible next control for E (not run): exogenous bond credits, matched accepted traffic and stroke mix without a link to that bond's own past current. For C (not run): independently sampled closed fixed-inventory Gibbs states at the same contact energy; if static packing explains V, end that organizational interpretation. Neither control is permission for native integration. No reopening Q/3→2/S2 or retuning.
  
| mode | attempts | illegal | declined | accepted | single + joint |
|---|---:|---:|---:|---:|---|
| Z |65536|46442|0|19094|15462 + 3632|
| Q |65536|47969|14386|3181|0 + 3181|
| E |65536|46702|10576|8258|7462 + 796|
| C |65536|51689|4533|9314|7546 + 1768|

All accepted events passed 24-token and site-level bond flux balances and exact reverse moves; Q first moment modulo 64, E credit balance and C Metropolis forward/reverse weight checks passed where applicable. All rejection/empty tickets are counted and all 16 unconditional late snapshots per arm were retained. These fixed-law abstract toy results settle only the preregistered contrasts, without stage/biological/causal emergence claims. No ranking and no new physical configuration.
