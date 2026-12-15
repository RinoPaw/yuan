# yuan-experiments extraction 2026-12-15

Source: `D:\yuan-experiments` on rino-pc (46 top-level experiment directories, 49905 files, 8170099564 bytes). Extracted before local deletion, user approved 2026-12-15.

Kept verbatim: reports (md/txt), own code (py/cpp/shader, excluding vendored `packages/`), configs, summary/metrics/results JSON, small CSV tables, small logs. Deleted locally without copying: raw trajectories and checkpoints (.bin/.npz/.branches/.parents/.snap/.edges), per-run result/state/complete/probe/targets JSON, parents/channels history text, binaries, vendored dependencies. Reproduction relies on kept code + parameters + seeds + summaries, per Rino's 2026-12-10 rule.

Kept: 897 files, 15138520 bytes. Excluded large files (>=1MB) listed with SHA-256 in EXCLUDED_RAW.tsv: 1117 files.

## Kept by extension

- .json: 343 files, 8644775 bytes
- .csv: 246 files, 4583201 bytes
- .cpp: 63 files, 442420 bytes
- .ndjson: 2 files, 362664 bytes
- .py: 137 files, 357862 bytes
- .jsonl: 8 files, 325137 bytes
- .log: 35 files, 262069 bytes
- .md: 26 files, 95658 bytes
- .hpp: 12 files, 45426 bytes
- .comp: 3 files, 10701 bytes
- .txt: 20 files, 6355 bytes
- .ps1: 2 files, 2252 bytes

## All files by extension (including deleted raw)

- .bin: 33216 files, 6004884640 bytes
- .npz: 837 files, 1519852821 bytes
- .csv: 313 files, 149399223 bytes
- .branches: 476 files, 123171770 bytes
- .txt: 62 files, 116043338 bytes
- .pyd: 106 files, 56092160 bytes
- .json: 7550 files, 40839604 bytes
- .parents: 476 files, 30379882 bytes
- .py: 1125 files, 22381355 bytes
- .snap: 52 files, 21162073 bytes
- .dll: 1 files, 20262912 bytes
- .edges: 2868 files, 11747328 bytes
- .exe: 89 files, 11652057 bytes
- .trace: 4 files, 9951156 bytes
- .part: 64 files, 8030729 bytes
- .spv: 397 files, 5900508 bytes
- .parent: 48 files, 5219884 bytes
- .dat: 26 files, 1842938 bytes
- .npy: 10 files, 1618024 bytes
- .selected: 476 files, 1446124 bytes
- .log: 36 files, 1272656 bytes
- .hazards: 442 files, 1079851 bytes
- .windows: 490 files, 924916 bytes
- .states: 48 files, 764279 bytes
- .jsonl: 9 files, 727455 bytes
- .cpp: 63 files, 442420 bytes
- .counts: 48 files, 414900 bytes
- .final: 60 files, 404310 bytes
- .ndjson: 2 files, 362664 bytes
- .pyc: 23 files, 289133 bytes
- .pxd: 12 files, 244367 bytes
- (none): 14 files, 216412 bytes
- .sav: 48 files, 216099 bytes
- .arff: 16 files, 210729 bytes
- .a: 106 files, 188864 bytes
- .md: 27 files, 97181 bytes
- .wav: 22 files, 72226 bytes
- .mat: 111 files, 70756 bytes
- .pyi: 14 files, 45836 bytes
- .hpp: 12 files, 45426 bytes

## Top-level directories

| directory | total bytes | files | kept files | kept bytes |
|---|---:|---:|---:|---:|
| batch28 | 4505126283 | 1293 | 10 | 28462 |
| batch29 | 652729719 | 16230 | 225 | 872061 |
| 9D1-coordination-pilot-20261209 | 623365741 | 249 | 8 | 83259 |
| 9D0-calibration-20261209 | 598437096 | 249 | 8 | 90305 |
| c0-seeded-motif-20261210-v1 | 299629809 | 550 | 84 | 615981 |
| v32-p2-20261213 | 234657108 | 1673 | 7 | 23746 |
| v32-split-damage-20261214 | 183870814 | 1325 | 15 | 399609 |
| 9D0-20261209 | 152245266 | 225 | 8 | 66101 |
| batch31 | 99647078 | 856 | 27 | 1082084 |
| batch34 | 80552733 | 1625 | 13 | 650088 |
| 9D0-feasibility-confirm-20261209 | 62257988 | 30 | 6 | 14420 |
| v32-successor-effect-20261214 | 61739139 | 464 | 12 | 323271 |
| batch46 | 52708821 | 3098 | 22 | 559107 |
| batch41 | 47078572 | 2374 | 18 | 718764 |
| batch39 | 43928618 | 2867 | 15 | 1435589 |
| v32-p3-20261213 | 43616635 | 116 | 7 | 535352 |
| batch40 | 41801313 | 2122 | 22 | 470276 |
| v32-chemical-successor-20261214 | 40039365 | 679 | 11 | 283604 |
| 9D1-nav-pilot-20261209 | 35587921 | 53 | 4 | 15350 |
| 9D1-nav-pilot-r1-20261209 | 35579608 | 54 | 6 | 22048 |
| batch30 | 34815936 | 275 | 20 | 467743 |
| batch38 | 31988958 | 884 | 46 | 621415 |
| batch35 | 31425192 | 4301 | 24 | 1034913 |
| batch47 | 28037626 | 1231 | 12 | 294982 |
| batch37 | 23209045 | 2065 | 13 | 986164 |
| batch48 | 17694725 | 982 | 19 | 373217 |
| batch33 | 17577198 | 418 | 13 | 615395 |
| batch32 | 14732683 | 73 | 15 | 25294 |
| batch43 | 10486854 | 667 | 23 | 460318 |
| batch42 | 10281441 | 648 | 21 | 361356 |
| v32-overlap-20261214 | 10126583 | 38 | 4 | 33417 |
| batch36 | 9677819 | 978 | 16 | 536059 |
| batch44 | 8556670 | 590 | 20 | 395902 |
| r0-a1a1-observer-20261209 | 8152142 | 98 | 9 | 12510 |
| v32-succession-20261214 | 6509587 | 38 | 4 | 52647 |
| batch49 | 5778670 | 75 | 2 | 10606 |
| batch45 | 4429663 | 267 | 46 | 171801 |
| r0-a1-physics-20261209 | 788641 | 54 | 28 | 131240 |
| r0-a1-final-20261209 | 501463 | 35 | 16 | 30835 |
| batch29-dot-watch-20261209 | 182458 | 2 | 2 | 182458 |
| r0-a1-scale-restored-20261210 | 164308 | 2 | 1 | 19283 |
| driven-turnover-pc-20261211-a | 141333 | 10 | 6 | 11683 |
| driven-topology-pc-20261211-b | 93393 | 9 | 5 | 8518 |
| c0-constructive-closure-20261210-v1 | 71595 | 2 | 1 | 4664 |
| m4-p3-observation-20261211 | 69331 | 28 | 0 | 0 |
| precursor-closure-pc-20261211-a | 4925 | 2 | 2 | 4925 |
| r0-a1-scale-20261209 | 1698 | 1 | 1 | 1698 |
