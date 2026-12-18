# S2 paired basal-start fixture · WATCH-0451

Frozen code/parameters: `5420daeabf1606994e7629bcb7c2ebe627ff43a4` in this branch. No seeds. Scope: two occupancy bits, inactive/active inventory each conserved; forward base 1, reverse 4, symmetric basal+catalytic amplitude; the three modes and expected sets are in the committed source. This is not a spatial reactor. Pass: support paired, EQ integer-weighted pair flux balances, both inventories conserved, all three reachability sets match the source. Intended standalone command from this directory: `node startup-rates.mjs`.

Executed the exact GitHub blob in a V8 JS isolate (read-back equality checked), invoking `verify()`. Output:

```text
catalysis only: 0
X basal + mutual: 0 1 2 3
X basal only: 0 1
PASS: paired support, exact EQ flows, inventory and startup reachability
```

State numbers are bit masks (bit 0 = X, bit 1 = Y). Catalysis-only empty state is absorbing; a basal X path opens X then Y; turning coupling off leaves no route to Y. Each allowed toggle has a reverse sharing the multiplier. Basal flags encode a design choice, not a fitted rate. No stochastic dynamics, no spontaneous time-to-formation, no claim of actual spatial S2, persistence or R0. Keep PR #22 as a draft until normal independent review. No authorized baseline/physical edits.
