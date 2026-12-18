# ORCH-20261218-2351 | Per-family S2 reporting

This branch adds only an offline reporter, its fixtures and this note. The PR #26 kernel, RNG call order, cutoff logic, ticket format, and archived original report are untouched. The reporter never imports the kernel. No A or other new trajectories were generated.

For each `pair`/`arm`, preserve every legacy field including `end` and `four_counts_order_Iplus_Iminus_R_L`. Under each new view, `by_family.X` and `by_family.Y` report:
- `net_internal_J = Iplus - Iminus`: no initial inventory or return counted as production.
- `net_export_E = L - R`: includes outward release of initial inventory, with return deducted.
- `delta_inventory = N_end - N_initial`: verified to equal `J - E` on every read ticket.

`decision_before_first_crossing` stops before the first crossing ticket; `material_including_crossing` includes that ticket. The recorded `first_joint_net_target_tick` is a **material readout only**: both families must have `min(J,E) >= 18` on the same valid ticket. The original opportunity gate and efficacy outcome are copied and not reinterpreted. Reported amounts do not identify the provenance of any exported physical template.

```sh
cd experiments/sandbox/s2-finite-bath
python3 -B test_family_report_2351.py
python3 -B recount_1728.py
python3 -I -B paper_recompute_1728.py --csv /dev/null
python3 -I -B family_report_2351.py first-batch.jsonl.gz.b64 first-batch.json > /tmp/s2-enriched-2351.json
```

All four fixtures passed on the archived input, including stock-only A (fails), two-family net-production and export B (passes), nonzero synthetic crossing with distinct cutoffs, and exact preservation of legacy report fields. Original archive verification passed: 16,384 tickets, 16 complete windows, 0 crossing, 0 template returns; mutual 632/582, 28/24, 445/392, and weak 632/582, 26/15, 436/398; max 8 outward per family/window, 0/8 qualifying pairs. The unchanged analytic script still reports A 29.1793% and 88.5252%. No seeded kernel entry point was invoked. Extended report SHA-256: `72e34b093278fd772533007878de350a9075c1ff25e68aa2fce07633c5d05401`.
