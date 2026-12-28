# S2 spatial first-run FAIL

Frozen source `34f1f16`; no seed. Executed exact remote blob in hosted V8 (called `verifySpatial()`). Observed `Error: paired support census`. All 2×2 loops and their internal inverse/LDB/conservation assertions had finished before that final assertion. Neither 8×8 nor 32×32 reached.

Initial hard-coded prediction 64 was incorrect. Independent factorization: each target sees 2 candidate fuel sites; per target–fuel pair there are 16 assigned states, 8 chemically eligible. Mode order (basal,coupling)=(0,0),(0,2),(1,0),(1,2): X yields 0/4/8/8; Y yields 0/4/0/4. Across two candidate fuel sites these mean (0,16,16,24), total 56. The original run remains failed; a new test checks all four mode counts, no change to rules/seeds or local physics.
