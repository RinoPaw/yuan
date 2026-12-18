# S1 spatial support result · 06:00

Verified exact source blob at `a17c60b8328a0b2044f61cbf646c43f58103f88a` in V8, invoking its deterministic `verify()` entry. Standalone equivalent: `node experiments/sandbox/s1-rate-fixture/spatial.mjs`. No dynamic model, dev or formal seeds, physical change, or run. The source records fixed candidate geometry, controls and pass criteria before evaluation.

```text
8x8: pairs=112 boundary=28 uniform=64 spectator histogram={"3":8,"4":20,"5":24,"6":60}
32x32: pairs=1984 boundary=124 uniform=1024 spectator histogram={"3":8,"4":116,"5":120,"6":1740}
PASS: spatial support, reversal invariant spectator set, feed proposal normalization
```

These are unordered *candidate* endpoint pairs, not eligible reactions, real proposals, or accepted flux. Each candidate has its unchanged spectator pool defined outside the two writable endpoints; swap endpoint ordering and the pool remains identical. This is a necessary address-level condition for a shared kinetic multiplier, not proof that any future spectator value remains unchanged across an actual reaction. The distribution of pool sizes changes with the boundary fraction, so don't conflate larger catalyst opportunities with improved chemistry. Feed supports differ but both give the same normalized mass per external draw; externally fixed overall intensity and actual acceptance still need a model. No claim of a running S1/S2 world, P2/G1/A1 upgrade, or formal validation. Next isolated step is to connect one already-approved reaction with its inverse and verify the read/write boundary, then only after the required physical approval enable candidate dynamics.
