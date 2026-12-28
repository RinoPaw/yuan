import csv
import json
from pathlib import Path
from common import (
    A_RATE, DELTA_A, DELTA_B, K_A, K_B, RATIOS,
    equilibrium, external_rates, rate_b, rk4, relative_error,
)

ROOT = Path(__file__).resolve().parent
rows = []
checks = []

for ratio in RATIOS:
    eq = equilibrium(ratio)
    if eq is not None:
        a_eq, b_eq = eq
        residual = (K_A+a_eq)*(K_B+b_eq) - A_RATE*rate_b(ratio)/(DELTA_A*DELTA_B)
        checks.append({"check": f"root_residual_{ratio}", "value": abs(residual), "pass": abs(residual) < 1e-9})

    scenarios = [("near_origin", (0.01, 0.01), "full")]
    if eq is not None:
        damaged = (0.25*eq[0], eq[1])
        scenarios.extend([
            ("damaged_full", damaged, "full"),
            ("damaged_sham", damaged, "full"),
            ("cut_A", damaged, "cut_A"),
            ("stock", damaged, "stock"),
            ("loss_A", (0.0, eq[1]), "full"),
            ("loss_B", (eq[0], 0.0), "full"),
            ("external_loss_A", (0.0, eq[1]), "external"),
            ("external_loss_B", (eq[0], 0.0), "external"),
        ])

    for name, initial, mode in scenarios:
        coarse = rk4(initial, ratio, 160.0, 0.02, mode)
        fine = rk4(initial, ratio, 160.0, 0.01, mode)
        dt_diff = max(abs(coarse[0]-fine[0]), abs(coarse[1]-fine[1]))
        if name == "near_origin":
            error = relative_error(fine, eq) if eq is not None else max(fine)
            passed = error < (0.02 if eq is not None else 0.01)
        elif name in ("damaged_full", "external_loss_A", "external_loss_B"):
            error = relative_error(fine, eq)
            passed = error < 0.02
        elif name == "damaged_sham":
            error = 0.0
            passed = True
        elif name in ("cut_A", "stock"):
            error = max(fine)
            passed = error < 1e-6
        elif name == "loss_A":
            error = fine[1]
            passed = fine[0] == 0.0 and fine[1] < 1e-6
        elif name == "loss_B":
            error = fine[0]
            passed = fine[1] == 0.0 and fine[0] < 1e-6
        else:
            raise AssertionError(name)
        row = {
            "ratio": ratio, "scenario": name,
            "initial_A": initial[0], "initial_B": initial[1],
            "final_A": fine[0], "final_B": fine[1],
            "target_A": "" if eq is None else eq[0],
            "target_B": "" if eq is None else eq[1],
            "error": error, "dt_max_diff": dt_diff,
            "prediction_pass": passed,
        }
        rows.append(row)
        checks.append({"check": f"{ratio}_{name}", "value": error, "pass": passed})
        checks.append({"check": f"{ratio}_{name}_dt", "value": dt_diff, "pass": dt_diff < 1e-5})

    if eq is not None:
        full = next(x for x in rows if x["ratio"] == ratio and x["scenario"] == "damaged_full")
        sham = next(x for x in rows if x["ratio"] == ratio and x["scenario"] == "damaged_sham")
        identical = all(full[k] == sham[k] for k in ("final_A", "final_B"))
        checks.append({"check": f"{ratio}_sham_identical", "value": int(identical), "pass": identical})

with (ROOT / "ode_results.csv").open("w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)

ratio = 4.0
eq = equilibrium(ratio)
calibration = {
    "ratio": ratio,
    "initial": [0.25*eq[0], eq[1]],
    "t5": rk4((0.25*eq[0], eq[1]), ratio, 5.0, 0.005, "full"),
    "equilibrium": eq,
    "external_rates": external_rates(ratio),
}
(ROOT / "calibration_ode.json").write_text(json.dumps(calibration, indent=2) + "\n")

summary = {
    "batch": "reciprocal-constraints-20261225-ode",
    "rows": len(rows),
    "checks": len(checks),
    "failed_checks": [c for c in checks if not c["pass"]],
    "instrument_pass": all(c["pass"] for c in checks),
    "scope": "deterministic instrument calibration only",
}
(ROOT / "ode_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
print(json.dumps(summary, indent=2))
if not summary["instrument_pass"]:
    raise SystemExit(20)
