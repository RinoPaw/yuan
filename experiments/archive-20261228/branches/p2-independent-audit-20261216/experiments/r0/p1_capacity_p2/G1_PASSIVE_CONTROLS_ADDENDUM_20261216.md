# G1 passive-equivalence controls — clarification addendum

**Date:** 2026-12-16  
**Applies to:** G1 protocol candidate 2026-12-16.  
**Status:** candidate definition; still gated by P2 and Rino review.

The earlier site-2-only shorthand is insufficient for the strongest passive-equivalence test. The controls below should replay or match the complete per-node site-occupancy pattern, while preserving the distinction between a true relation and a local inert blocker.

## A-inert: full occupancy replay

For each node and time, record the full occupied-site mask:

\[
O_i(t)\subseteq S(s_i).
\]

In a paired counterfactual branch, replace each occupied endpoint site of each B edge with a local inert blocker. Do not create the B edge, partner identity, geometric relation or relation-catalytic effect. Both endpoints receive their own local blocker. The blocker only consumes that local site; site 2 therefore blocks A→P exactly when occupied.

Replay the parent A occupancy schedule exogenously. If the counterfactual node has a different chemical state, record the scheduled/active/dormant blocker state separately. A site that does not exist in P remains dormant. This is a yoked passive-sufficiency upper bound, not an autonomous model and not an LDB-preserving physical arm.

This control asks: if every local port-occupancy history were preserved but all relational identity and partner coupling were erased, would the A effect remain?

## A-random: independent local occupancy

Use a per-node, per-site independent renewal process for inert blockers. Fit only the marginal occupancy fractions and dwell-time distributions from development A histories, stratified by site index and material state. Freeze all rates before confirmation.

The random process must not depend on:
- B or partner identity;
- spatial contact geometry;
- chemical reaction eligibility or event history;
- occupancy at another node.

A blocker is active only if the corresponding site exists. It consumes that local site and blocks A→P when site 2 is occupied. It does not create an edge, catalytic effect, geometric contact or binding energy.

Report the unmatched temporal autocorrelation, cross-node correlations and state-conditioned dwell-time differences. Do not tune these after confirmation data are observed.

## Accounting and interpretation

Both controls have an external counterfactual occupancy ledger. Do not add latch events to the primary thermodynamic work or entropy-production ledger.

- A≈A-inert: local site occupancy is sufficient; relation identity/partner coupling has not been shown necessary.
- A≈A-random: independent occupancy statistics may be sufficient; spatial and chemical correlations may be unnecessary.
- A>A-inert and A>A-random: the relational organization contributes beyond the matched passive occupancy explanations, subject to all other controls.

These controls improve causal discrimination; they do not by themselves establish G2 or G3.
