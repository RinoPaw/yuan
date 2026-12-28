import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
A_RATE, DELTA_A, DELTA_B, K_A, K_B = 4.0, 0.8, 0.6, 1.2, 0.7
SEEDS = list(range(912251001, 912251017))


def independent_equilibrium():
    b = 0.4032
    gamma = A_RATE*b/(DELTA_A*DELTA_B)
    lo, hi = 0.0, A_RATE/DELTA_A
    for _ in range(200):
        a = (lo+hi)/2
        other = b*a/(DELTA_B*(K_A+a))
        if (K_A+a)*(K_B+other) < gamma:
            lo = a
        else:
            hi = a
    a = (lo+hi)/2
    return a, b*a/(DELTA_B*(K_A+a))


def read_csv(name):
    with (ROOT/name).open(newline="") as f:
        return list(csv.DictReader(f))


checks = []
ode = read_csv("ode_results.csv")
checks.append({"check": "ode_row_count", "value": len(ode), "pass": len(ode) == 21})
particle = read_csv("particle_runs.csv")
calibration = read_csv("calibration_runs.csv")
checks.append({"check": "particle_row_count", "value": len(particle), "pass": len(particle) == 128})
checks.append({"check": "calibration_row_count", "value": len(calibration), "pass": len(calibration) == 48})
checks.append({"check": "seed_coverage", "value": sorted({int(r["seed"]) for r in particle}) == SEEDS, "pass": sorted({int(r["seed"]) for r in particle}) == SEEDS})

ea, eb = independent_equilibrium()
recomputed = []
for r in particle:
    recovered = float(r["final_A"]) >= 0.5*float(r["target_A"]) and float(r["final_B"]) >= 0.5*float(r["target_B"])
    recomputed.append((r["branch"], recovered))
for branch in ("cut_A", "stock", "loss_A", "loss_B"):
    count = sum(recovered for name, recovered in recomputed if name == branch)
    checks.append({"check": "independent_"+branch, "value": count, "pass": count == 0})
full_count = sum(recovered for name, recovered in recomputed if name == "full")
checks.append({"check": "independent_full_recovery", "value": full_count, "pass": full_count >= 13})
for branch in ("external_loss_A", "external_loss_B"):
    count = sum(recovered for name, recovered in recomputed if name == branch)
    checks.append({"check": "independent_"+branch, "value": count, "pass": count >= 13})

ode_summary = json.loads((ROOT/"ode_summary.json").read_text())
particle_summary = json.loads((ROOT/"particles_summary.json").read_text())
checks.append({"check": "declared_ode_gate", "value": ode_summary["instrument_pass"], "pass": ode_summary["instrument_pass"] is True})
checks.append({"check": "declared_particle_gate", "value": particle_summary["instrument_pass"], "pass": particle_summary["instrument_pass"] is True})
result = {
    "independent_equilibrium": [ea, eb],
    "checks": checks,
    "verification_pass": all(c["pass"] for c in checks),
    "scope": "independent output recomputation, not independent scientific validation",
}
(ROOT/"independent_check.json").write_text(json.dumps(result, indent=2)+"\n")
print(json.dumps(result, indent=2))
if not result["verification_pass"]:
    raise SystemExit(22)
