# WATCH-0651 · matched per-site clock alpha control

Frozen code/rules/seeds/stop `06a2ae14f7a3fe6b8097ac47c5747eaa07850c7f`. g++ 14.2.0, -std=c++17 -O2 -Wall -Wextra; fixed baseline plus `./native_clock --catalyst`; exit 0.

```text
8x8 EQ statuses=IAIRAAAI ticks=8 F-in=1 F-out=1 net-F=0 ledger=LDB=PASS
8x8 DRIVE statuses=IAIRAAAI ticks=8 F-in=1 F-out=1 net-F=0 ledger=LDB=PASS
32x32 EQ statuses=IAIRAAAI ticks=8 F-in=1 F-out=1 net-F=0 ledger=LDB=PASS
32x32 DRIVE statuses=IAIRAAAI ticks=8 F-in=1 F-out=1 net-F=0 ledger=LDB=PASS
8x8 EQ paired=1 cat=0 ticks=16384 eligible-C1=45 skipped=13792 illegal=2347 rejected=155 accepted=90 reaction=58 F-in=18 F-out=14 net-conversion=8 ledger=LDB=PASS
8x8 EQ paired=1 cat=1 ticks=16384 eligible-C1=41 skipped=13792 illegal=2365 rejected=124 accepted=103 reaction=71 F-in=18 F-out=14 net-conversion=9 ledger=LDB=PASS
8x8 DRIVE paired=1 cat=0 ticks=16384 eligible-C1=39 skipped=13792 illegal=2331 rejected=178 accepted=83 reaction=63 F-in=14 F-out=6 net-conversion=9 ledger=LDB=PASS
8x8 DRIVE paired=1 cat=1 ticks=16384 eligible-C1=39 skipped=13792 illegal=2352 rejected=147 accepted=93 reaction=73 F-in=14 F-out=6 net-conversion=7 ledger=LDB=PASS
32x32 EQ paired=1 cat=0 ticks=262144 eligible-C1=892 skipped=220066 illegal=39104 rejected=1836 accepted=1138 reaction=992 F-in=86 F-out=60 net-conversion=110 ledger=LDB=PASS
32x32 EQ paired=1 cat=1 ticks=262144 eligible-C1=863 skipped=220066 illegal=39179 rejected=1418 accepted=1481 reaction=1335 F-in=86 F-out=60 net-conversion=113 ledger=LDB=PASS
32x32 DRIVE paired=1 cat=0 ticks=262144 eligible-C1=914 skipped=220066 illegal=39064 rejected=1922 accepted=1092 reaction=994 F-in=69 F-out=29 net-conversion=112 ledger=LDB=PASS
32x32 DRIVE paired=1 cat=1 ticks=262144 eligible-C1=873 skipped=220066 illegal=39133 rejected=1500 accepted=1445 reaction=1349 F-in=68 F-out=28 net-conversion=111 ledger=LDB=PASS
```

Engineering scope passed: C=1 visible, unchanged by every paired reverse, exact paired expected weight ratio and ledger checked at every relevant tick. Common 128 base-equivalents per site, 256 dummy-inclusive virtual tickets per site. DRIVE net conversion on−off is −2/64 and −1/1024 per site for this one fixed seed; gross reaction counts rose by 10 and 355, respectively. EQ net transient discrepancies +1 and +3 are not equilibrium currents; initial state is not Gibbs. Boundary fuel-only exchange with no W export, no transport, no distributed supply, and a structured starting inventory: no conclusion about steady net production, spontaneous organization, R0 or physical scaling. Stop this branch of kinetic-only parameter amplification under these fixed conditions per the preregistered weak-signal rule, without new seeds or horizon. Compare independent S2 startup/spatial implementation; if a later physically distinct supply/transport design is authorized, treat it as a separate experiment rather than an extension or reclassification of this one.
