import csv
import json
import math
from pathlib import Path
import numpy as np
from common import (
    A_RATE, DELTA_A, DELTA_B, K_A, K_B,
    equilibrium, external_rates,
)

ROOT = Path(__file__).resolve().parent
RATIO = 4.0
B_RATE = 0.4032
SEEDS = list(range(912251001, 912251017))
EQ = equilibrium(RATIO)
EXT = external_rates(RATIO)


def simulate(seed, omega, branch, t_final):
    rng = np.random.default_rng(seed)
    target_a = int(round(omega * EQ[0]))
    target_b = int(round(omega * EQ[1]))
    damaged_a = int(round(0.25 * target_a))
    if branch in ("loss_A", "external_loss_A"):
        a, b = 0, target_b
    elif branch in ("loss_B", "external_loss_B"):
        a, b = target_a, 0
    else:
        a, b = damaged_a, target_b

    external = branch.startswith("external_")
    cut_a = branch in ("cut_A", "stock")
    cut_b = branch == "stock"
    births_internal_a = births_internal_b = 0
    births_external_a = births_external_b = 0
    events = 0
    t = 0.0

    while t < t_final:
        if external:
            rate_birth_a = omega * EXT[0]
            rate_birth_b = omega * EXT[1]
        else:
            rate_birth_a = 0.0 if cut_a else A_RATE * b / (K_B + b/omega)
            rate_birth_b = 0.0 if cut_b else B_RATE * a / (K_A + a/omega)
        rate_death_a = DELTA_A * a
        rate_death_b = DELTA_B * b
        total = rate_birth_a + rate_birth_b + rate_death_a + rate_death_b
        if total <= 0.0:
            break
        tau = -math.log(float(rng.random())) / total
        if t + tau > t_final:
            break
        t += tau
        events += 1
        draw = float(rng.random()) * total
        if draw < rate_birth_a:
            a += 1
            if external:
                births_external_a += 1
            else:
                births_internal_a += 1
        elif draw < rate_birth_a + rate_birth_b:
            b += 1
            if external:
                births_external_b += 1
            else:
                births_internal_b += 1
        elif draw < rate_birth_a + rate_birth_b + rate_death_a:
            a -= 1
        else:
            b -= 1

    recovered = a >= 0.5*target_a and b >= 0.5*target_b
    return {
        "seed": seed, "omega": omega, "branch": branch, "t_final": t_final,
        "final_A": a, "final_B": b,
        "target_A": target_a, "target_B": target_b,
        "internal_births_A": births_internal_a,
        "internal_births_B": births_internal_b,
        "external_births_A": births_external_a,
        "external_births_B": births_external_b,
        "events": events, "recovered": recovered,
    }


branches = ["full", "cut_A", "stock", "sham", "loss_A", "loss_B", "external_loss_A", "external_loss_B"]
runs = []
for seed in SEEDS:
    for branch in branches:
        runs.append(simulate(seed, 200, branch, 80.0))

calibration = []
for omega in (50, 200, 800):
    for seed in SEEDS:
        calibration.append(simulate(seed, omega, "full", 5.0))

with (ROOT / "particle_runs.csv").open("w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(runs[0]))
    writer.writeheader()
    writer.writerows(runs)
with (ROOT / "calibration_runs.csv").open("w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(calibration[0]))
    writer.writeheader()
    writer.writerows(calibration)

checks = []
full = [r for r in runs if r["branch"] == "full"]
checks.append({"check": "full_recovery", "value": sum(r["recovered"] for r in full), "required": ">=13/16", "pass": sum(r["recovered"] for r in full) >= 13})
checks.append({"check": "full_internal_births", "value": sum(r["internal_births_A"] > 0 and r["internal_births_B"] > 0 for r in full), "required": "16/16", "pass": all(r["internal_births_A"] > 0 and r["internal_births_B"] > 0 for r in full)})
for branch in ("cut_A", "stock", "loss_A", "loss_B"):
    selected = [r for r in runs if r["branch"] == branch]
    count = sum(r["recovered"] for r in selected)
    checks.append({"check": branch+"_no_recovery", "value": count, "required": "0/16", "pass": count == 0})
for branch in ("external_loss_A", "external_loss_B"):
    selected = [r for r in runs if r["branch"] == branch]
    count = sum(r["recovered"] for r in selected)
    checks.append({"check": branch+"_external_recovery", "value": count, "required": ">=13/16", "pass": count >= 13})

sham_identical = 0
for seed in SEEDS:
    f = next(r for r in full if r["seed"] == seed)
    s = next(r for r in runs if r["seed"] == seed and r["branch"] == "sham")
    keys = ("final_A", "final_B", "internal_births_A", "internal_births_B", "external_births_A", "external_births_B", "events")
    sham_identical += int(all(f[k] == s[k] for k in keys))
checks.append({"check": "sham_bitwise_identity", "value": sham_identical, "required": "16/16", "pass": sham_identical == 16})

ode = json.loads((ROOT / "calibration_ode.json").read_text())
cal800 = [r for r in calibration if r["omega"] == 800]
mean_a = sum(r["final_A"] for r in cal800) / len(cal800) / 800
mean_b = sum(r["final_B"] for r in cal800) / len(cal800) / 800
cal_error = max(abs(mean_a-ode["t5"][0])/ode["t5"][0], abs(mean_b-ode["t5"][1])/ode["t5"][1])
checks.append({"check": "omega800_calibration", "value": cal_error, "required": "<0.10", "pass": cal_error < 0.10})

summary = {
    "batch": "reciprocal-constraints-20261225-particles",
    "scope": "developmental finite-particle instrument check; not independent validation",
    "seeds": SEEDS,
    "main_runs": len(runs),
    "calibration_runs": len(calibration),
    "calibration_mean_A": mean_a,
    "calibration_mean_B": mean_b,
    "checks": checks,
    "instrument_pass": all(c["pass"] for c in checks),
}
(ROOT / "particles_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
print(json.dumps(summary, indent=2))
if not summary["instrument_pass"]:
    raise SystemExit(21)
