Frozen c103bf0503d7a293229d2520cbc57fa874e1a633, ran exact remote source in hosted V8, invoking verifySpatial() and runPersistence(). Block arrays: [Y births,Y deaths,rebirth after prior decay,both active at end,net conversion].

```
2x2 candidates=256 legal=56 support-by-mode=0,16,16,24 exact-LDB=PASS conservation=PASS
8x8 startup=1 X-to-Y=2 Y-to-X=12(reverse) inventory=PASS LDB=PASS
32x32 startup=1 X-to-Y=2 Y-to-X=12(reverse) inventory=PASS LDB=PASS
{"n":8,"coupling":0,"births":0,"deaths":0,"net":1,"stats":[[0,0,0,0,0],[0,0,0,0,2],[0,0,0,0,1],[0,0,0,0,2],[0,0,0,0,2],[0,0,0,0,2],[0,0,0,0,0],[0,0,0,0,1]]}
{"n":8,"coupling":2,"births":4,"deaths":3,"net":2,"stats":[[0,0,0,0,0],[1,0,0,1,3],[0,0,0,0,2],[0,0,0,0,3],[2,2,1,0,2],[0,0,0,0,2],[1,0,0,0,2],[0,1,0,0,2]]}
{"n":32,"coupling":0,"births":0,"deaths":0,"net":26,"stats":[[0,0,0,0,12],[0,0,0,0,21],[0,0,0,0,20],[0,0,0,0,19],[0,0,0,0,18],[0,0,0,0,25],[0,0,0,0,25],[0,0,0,0,26]]}
{"n":32,"coupling":2,"births":44,"deaths":25,"net":39,"stats":[[1,1,0,0,12],[3,2,0,1,24],[5,3,0,1,22],[7,4,0,1,25],[1,0,1,3,25],[10,6,2,1,29],[9,6,2,2,38],[8,3,2,3,39]]}
```

This is a closed, finite seeded fixture with tiled disconnected units and no new supply law; tests reversible turnover and cannot establish sustained positive net output. Retain negative readouts without extension or reseeding; no formal seed, search, P2/G1/A1.
