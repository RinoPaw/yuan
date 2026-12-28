# ORCH-20261219-0139 · synthetic identity observer
Scope: deterministic zero-ticket test of the observer interface. The identity overlays are deliberately constructed reference cases. Neither one identifies actual archive individuals, nor supplies evidence for 3→2 instance handover, spontaneous emergence, or P2/G1/A1. No kernel import, dynamics, RNG or seed-file read.

## Frozen sources
- [113a24d / ROUTE_LEDGER.md, lines 11–14](https://github.com/RinoPaw/yuan/blob/113a24df8a767a8488465dbbfa498c859399d0e1/ROUTE_LEDGER.md#L11-L14), already in main: “以 … 为固定反例，构造两条明确标为合成的历史。一次让初始 Y 先离场，一次让后生 Y 先离场并让初始 Y 留到窗尾。记录激活来源、实际参与者、产物及退出，分清材料身份和连续活性。” “去掉身份，两条应还原同一份原始计数与事件顺序，判为未知。”
- [72e3309d / s2-handoff/README.md, lines 29–33](https://github.com/RinoPaw/yuan/blob/72e3309d84b60fd2f03727ea6ac5dd2cba4b2cdf/experiments/sandbox/s2-handoff/README.md#L29-L33) names pair 0 mutual at tickets 244, 343, 392, 513, 548, 634, and gives the two opposite interpretations. Its readout lines 11–15 and 23–46 describe the original receipt schema and accepted count changes.
- The byte-locked input and independent expected old summary are [the archived pair-0 mutual window under b60f6d9](https://github.com/RinoPaw/yuan/tree/b60f6d965e38db95233a202cefc7aee0b1dd3792/experiments/sandbox/s2-finite-bath). The 1,024 original JSONL lines are retained byte-for-byte. Protocol lines 6, 10 and 12, and post-merge recount lines 38–79, define the old six counts, counters, and ledger order `[I+, I−, R, L]`. No batch results are recalculated beyond the chosen window.
- Kernel lines 9–12 and 20–36 are documentation references only. A recorded rank is exchangeable; this observer does not attach persistent meaning to a rank or add identity to the old ticket format.

## Two synthetic overlays, same old event order
Each attachment carries the affected `material` identity, a separate `active_spell` identity, and `origin` (initially active or activated in this window). On an accepted activation it also names the actual opposite-family `reader_material` and its still-live `reader_spell`. That relation records participation in activation, not material descent, and activation itself does not make a new carrier. Exports remove that concrete material and end that spell. State checks cover all original rows; tags are supplied only for the ten actual accepted family events. The fixture rejects return/reverse, censoring, missing labels, discontinuous use and invalid origin outside this preselected scope.

| Old ticket | Founder Y exits (synthetic) | Later Y exits (synthetic) |
|---|---|---|
| 244 | Existing inactive Y01 activates (Y@244) with X00/X@0 as participant | Same |
| 343 | X00/X@0 exits | Same |
| 392 | X01/X@392 activates; Y00/Y@0 participates | Same |
| 513 | Y00/Y@0 exits | Y01/Y@244 exits |
| 548 | X01/X@392 exits | Same |
| 634 | Y01/Y@244 participates in X02/X@634 activation after both founders have exited | Y00/Y@0 participates in the same X activation while founder Y survives |
| 693 / 747 / 903 / 924 | Remaining Y activations and exits assigned without interrupting Y@244 | Same assignments without interrupting Y@0 |

The rule reports the first accepted production using an in-window, continuously active opposite-family instance after both founder materials have exported. The positive overlay reaches it at 634. The second overlay has no such event by 1,024. When identity is absent, both assignments are admissible for precisely the same bytes, so the observed old window remains UNKNOWN. A match requires exact wire order and every archived summary field, including aggregate ledgers, both directions of fuel exchange and terminal inventory. The test says nothing about identity recoverability when reverse reactions, returns, or censoring occur.

## Reproduce (standard-library Python; run in this directory)
```sh
python3 -I -B identity_interface_0139.py
python3 -B -m unittest -v test_identity_interface_0139.py
```
Both commands only read archives and write stdout/stderr. The successive protocol question, should Rino later authorize it, is whether a forward logger can carry legitimate identity without changing native behavior; this offline fixture is not that integration.
