"""Independent ABAC comparison: Yuan vs Frozen Pretrained MLP vs Online Fine-tuned MLP.

Uses the exact same external encounter stream as 03-crystals/yuan.py (seeds 83162001..83162192).
Pretraining for the MLP baselines is strictly offline on synthetic Phase-A (y = x * z) data
with a separate RNG stream (never touching the evaluation seeds' exogenous encounter stream).
"""
from __future__ import annotations

import csv
import gzip
import hashlib
import json
import os
import sys
import time
from dataclasses import dataclass
from pathlib import Path
import numpy as np

CRYSTAL_DIR = Path("/home/ubuntu/yuan-research-notes/survival-20261221/03-crystals")
OUT_DIR = Path("/home/ubuntu/yuan-research-notes/survival-20261221/mlp-baseline-abac")

if str(CRYSTAL_DIR) not in sys.path:
    sys.path.insert(0, str(CRYSTAL_DIR))

import yuan as y  # noqa: E402


@dataclass
class MLPConfig:
    hidden_dim: int = 32
    lr: float = 0.03
    weight_decay: float = 1e-4
    pretrain_steps: int = 4000
    pretrain_batch: int = 128
    pretrain_seed: int = 20261224


class NumPyMLP:
    """2-layer tanh MLP: (x, z) -> h = tanh(x W1 + b1) -> y_hat = h W2 + b2."""

    def __init__(self, hidden_dim: int = 32, seed: int = 0):
        rng = np.random.default_rng(seed)
        scale1 = np.sqrt(2.0 / 2.0)
        scale2 = np.sqrt(1.0 / hidden_dim)
        self.W1 = rng.normal(0.0, scale1, size=(2, hidden_dim))
        self.b1 = np.zeros(hidden_dim, dtype=np.float64)
        self.W2 = rng.normal(0.0, scale2, size=(hidden_dim, 1))
        self.b2 = np.zeros(1, dtype=np.float64)

    def clone(self) -> "NumPyMLP":
        m = NumPyMLP(self.W1.shape[1], seed=0)
        m.W1 = self.W1.copy()
        m.b1 = self.b1.copy()
        m.W2 = self.W2.copy()
        m.b2 = self.b2.copy()
        return m

    def predict_batch(self, X: np.ndarray) -> np.ndarray:
        h = np.tanh(X @ self.W1 + self.b1)
        return (h @ self.W2 + self.b2).reshape(-1)

    def pretrain_phase_a(self, cfg: MLPConfig) -> None:
        rng = np.random.default_rng(cfg.pretrain_seed)
        for _ in range(cfg.pretrain_steps):
            X = rng.uniform(-1.0, 1.0, size=(cfg.pretrain_batch, 2))
            noise = rng.normal(0.0, 0.035, size=cfg.pretrain_batch)
            target = np.clip(X[:, 0] * X[:, 1] + noise, -1.0, 1.0)
            self.step_sgd(X, target, lr=cfg.lr, weight_decay=cfg.weight_decay)

    def step_sgd(self, X: np.ndarray, target: np.ndarray, lr: float, weight_decay: float) -> None:
        X = np.atleast_2d(X)
        target = np.asarray(target, dtype=np.float64).reshape(-1, 1)
        h = np.tanh(X @ self.W1 + self.b1)
        pred = h @ self.W2 + self.b2
        err = (pred - target) / len(target)  # (N, 1)

        grad_W2 = h.T @ err + weight_decay * self.W2
        grad_b2 = np.sum(err, axis=0)

        dh = err @ self.W2.T
        dz = dh * (1.0 - h * h)
        grad_W1 = X.T @ dz + weight_decay * self.W1
        grad_b1 = np.sum(dz, axis=0)

        self.W1 -= lr * grad_W1
        self.b1 -= lr * grad_b1
        self.W2 -= lr * grad_W2
        self.b2 -= lr * grad_b2


