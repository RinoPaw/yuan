# WATCH-0601 · S1 common proposal clock

Frozen no-seed fixture: `f6d91b598a610f8e0b89ff51018cdaeedac81c67` / `native_clock.cpp`. Original headers compared in WATCH-0541. Commands and I/R/A tape frozen in source. Compiled with g++ 14.2.0, -std=c++17 -O2 -Wall -Wextra; ran exit 0.

```text
8x8 EQ statuses=IAIRAAAI ticks=8 F-in=1 F-out=1 net-F=0 ledger=LDB=PASS
8x8 DRIVE statuses=IAIRAAAI ticks=8 F-in=1 F-out=1 net-F=0 ledger=LDB=PASS
32x32 EQ statuses=IAIRAAAI ticks=8 F-in=1 F-out=1 net-F=0 ledger=LDB=PASS
32x32 DRIVE statuses=IAIRAAAI ticks=8 F-in=1 F-out=1 net-F=0 ledger=LDB=PASS
```

One proposal clock counts legal, illegal and rejected tickets. Slot 3 interconverts P+F and A+W; a single existing slot 4 F entry/exit pair is used, not W export or new distributed supply. Source counts per tick reconstruct M/F/W/A, bidirectional LDB, and complete end-state restore. Bath-specific acceptance is evaluated; the fixed tape is not a stochastic bath trajectory or a flux comparison. Catalyst off, no seeds or P2/G1/A1. Next: wire native random proposal stream to the same clock and test in a short alpha=0 development smoke before catalytic and scale comparisons. S2 remains nonspatial startup/rate fixtures.
