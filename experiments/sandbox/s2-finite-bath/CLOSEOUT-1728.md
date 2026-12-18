# ORCH-20261218-1728 | deterministic closeout
Base and raw inputs: b60f6d9, [preregistered PROTOCOL.md](PROTOCOL.md), [published original results](RESULTS.md), and main [2bfabc3](https://github.com/RinoPaw/yuan/commit/2bfabc3). No pilot, new seed, new physical parameter, longer window, or gate promotion. Archived first-batch files are unchanged.

```sh
cd experiments/sandbox/s2-finite-bath
python3 -I -B paper_recompute_1728.py --csv /tmp/paper-steps-1728.csv
base64 -d paper-steps-1728.csv.gz.b64 | gzip -dc | sha256sum
python3 -B recount_1728.py
```

The full 1,025-row intermediate table (bound horizons 0 through 1,024) is archived as [gzip/base64](paper-steps-1728.csv.gz.b64). Decompressed SHA-256: `48985805a01cfc2fe19e71470fdda35be16353e6b0a30e9f15fa576aebacceab`. Compressed SHA-256: `5a4ff9862e4f709d700ceeaa034f45f65705de556f31d7f839cf6d394a9b920d`. For A each state is the two cumulative export counts; each step records remaining mass, absorbed hits and first exits before a hit, and the expected number of counted exports. For B each step records the bound on active inventory, the accumulated mean bound, and the 40-export probability upper bound indexed by remaining horizon. The table is not trajectory data.

| Metric | Frozen report | Deterministic check |
| --- | ---: | ---: |
| A, first joint hit before censoring | 29.1793% | 29.1793% |
| A, dropping the censor | 88.5252% | 88.5252% |
| B, local initial forward intensity, F=24 / F=31 | 0.43594 / 0.56309 | 0.43594 / 0.56309 |
| B, full-fuel mean upper bound / tail upper bound | 20.112 / 13.94% | 20.112 / 13.94% |

B raw bounds are 20.111167636890 and 0.139367832537; the published upper bounds are rounded outward, not to nearest. A's finite-horizon live, hit and pre-hit censor masses at step 1,024 are 0.015339088891, 0.291793456439, 0.692867454670. A's fixed inventory null has internal net production zero.

The accounting patch writes both gross proposal/eligibility and pre-exit proposal/eligibility counters. A crossing remains in the per-ticket material ledger and has a dedicated marker, but contributes neither opportunity numerator nor denominator. Raw JSONL schema is unchanged. The offline reader checks actual archived pre/post, signed decision, physical rule, material accounting, window exit, each legacy row and digest. It does not call the seeded pilot. This is validation of a reporting correction, not fresh simulation.

```text
PASS crossing fixture K_X 21->22: material L_X 20->21; in-risk numerator and denominator stay 20; crossing=1
PASS exact legacy rows
tickets=16384; mutual X/Y proposals=632/582 eligible+accepted=28/24 fuel=445/392
weak X/Y proposals=632/582 eligible+accepted=26/15 fuel=436/398
max per family/window=8; passing pairs=0/8; template return=0; crossing=0; full windows=16
```

One archive read/check took 0.200 seconds on rino-tx (Python 3.14.4). This is only the offline bookkeeping benchmark, not a timing measurement of an A pilot.
