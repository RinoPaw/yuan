# WATCH-0631 · α=0 random proposal clock

Code, development seed domain, four-arm scope, checks and stopping were frozen at `d9b6182c77364ec2a1641a98f9f046c28c453f63` before execution. Read the four source blobs back at this commit, compiled with the documented command, ran `./native_clock` and `./native_clock --smoke`, exit 0.

```text
g++ (Debian 14.2.0-19) 14.2.0
8x8 EQ statuses=IAIRAAAI ticks=8 F-in=1 F-out=1 net-F=0 ledger=LDB=PASS
8x8 DRIVE statuses=IAIRAAAI ticks=8 F-in=1 F-out=1 net-F=0 ledger=LDB=PASS
32x32 EQ statuses=IAIRAAAI ticks=8 F-in=1 F-out=1 net-F=0 ledger=LDB=PASS
32x32 DRIVE statuses=IAIRAAAI ticks=8 F-in=1 F-out=1 net-F=0 ledger=LDB=PASS
8x8 EQ skipped=27418 illegal=4894 rejected=101 accepted=355 reaction=235 F-in=63 F-out=57 net-conversion=7 ledger=LDB=PASS
8x8 DRIVE skipped=27418 illegal=4886 rejected=145 accepted=319 reaction=252 F-in=39 F-out=28 net-conversion=8 ledger=LDB=PASS
32x32 EQ skipped=27418 illegal=4935 rejected=90 accepted=325 reaction=290 F-in=26 F-out=9 net-conversion=102 ledger=LDB=PASS
32x32 DRIVE skipped=27418 illegal=4933 rejected=96 accepted=321 reaction=290 F-in=26 F-out=5 net-conversion=102 ledger=LDB=PASS
```

Four 32,768-ticket arms reuse native `sample_key06`; each tick is counted even when the reduced sandbox excludes the proposal, or when admissible proposals are illegal/rejected. F exchange is boundary-only. The reduced model jointly checks occupancy, exchange and conversion bookkeeping plus reverse/write LDB properties; alpha=0 disables catalyst. This short engineering check does not estimate scale-dependent production, supply effects or comparative flux (fixed number of global tickets and one shared seed pair). No formal seed or gate, no search. S2 remains nonspatial. Next: bounded symmetric catalytic acceleration and compare per-site clocks at 8/32, after locking controls.