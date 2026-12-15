# P2-1 model-definition addendum — accepted assumptions

**Date:** 2026-12-16  
**Baseline:** `experiments/r0/p1_capacity_p2/PROTOCOL.md` Draft 0.3 at commit 2c0da2fc4d309bcab8a09eac4966ed4b4fea5b69.

Rino has accepted the following as definitions of the A mechanism. They are not pending physical changes and do not require another approval for this protocol.

1. **Site equivalence:** coordination sites have distinguishable bookkeeping identities but identical energy and kinetics. Any free site may participate in any geometrically legal contact. Site identity does not encode a preferred direction or orientation.
2. **A→P support:** the third site must be empty. Existing relations retain their original endpoint-site identities; the A→P event cannot silently reassign them.

These definitions imply the L-hidden microstate count:

\[
g(x)=\prod_i(v_i)_{d_i}.
\]

The microstate transition process must retain site identities. The macro projection may sum over them, but it is generally not an autonomous Markov chain.

If a future model adds directional site compatibility, site-specific energies, or site-specific kinetics, it is a different model and requires a new degeneracy calculation and fresh P2 audit. Do not retrofit such constraints into this version.

This addendum records model definition only. It does not declare P2-1, P2-2, G1, G2 or G3 accepted.