def replay_seed(seed: int, mode: str, base_mlp: NumPyMLP | None, cfg: MLPConfig):
    """Replay all 480 encounters of `seed` using the exact same exogenous stream as yuan.Experiment."""
    rng = np.random.default_rng(seed)
    brain = y.Learner() if mode == "yuan" else None
    skills = y.Skills()
    mlp = base_mlp.clone() if base_mlp is not None else None

    nets = []
    fails = 0
    explores = 0
    mse_all = []
    phase_nets = [0.0, 0.0, 0.0, 0.0]

    for t in range(y.STEPS):
        x = rng.uniform(-1.0, 1.0, size=(4, 2))
        dist = rng.uniform(0.2, 1.4, size=4)
        noise = rng.normal(0.0, 0.035, size=4)
        dice = rng.random(2)
        coin = float(rng.random())
        random_pick = int(rng.integers(4))

        label = "ABAC"[t // 120]
        sealed = np.array([False, False, True, True])
        allowed = ~sealed | skills.ready()
        explore = bool(coin < 0.22)

        if mode == "yuan":
            f = y.features(x)
            pred = brain.model.predict(f)
        else:
            pred = mlp.predict_batch(x)

        scores = y.utilities(pred, dist, sealed)
        if explore:
            choice = random_pick
        else:
            choice = int(np.argmax(np.where(allowed, scores, -np.inf)))

        ok = True
        if sealed[choice]:
            ok = bool(dice[0] < 0.90)
            skills.log(0, ok)
            if ok:
                ok = bool(dice[1] < 0.90)
                skills.log(1, ok)

        outcome = y.world(label, x, noise)
        base_val = float(outcome[choice])
        net = float(ok * (5.0 + 4.0 * base_val + 3.0 * sealed[choice]) - dist[choice] - 0.65 * sealed[choice])

        nets.append(net)
        phase_nets[t // 120] += net
        if not ok:
            fails += 1
        if explore:
            explores += 1

        if ok:
            mse_all.append((float(pred[choice]) - base_val) ** 2)
            if mode == "yuan":
                brain.observe(x[choice], base_val)
            elif mode == "mlp_online":
                mlp.step_sgd(x[choice : choice + 1], np.array([base_val]), lr=cfg.lr, weight_decay=cfg.weight_decay)

    arr = np.array(nets, dtype=np.float64)
    return {
        "seed": seed,
        "model": mode,
        "net_total": float(arr.sum()),
        "net_p1": float(phase_nets[0]),
        "net_p2": float(phase_nets[1]),
        "net_p3": float(phase_nets[2]),
        "net_p4": float(phase_nets[3]),
        "n12": float(arr[:12].sum()),
        "n24": float(arr[:24].sum()),
        "n48": float(arr[:48].sum()),
        "fails": int(fails),
        "explores": int(explores),
        "mse_obs": float(np.mean(mse_all)) if mse_all else float("nan"),
    }


def bootstrap_paired_ci(diff: np.ndarray, n_boot: int = 20000, seed: int = 900956):
    rng = np.random.default_rng(seed)
    n = len(diff)
    idx = rng.integers(0, n, size=(n_boot, n))
    means = diff[idx].mean(axis=1)
    lo, hi = np.quantile(means, [0.025, 0.975])
    wins = int(np.sum(diff > 0))
    ties = int(np.sum(diff == 0))
    losses = int(np.sum(diff < 0))
    return float(diff.mean()), float(lo), float(hi), wins, ties, losses


def main() -> None:
    t0 = time.time()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    cfg = MLPConfig()

    base_mlp = NumPyMLP(hidden_dim=cfg.hidden_dim, seed=cfg.pretrain_seed)
    base_mlp.pretrain_phase_a(cfg)

    seeds = list(range(83162001, 83162193))
    modes = ["yuan", "mlp_frozen", "mlp_online"]
    rows = []

    with gzip.open(OUT_DIR / "episodes.jsonl.gz", "wt", encoding="utf-8") as gz:
        for s in seeds:
            for m in modes:
                rec = replay_seed(s, m, base_mlp if m.startswith("mlp_") else None, cfg)
                rows.append(rec)
                gz.write(json.dumps(rec, ensure_ascii=False) + "\n")

    csv_path = OUT_DIR / "summary_seeds.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    by_model = {m: {r["seed"]: r for r in rows if r["model"] == m} for m in modes}

    summary = {
        "config": {
            "seeds_count": len(seeds),
            "seed_range": [seeds[0], seeds[-1]],
            "mlp_hidden_dim": cfg.hidden_dim,
            "mlp_lr": cfg.lr,
            "mlp_weight_decay": cfg.weight_decay,
            "mlp_pretrain_steps": cfg.pretrain_steps,
            "mlp_pretrain_batch": cfg.pretrain_batch,
            "mlp_pretrain_seed": cfg.pretrain_seed,
            "elapsed_sec": round(time.time() - t0, 3),
        },
        "model_means": {},
        "paired_comparisons": {},
    }

    for m in modes:
        arr = np.array([by_model[m][s]["net_total"] for s in seeds])
        p_arr = np.array([[by_model[m][s][f"net_p{i}"] for i in range(1, 5)] for s in seeds])
        summary["model_means"][m] = {
            "net_total_mean": float(arr.mean()),
            "net_total_std": float(arr.std(ddof=1)),
            "phase_means": [float(x) for x in p_arr.mean(axis=0)],
            "fails_mean": float(np.mean([by_model[m][s]["fails"] for s in seeds])),
            "mse_obs_mean": float(np.mean([by_model[m][s]["mse_obs"] for s in seeds])),
        }

    for comp_name, a, b in [
        ("yuan_minus_mlp_frozen", "yuan", "mlp_frozen"),
        ("yuan_minus_mlp_online", "yuan", "mlp_online"),
        ("mlp_online_minus_mlp_frozen", "mlp_online", "mlp_frozen"),
    ]:
        diff_total = np.array([by_model[a][s]["net_total"] - by_model[b][s]["net_total"] for s in seeds])
        mean, lo, hi, w, t, l = bootstrap_paired_ci(diff_total)
        phase_ci = {}
        for i in range(1, 5):
            d_p = np.array([by_model[a][s][f"net_p{i}"] - by_model[b][s][f"net_p{i}"] for s in seeds])
            pm, plo, phi, pw, pt, pl_ = bootstrap_paired_ci(d_p, seed=900956 + i)
            phase_ci[f"phase_{i}"] = {"mean": pm, "ci95": [plo, phi], "w_t_l": [pw, pt, pl_]}
        summary["paired_comparisons"][comp_name] = {
            "total_mean": mean,
            "total_ci95": [lo, hi],
            "w_t_l": [w, t, l],
            "phases": phase_ci,
        }

    report_path = OUT_DIR / "report.json"
    report_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

    # SHA256SUMS
    sums = []
    for fn in ["run_compare.py", "summary_seeds.csv", "episodes.jsonl.gz", "report.json"]:
        p = OUT_DIR / fn
        if p.exists():
            h = hashlib.sha256(p.read_bytes()).hexdigest()
            sums.append(f"{h}  {fn}")
    (OUT_DIR / "SHA256SUMS").write_text("\n".join(sums) + "\n", encoding="utf-8")

    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
