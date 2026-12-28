"""Supplementary ABAC comparison: Yuan vs 《重返旧矿》-matched Adam baselines.

Preserves all files in parent directory (/home/ubuntu/yuan-research-notes/
survival-20261221/mlp-baseline-abac/) untouched. Uses the exact same external
encounter stream as 03-crystals/yuan.py (seeds 83162001..83162192, ABAC x 120).

Adam update rule mirrors /var/www/yuan/assets/mine-scene-cfcf2905a6f9b1ea.js:
  - batch: buffer up to 12 successful obs, run 96 Adam steps (lr=0.03), clear buffer
  - now:   sliding window of last 12 successful obs, run 4 Adam steps (lr=0.05) per obs
  - frozen: no online updates
  - beta1=0.9, beta2=0.999, eps=1e-8, weight_decay=0.0, persistent (m, v, age)
  - loss grad factor: err = (pred - y) / len(buf)  [d/dp of 0.5 * mean((pred - y)^2)]
"""
from __future__ import annotations

import csv
import gzip
import hashlib
import json
import math
import sys
import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True

CRYSTAL_DIR = Path("/home/ubuntu/yuan-research-notes/survival-20261221/03-crystals")
PARENT_DIR = Path("/home/ubuntu/yuan-research-notes/survival-20261221/mlp-baseline-abac")
OUT_DIR = PARENT_DIR / "adam-followup"
SURVEY_JS = Path("/var/www/yuan/assets/mine-samples-a675b5d55d3cb033.js")
SCENE_JS = Path("/var/www/yuan/assets/mine-scene-cfcf2905a6f9b1ea.js")

if str(CRYSTAL_DIR) not in sys.path:
    sys.path.insert(0, str(CRYSTAL_DIR))

import yuan as y  # noqa: E402


@dataclass
class H32PretrainConfig:
    hidden_dim: int = 32
    lr: float = 0.03
    weight_decay: float = 1e-4
    pretrain_steps: int = 4000
    pretrain_batch: int = 128
    pretrain_seed: int = 20261224


def pretrain_h32_flat(cfg: H32PretrainConfig) -> np.ndarray:
    """Reproduce parent run_compare.py Phase-A pretrained h=32 weights without touching parent dir."""
    rng = np.random.default_rng(cfg.pretrain_seed)
    scale1 = np.sqrt(2.0 / 2.0)
    scale2 = np.sqrt(1.0 / cfg.hidden_dim)
    W1 = rng.normal(0.0, scale1, size=(2, cfg.hidden_dim))
    b1 = np.zeros(cfg.hidden_dim, dtype=np.float64)
    W2 = rng.normal(0.0, scale2, size=(cfg.hidden_dim, 1))
    b2 = np.zeros(1, dtype=np.float64)

    p_rng = np.random.default_rng(cfg.pretrain_seed)
    for _ in range(cfg.pretrain_steps):
        X = p_rng.uniform(-1.0, 1.0, size=(cfg.pretrain_batch, 2))
        noise = p_rng.normal(0.0, 0.035, size=cfg.pretrain_batch)
        target = np.clip(X[:, 0] * X[:, 1] + noise, -1.0, 1.0).reshape(-1, 1)

        h = np.tanh(X @ W1 + b1)
        pred = h @ W2 + b2
        err = (pred - target) / len(target)

        grad_W2 = h.T @ err + cfg.weight_decay * W2
        grad_b2 = np.sum(err, axis=0)
        dh = err @ W2.T
        dz = dh * (1.0 - h * h)
        grad_W1 = X.T @ dz + cfg.weight_decay * W1
        grad_b1 = np.sum(dz, axis=0)

        W1 -= cfg.lr * grad_W1
        b1 -= cfg.lr * grad_b1
        W2 -= cfg.lr * grad_W2
        b2 -= cfg.lr * grad_b2

    # Pack into mine-scene flat layout: [w_x (h), w_z (h), b1 (h), w2 (h), b2 (1)]
    return np.concatenate([W1[0], W1[1], b1, W2.reshape(-1), b2]).astype(np.float64, copy=True)


def load_survey_weights() -> dict[int, list[np.ndarray]]:
    text = SURVEY_JS.read_text(encoding="utf-8")
    raw = text[text.index("{") : text.rindex("}") + 1]
    data = json.loads(raw)
    out: dict[int, list[np.ndarray]] = {}
    for k, arr in data["weights"].items():
        h = int(k)
        vecs = [np.asarray(v, dtype=np.float64) for v in arr]
        assert all(v.shape == (4 * h + 1,) for v in vecs)
        out[h] = vecs
    return out


class AdamMLP:
    """Exact NumPy mirror of Neural in mine-scene-cfcf2905a6f9b1ea.js."""

    def __init__(self, width: int, init_params: np.ndarray, mode: str):
        assert mode in ("frozen", "batch", "now")
        self.h = int(width)
        self.mode = mode
        self.p = init_params.astype(np.float64, copy=True)
        assert self.p.shape == (4 * self.h + 1,)
        self.m = np.zeros_like(self.p)
        self.v = np.zeros_like(self.p)
        self.age = 0
        self.buf_x = np.empty((12, 2), dtype=np.float64)
        self.buf_y = np.empty(12, dtype=np.float64)
        self.buf_len = 0
        self.grad = np.empty_like(self.p)
        self.updates = 0
        self.adam_steps = 0

        # Create views directly into self.p and self.grad
        h = self.h
        self.wx = self.p[0:h]
        self.wz = self.p[h : 2 * h]
        self.b1 = self.p[2 * h : 3 * h]
        self.w2 = self.p[3 * h : 4 * h]
        self.b2 = self.p[4 * h : 4 * h + 1]

        self.g_wx = self.grad[0:h]
        self.g_wz = self.grad[h : 2 * h]
        self.g_b1 = self.grad[2 * h : 3 * h]
        self.g_w2 = self.grad[3 * h : 4 * h]
        self.g_b2 = self.grad[4 * h : 4 * h + 1]

    def predict_batch(self, X: np.ndarray) -> np.ndarray:
        z = X[:, 0:1] * self.wx + X[:, 1:2] * self.wz + self.b1
        return np.tanh(z) @ self.w2 + self.b2[0]

    def observe(self, xz: np.ndarray, target: float) -> bool:
        if self.mode == "frozen":
            return False

        if self.buf_len < 12:
            self.buf_x[self.buf_len, 0] = xz[0]
            self.buf_x[self.buf_len, 1] = xz[1]
            self.buf_y[self.buf_len] = target
            self.buf_len += 1
        else:
            self.buf_x[:-1] = self.buf_x[1:]
            self.buf_y[:-1] = self.buf_y[1:]
            self.buf_x[11, 0] = xz[0]
            self.buf_x[11, 1] = xz[1]
            self.buf_y[11] = target

        is_batch = self.mode == "batch"
        if is_batch and self.buf_len < 12:
            return False

        n = self.buf_len
        X0 = self.buf_x[:n, 0]
        X1 = self.buf_x[:n, 1]
        X0_col = self.buf_x[:n, 0:1]
        X1_col = self.buf_x[:n, 1:2]
        yb = self.buf_y[:n]
        lr = 0.03 if is_batch else 0.05
        steps = 96 if is_batch else 4
        inv_n = 1.0 / n

        p = self.p
        m = self.m
        v = self.v
        wx, wz, b1, w2, b2 = self.wx, self.wz, self.b1, self.w2, self.b2
        g_wx, g_wz, g_b1, g_w2, g_b2 = self.g_wx, self.g_wz, self.g_b1, self.g_w2, self.g_b2
        grad = self.grad

        for _ in range(steps):
            u = np.tanh(X0_col * wx + X1_col * wz + b1)  # (n, h)
            pred = u @ w2 + b2[0]  # (n,)
            err = (pred - yb) * inv_n  # (n,)

            # Backprop matching mine-scene scalar loop
            g_w2[:] = err @ u
            g_b2[0] = err.sum()
            dv = err[:, None] * w2 * (1.0 - u * u)  # (n, h)
            g_wx[:] = X0 @ dv
            g_wz[:] = X1 @ dv
            g_b1[:] = dv.sum(axis=0)

            self.age += 1
            a = 1.0 - 0.9 ** self.age
            b = 1.0 - 0.999 ** self.age
            m *= 0.9
            m += 0.1 * grad
            v *= 0.999
            v += 0.001 * (grad * grad)
            p -= lr * (m / a) / (np.sqrt(v / b) + 1e-8)

        self.updates += 1
        self.adam_steps += steps
        if is_batch:
            self.buf_len = 0
        return True


def verify_scalar_mirror(init_p: np.ndarray, width: int) -> dict[str, float]:
    """Verify AdamMLP matches the line-by-line scalar JS Neural implementation."""
    def scalar_step(state, x, z, target):
        mode = state["mode"]
        if mode == "frozen":
            return
        buf = state["buf"]
        buf.append((float(x), float(z), float(target)))
        if len(buf) > 12:
            buf.pop(0)
        is_batch = mode == "batch"
        if is_batch and len(buf) < 12:
            return
        h = state["h"]
        p = state["p"]
        m = state["m"]
        v = state["v"]
        lr = 0.03 if is_batch else 0.05
        steps = 96 if is_batch else 4
        for _ in range(steps):
            grad = [0.0] * len(p)
            for bx, bz, by in buf:
                a = p[4 * h]
                hs = []
                for i in range(h):
                    r = math.tanh(p[i] * bx + p[i + h] * bz + p[i + 2 * h])
                    a += p[3 * h + i] * r
                    hs.append(r)
                err = (a - by) / len(buf)
                for i in range(h):
                    u = hs[i]
                    vv = err * p[3 * h + i] * (1.0 - u * u)
                    grad[i] += vv * bx
                    grad[i + h] += vv * bz
                    grad[i + 2 * h] += vv
                    grad[i + 3 * h] += err * u
                grad[4 * h] += err
            state["age"] += 1
            ca = 1.0 - 0.9 ** state["age"]
            cb = 1.0 - 0.999 ** state["age"]
            for i in range(len(p)):
                m[i] = 0.9 * m[i] + 0.1 * grad[i]
                v[i] = 0.999 * v[i] + 0.001 * grad[i] * grad[i]
                p[i] -= lr * (m[i] / ca) / (math.sqrt(v[i] / cb) + 1e-8)
        if is_batch:
            state["buf"] = []

    rng = np.random.default_rng(777)
    diffs = {}
    for mode in ("batch", "now"):
        vec = AdamMLP(width, init_p, mode)
        sc = {
            "mode": mode,
            "h": width,
            "p": init_p.tolist(),
            "m": [0.0] * len(init_p),
            "v": [0.0] * len(init_p),
            "age": 0,
            "buf": [],
        }
        for _ in range(50):
            pt = rng.uniform(-1.0, 1.0, size=2)
            tgt = float(np.clip(-pt[0] * pt[1] + rng.normal(0.0, 0.035), -1.0, 1.0))
            vec.observe(pt, tgt)
            scalar_step(sc, pt[0], pt[1], tgt)
        max_diff = float(np.max(np.abs(vec.p - np.array(sc["p"]))))
        assert max_diff < 1e-12, f"Mismatch in {mode}: {max_diff}"
        diffs[mode] = max_diff
    return diffs


def replay_seed(seed: int, spec: dict, init_idx: int | None, init_p: np.ndarray | None) -> dict:
    rng = np.random.default_rng(seed)
    skills = y.Skills()
    mode_name = spec["name"]
    is_yuan = spec["kind"] == "yuan"
    brain = y.Learner() if is_yuan else None
    model = AdamMLP(spec["width"], init_p, spec["update_mode"]) if not is_yuan else None

    nets = np.empty(y.STEPS, dtype=np.float64)
    phase_nets = [0.0, 0.0, 0.0, 0.0]
    half_nets = [0.0] * 8
    mse_all: list[float] = []
    phase_mses: list[list[float]] = [[], [], [], []]
    fails = 0
    explores = 0
    updates = 0
    adam_steps = 0
    yuan_ops = {"keep": 0, "refit": 0, "grow": 0, "prune": 0, "recall": 0, "saved": 0}
    sealed = np.array([False, False, True, True])

    for t in range(y.STEPS):
        x = rng.uniform(-1.0, 1.0, size=(4, 2))
        dist = rng.uniform(0.2, 1.4, size=4)
        noise = rng.normal(0.0, 0.035, size=4)
        dice = rng.random(2)
        coin = float(rng.random())
        random_pick = int(rng.integers(4))

        p_idx = t // 120
        label = "ABAC"[p_idx]
        allowed = ~sealed | skills.ready()
        explore = bool(coin < 0.22)

        if is_yuan:
            pred = brain.model.predict(y.features(x))
        else:
            pred = model.predict_batch(x)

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

        nets[t] = net
        phase_nets[p_idx] += net
        half_nets[t // 60] += net
        if not ok:
            fails += 1
        if explore:
            explores += 1

        if ok:
            sq = (float(pred[choice]) - base_val) ** 2
            mse_all.append(sq)
            phase_mses[p_idx].append(sq)
            if is_yuan:
                ev = brain.observe(x[choice], base_val)
                if ev is not None:
                    updates += 1
                    yuan_ops[ev["event"]] += 1
                    if ev["saved"] is not None:
                        yuan_ops["saved"] += 1
            else:
                if model.observe(x[choice], base_val):
                    updates += 1

    if not is_yuan:
        adam_steps = model.adam_steps

    return {
        "seed": seed,
        "model": mode_name,
        "width": 0 if is_yuan else spec["width"],
        "params": -1 if is_yuan else 4 * spec["width"] + 1,
        "init_idx": -1 if init_idx is None else init_idx,
        "net_total": float(nets.sum()),
        "net_p1": float(phase_nets[0]),
        "net_p2": float(phase_nets[1]),
        "net_p3": float(phase_nets[2]),
        "net_p4": float(phase_nets[3]),
        "net_p2_first60": float(half_nets[2]),
        "net_p2_last60": float(half_nets[3]),
        "net_p3_first60": float(half_nets[4]),
        "net_p3_last60": float(half_nets[5]),
        "net_p4_first60": float(half_nets[6]),
        "net_p4_last60": float(half_nets[7]),
        "fails": int(fails),
        "explores": int(explores),
        "updates": int(updates),
        "adam_steps": int(adam_steps),
        "mse_obs": float(np.mean(mse_all)),
        "mse_p1": float(np.mean(phase_mses[0])),
        "mse_p2": float(np.mean(phase_mses[1])),
        "mse_p3": float(np.mean(phase_mses[2])),
        "mse_p4": float(np.mean(phase_mses[3])),
        "yuan_grow": yuan_ops["grow"] if is_yuan else 0,
        "yuan_prune": yuan_ops["prune"] if is_yuan else 0,
        "yuan_recall": yuan_ops["recall"] if is_yuan else 0,
        "yuan_saved": yuan_ops["saved"] if is_yuan else 0,
    }


def bootstrap_paired_ci(diff: np.ndarray, n_boot: int = 20000, seed: int = 900956) -> dict:
    rng = np.random.default_rng(seed)
    n = len(diff)
    idx = rng.integers(0, n, size=(n_boot, n))
    means = diff[idx].mean(axis=1)
    lo, hi = np.quantile(means, [0.025, 0.975])
    return {
        "mean": float(diff.mean()),
        "ci95": [float(lo), float(hi)],
        "w_t_l": [int(np.sum(diff > 0)), int(np.sum(diff == 0)), int(np.sum(diff < 0))],
    }


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_parent_csv() -> dict[str, dict[int, dict]]:
    out: dict[str, dict[int, dict]] = {}
    with open(PARENT_DIR / "summary_seeds.csv", "r", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            m = r["model"]
            s = int(r["seed"])
            out.setdefault(m, {})[s] = {
                "net_total": float(r["net_total"]),
                "net_p1": float(r["net_p1"]),
                "net_p2": float(r["net_p2"]),
                "net_p3": float(r["net_p3"]),
                "net_p4": float(r["net_p4"]),
                "fails": int(r["fails"]),
                "explores": int(r["explores"]),
                "mse_obs": float(r["mse_obs"]),
            }
    return out


def main() -> None:
    t0 = time.time()
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    survey_weights = load_survey_weights()
    h32_cfg = H32PretrainConfig()
    h32_init = pretrain_h32_flat(h32_cfg)

    # Sanity check parent h=32 weights match parent mlp_frozen on first seed & MSE on A
    mirror_diffs = verify_scalar_mirror(survey_weights[7][0], 7)

    # Verify h=32, h=7, h=3 pretrain MSE on independent synthetic Phase-A data
    val_rng = np.random.default_rng(123456)
    Xv = val_rng.uniform(-1.0, 1.0, size=(10000, 2))
    ya = Xv[:, 0] * Xv[:, 1]
    pretrain_mse_a = {
        "h32_seed20261224": [float(np.mean((AdamMLP(32, h32_init, "frozen").predict_batch(Xv) - ya) ** 2))],
        "h7_survey": [float(np.mean((AdamMLP(7, w, "frozen").predict_batch(Xv) - ya) ** 2)) for w in survey_weights[7]],
        "h3_survey": [float(np.mean((AdamMLP(3, w, "frozen").predict_batch(Xv) - ya) ** 2)) for w in survey_weights[3]],
    }

    specs = [
        {"name": "yuan", "kind": "yuan"},
        {"name": "adam_batch_h7", "kind": "mlp", "width": 7, "update_mode": "batch", "weights_src": "survey"},
        {"name": "adam_now_h7", "kind": "mlp", "width": 7, "update_mode": "now", "weights_src": "survey"},
        {"name": "frozen_h7", "kind": "mlp", "width": 7, "update_mode": "frozen", "weights_src": "survey"},
        {"name": "adam_batch_h3", "kind": "mlp", "width": 3, "update_mode": "batch", "weights_src": "survey"},
        {"name": "adam_now_h3", "kind": "mlp", "width": 3, "update_mode": "now", "weights_src": "survey"},
        {"name": "frozen_h3", "kind": "mlp", "width": 3, "update_mode": "frozen", "weights_src": "survey"},
        {"name": "adam_batch_h32", "kind": "mlp", "width": 32, "update_mode": "batch", "weights_src": "h32"},
        {"name": "adam_now_h32", "kind": "mlp", "width": 32, "update_mode": "now", "weights_src": "h32"},
    ]

    seeds = list(range(83162001, 83162193))
    rows: list[dict] = []
    timings: dict[str, float] = {}

    for spec in specs:
        mt0 = time.time()
        for s in seeds:
            if spec["kind"] == "yuan":
                init_idx, init_p = None, None
            elif spec["weights_src"] == "survey":
                init_idx = (s - seeds[0]) % 8
                init_p = survey_weights[spec["width"]][init_idx]
            else:
                init_idx = 0
                init_p = h32_init
            rows.append(replay_seed(s, spec, init_idx, init_p))
        timings[spec["name"]] = round(time.time() - mt0, 3)

    # Cross-check yuan against parent summary_seeds.csv
    parent = load_parent_csv()
    by_model: dict[str, dict[int, dict]] = {}
    for r in rows:
        by_model.setdefault(r["model"], {})[r["seed"]] = r

    yuan_max_diff = max(abs(by_model["yuan"][s]["net_total"] - parent["yuan"][s]["net_total"]) for s in seeds)
    assert yuan_max_diff < 1e-12, f"yuan mismatch vs parent: {yuan_max_diff}"
    yuan_fails_eq = all(by_model["yuan"][s]["fails"] == parent["yuan"][s]["fails"] for s in seeds)
    assert yuan_fails_eq, "yuan fails mismatch vs parent"

    # Also verify h32_init reproduces parent mlp_frozen identically
    h32_frozen_check = replay_seed(seeds[0], {"name": "tmp_f32", "kind": "mlp", "width": 32, "update_mode": "frozen"}, 0, h32_init)
    h32_frozen_seed0_diff = abs(h32_frozen_check["net_total"] - parent["mlp_frozen"][seeds[0]]["net_total"])
    assert h32_frozen_seed0_diff < 1e-11, f"h32_init mismatch vs parent mlp_frozen: {h32_frozen_seed0_diff}"

    # Inject read-only parent baselines for unified summary table & paired comparisons
    for p_name, alias in [("mlp_frozen", "parent_sgd_frozen_h32"), ("mlp_online", "parent_sgd_online_h32")]:
        by_model[alias] = parent[p_name]

    # Save CSV and JSONL.GZ (only newly computed 9 modes)
    csv_path = OUT_DIR / "summary_seeds.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    with gzip.open(OUT_DIR / "episodes.jsonl.gz", "wt", encoding="utf-8") as gz:
        for r in rows:
            gz.write(json.dumps(r, ensure_ascii=False) + "\n")

    all_model_names = [s["name"] for s in specs]
    model_means: dict[str, dict] = {}
    for m in all_model_names + ["parent_sgd_frozen_h32", "parent_sgd_online_h32"]:
        is_new = m in all_model_names
        arr = np.array([by_model[m][s]["net_total"] for s in seeds])
        p_arr = np.array([[by_model[m][s][f"net_p{i}"] for i in range(1, 5)] for s in seeds])
        entry = {
            "source": "new" if is_new else "parent_summary_seeds.csv",
            "net_total_mean": float(arr.mean()),
            "net_total_std": float(arr.std(ddof=1)),
            "phase_means": [float(x) for x in p_arr.mean(axis=0)],
            "fails_mean": float(np.mean([by_model[m][s]["fails"] for s in seeds])),
            "mse_obs_mean": float(np.mean([by_model[m][s]["mse_obs"] for s in seeds])),
        }
        if is_new:
            entry["half_means"] = {
                k: float(np.mean([by_model[m][s][k] for s in seeds]))
                for k in ["net_p2_first60", "net_p2_last60", "net_p3_first60", "net_p3_last60", "net_p4_first60", "net_p4_last60"]
            }
            entry["phase_mse_means"] = [float(np.mean([by_model[m][s][f"mse_p{i}"] for s in seeds])) for i in range(1, 5)]
            entry["updates_mean"] = float(np.mean([by_model[m][s]["updates"] for s in seeds]))
            entry["adam_steps_mean"] = float(np.mean([by_model[m][s]["adam_steps"] for s in seeds]))
            entry["wall_sec"] = timings[m]
            if m == "yuan":
                entry["yuan_ops_mean"] = {
                    k: float(np.mean([by_model[m][s][f"yuan_{k}"] for s in seeds]))
                    for k in ("grow", "prune", "recall", "saved")
                }
        model_means[m] = entry

    # Paired comparisons (bootstrap 20000, seed 900956 matching parent)
    comp_specs = [
        ("yuan_minus_adam_batch_h7", "yuan", "adam_batch_h7"),
        ("yuan_minus_adam_now_h7", "yuan", "adam_now_h7"),
        ("yuan_minus_frozen_h7", "yuan", "frozen_h7"),
        ("yuan_minus_adam_batch_h3", "yuan", "adam_batch_h3"),
        ("yuan_minus_adam_now_h3", "yuan", "adam_now_h3"),
        ("yuan_minus_frozen_h3", "yuan", "frozen_h3"),
        ("yuan_minus_adam_batch_h32", "yuan", "adam_batch_h32"),
        ("yuan_minus_adam_now_h32", "yuan", "adam_now_h32"),
        ("adam_batch_h7_minus_frozen_h7", "adam_batch_h7", "frozen_h7"),
        ("adam_now_h7_minus_adam_batch_h7", "adam_now_h7", "adam_batch_h7"),
        ("adam_batch_h32_minus_parent_sgd_online_h32", "adam_batch_h32", "parent_sgd_online_h32"),
        ("adam_now_h32_minus_parent_sgd_online_h32", "adam_now_h32", "parent_sgd_online_h32"),
    ]
    paired: dict[str, dict] = {}
    for cname, a, b in comp_specs:
        d_tot = np.array([by_model[a][s]["net_total"] - by_model[b][s]["net_total"] for s in seeds])
        res = {"total": bootstrap_paired_ci(d_tot), "phases": {}}
        for i in range(1, 5):
            dp = np.array([by_model[a][s][f"net_p{i}"] - by_model[b][s][f"net_p{i}"] for s in seeds])
            res["phases"][f"phase_{i}"] = bootstrap_paired_ci(dp, seed=900956 + i)
        if a in all_model_names and b in all_model_names:
            res["halves"] = {}
            for j, hk in enumerate(["net_p2_first60", "net_p2_last60", "net_p3_first60", "net_p3_last60", "net_p4_first60", "net_p4_last60"]):
                dh = np.array([by_model[a][s][hk] - by_model[b][s][hk] for s in seeds])
                res["halves"][hk] = bootstrap_paired_ci(dh, seed=900960 + j)
        paired[cname] = res

    # Sensitivity check: h=3 excluding outlier survey.weights["3"][4] (MSE_A=0.03072)
    keep_seeds = [s for s in seeds if (s - seeds[0]) % 8 != 4]
    h3_sens = {}
    for m in ("yuan", "adam_batch_h3", "adam_now_h3", "frozen_h3"):
        h3_sens[f"{m}_mean_excl_idx4"] = float(np.mean([by_model[m][s]["net_total"] for s in keep_seeds]))
    for m in ("adam_batch_h3", "adam_now_h3", "frozen_h3"):
        diff = np.array([by_model["yuan"][s]["net_total"] - by_model[m][s]["net_total"] for s in keep_seeds])
        h3_sens[f"yuan_minus_{m}_excl_idx4"] = bootstrap_paired_ci(diff, seed=901000)

    # Breakdown of h=3 index 4 vs others
    idx4_seeds = [s for s in seeds if (s - seeds[0]) % 8 == 4]
    h3_sens["n_kept"] = len(keep_seeds)
    h3_sens["n_idx4"] = len(idx4_seeds)
    h3_sens["frozen_h3_idx4_mean"] = float(np.mean([by_model["frozen_h3"][s]["net_total"] for s in idx4_seeds]))
    h3_sens["adam_batch_h3_idx4_mean"] = float(np.mean([by_model["adam_batch_h3"][s]["net_total"] for s in idx4_seeds]))
    h3_sens["adam_now_h3_idx4_mean"] = float(np.mean([by_model["adam_now_h3"][s]["net_total"] for s in idx4_seeds]))

    report = {
        "config": {
            "seeds_count": len(seeds),
            "seed_range": [seeds[0], seeds[-1]],
            "phases": "ABAC (4 x 120 = 480 steps; A=x*z, B=0.80*tanh(3x), C=-x*z)",
            "adam_batch": {"cadence": 12, "buffer": "clear_after_update", "steps": 96, "lr": 0.03, "beta1": 0.9, "beta2": 0.999, "eps": 1e-8, "weight_decay": 0.0},
            "adam_now": {"cadence": 1, "buffer": "sliding_12", "steps": 4, "lr": 0.05, "beta1": 0.9, "beta2": 0.999, "eps": 1e-8, "weight_decay": 0.0},
            "weight_assignment": "survey.weights[width][(seed - 83162001) % 8] for h=3,7; h32 uses pretrain_seed=20261224",
            "bootstrap": {"n_boot": 20000, "seed": 900956},
            "elapsed_sec": round(time.time() - t0, 3),
        },
        "verification": {
            "scalar_mirror_max_abs_diff_h7": mirror_diffs,
            "yuan_vs_parent_max_abs_diff": float(yuan_max_diff),
            "yuan_fails_exact_match": bool(yuan_fails_eq),
            "h32_frozen_seed0_diff_vs_parent": float(h32_frozen_seed0_diff),
            "input_sha256": {
                "yuan.py": sha256_file(CRYSTAL_DIR / "yuan.py"),
                "mine-samples": sha256_file(SURVEY_JS),
                "mine-scene": sha256_file(SCENE_JS),
                "parent_summary_seeds.csv": sha256_file(PARENT_DIR / "summary_seeds.csv"),
            },
            "pretrain_mse_phase_a_10k": pretrain_mse_a,
        },
        "model_means": model_means,
        "paired_comparisons": paired,
        "h3_excl_idx4_sensitivity": h3_sens,
    }

    report_path = OUT_DIR / "report.json"
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    # Write concise RESULTS.md directly from computed report
    def fmt(x: float, n: int = 2) -> str:
        return f"{x:.{n}f}"

    lines = [
        "# ABAC 192 种子补充实验：阿原 vs 《重返旧矿》同款 Adam 基线",
        "",
        f"- 种子范围：`83162001–83162192`（192 个独立环境，外部遭遇流与 `03-crystals/yuan.py` 完全一致）",
        "- 阶段：`A → B → A → C`（每段 120 步共 480 步；`A: x*z`、`B: 0.80 tanh(3x)`、`C: -x*z`）",
        "- 原目录 `/home/ubuntu/yuan-research-notes/survival-20261221/mlp-baseline-abac/` 文件未修改。",
        "- 优化器完全对齐 `/var/www/yuan/assets/mine-scene-cfcf2905a6f9b1ea.js` 中 `Neural` 实现（`beta1=0.9, beta2=0.999, eps=1e-8, wd=0.0`，持续维护 `m/v/age`）：",
        "  - `adam_batch`：每 12 份成功样本跑 96 步 Adam（`lr=0.03`），更新后清空缓冲（与阿原同频）",
        "  - `adam_now`：每 1 份成功样本在最近 12 份滑窗上跑 4 步 Adam（`lr=0.05`）",
        "  - `frozen`：不更新",
        "- 初始权重：`h=7`（29 参数）与 `h=3`（13 参数）直接复用 `mine-samples-a675b5d55d3cb033.js` 的 8 组预训练权重（`(seed - 83162001) % 8` 均匀循环）；`h=32`（129 参数）复现原实验 `pretrain_seed=20261224` 甲矿预训练权重。",
        "",
        "## 一致性校验",
        "",
        f"- 向量化 `AdamMLP` 与 `mine-scene` 标量循环镜像最大误差（50 次随机观测，`h=7`）：`batch={mirror_diffs['batch']:.2e}`, `now={mirror_diffs['now']:.2e}`",
        f"- `yuan` 全程净能与原 `summary_seeds.csv` 最大差值：`{yuan_max_diff:.2e}`（`fails` 全 192 局一致：`{yuan_fails_eq}`）",
        f"- `h=32` 复现预训练权重首局冻结净能与原实验差值：`{h32_frozen_seed0_diff:.2e}`",
        f"- 总耗时：`{report['config']['elapsed_sec']}s`",
        "",
        "## 总体结果（192 局均值）",
        "",
        "| 模型 | 来源 | 全程净能 (± std) | P1 (A) | P2 (B) | P3 (A) | P4 (C) | 失败 | 观测 MSE | 耗时 (s) |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    order = [
        ("yuan", "阿原 (`yuan`)"),
        ("adam_batch_h7", "`adam_batch_h7` (29p)"),
        ("adam_now_h7", "`adam_now_h7` (29p)"),
        ("frozen_h7", "`frozen_h7` (29p)"),
        ("adam_batch_h3", "`adam_batch_h3` (13p)"),
        ("adam_now_h3", "`adam_now_h3` (13p)"),
        ("frozen_h3", "`frozen_h3` (13p)"),
        ("adam_batch_h32", "`adam_batch_h32` (129p)"),
        ("adam_now_h32", "`adam_now_h32` (129p)"),
        ("parent_sgd_online_h32", "原 `mlp_online` SGD (129p)"),
        ("parent_sgd_frozen_h32", "原 `mlp_frozen` (129p)"),
    ]
    for key, label in order:
        d = model_means[key]
        src = "本次" if d["source"] == "new" else "原表"
        wsec = fmt(d["wall_sec"], 2) if "wall_sec" in d else "—"
        pm = d["phase_means"]
        lines.append(
            f"| {label} | {src} | {fmt(d['net_total_mean'])} ± {fmt(d['net_total_std'])} | "
            f"{fmt(pm[0])} | {fmt(pm[1])} | {fmt(pm[2])} | {fmt(pm[3])} | {fmt(d['fails_mean'])} | {fmt(d['mse_obs_mean'], 4)} | {wsec} |"
        )

    lines += [
        "",
        "## 配对差值（Bootstrap 20000，95% CI，胜/平/负）",
        "",
        "| 对比 | 全程差值 | 95% CI | 胜/平/负 | P1 (A) | P2 (B) | P3 (A) | P4 (C) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for cname, _, _ in comp_specs:
        c = paired[cname]
        t = c["total"]
        p = c["phases"]
        lines.append(
            f"| `{cname}` | {t['mean']:+.2f} | [{t['ci95'][0]:+.2f}, {t['ci95'][1]:+.2f}] | "
            f"{t['w_t_l'][0]}/{t['w_t_l'][1]}/{t['w_t_l'][2]} | "
            f"{p['phase_1']['mean']:+.2f} | {p['phase_2']['mean']:+.2f} | {p['phase_3']['mean']:+.2f} | {p['phase_4']['mean']:+.2f} |"
        )

    lines += [
        "",
        "## 半段拆解（P2/P3/P4 前 60 步 vs 后 60 步净能均值）",
        "",
        "| 模型 | P2 前60 | P2 后60 | P3 前60 | P3 后60 | P4 前60 | P4 后60 |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for m in all_model_names:
        hm = model_means[m]["half_means"]
        lines.append(
            f"| `{m}` | {fmt(hm['net_p2_first60'])} | {fmt(hm['net_p2_last60'])} | "
            f"{fmt(hm['net_p3_first60'])} | {fmt(hm['net_p3_last60'])} | "
            f"{fmt(hm['net_p4_first60'])} | {fmt(hm['net_p4_last60'])} |"
        )

    lines += [
        "",
        "## 阶段观测 MSE（仅成功观测）",
        "",
        "| 模型 | P1 (A) | P2 (B) | P3 (A) | P4 (C) |",
        "|---|---:|---:|---:|---:|",
    ]
    for m in all_model_names:
        pm = model_means[m]["phase_mse_means"]
        lines.append(f"| `{m}` | {fmt(pm[0], 4)} | {fmt(pm[1], 4)} | {fmt(pm[2], 4)} | {fmt(pm[3], 4)} |")

    lines += [
        "",
        "## `h=3` 离群初始化敏感性（排除 `init_idx=4`，其甲矿 MSE=0.03072）",
        "",
        f"- 排除 `init_idx=4` 后剩余 `{h3_sens['n_kept']}` 局（`init_idx=4` 共 `{h3_sens['n_idx4']}` 局）",
        f"- `init_idx=4` 均值：`frozen_h3={h3_sens['frozen_h3_idx4_mean']:.2f}`, `adam_batch_h3={h3_sens['adam_batch_h3_idx4_mean']:.2f}`, `adam_now_h3={h3_sens['adam_now_h3_idx4_mean']:.2f}`",
        f"- 排除后 `yuan - adam_batch_h3`：`{h3_sens['yuan_minus_adam_batch_h3_excl_idx4']['mean']:+.2f}` (CI `{h3_sens['yuan_minus_adam_batch_h3_excl_idx4']['ci95'][0]:+.2f}` ~ `{h3_sens['yuan_minus_adam_batch_h3_excl_idx4']['ci95'][1]:+.2f}`)",
        f"- 排除后 `yuan - adam_now_h3`：`{h3_sens['yuan_minus_adam_now_h3_excl_idx4']['mean']:+.2f}` (CI `{h3_sens['yuan_minus_adam_now_h3_excl_idx4']['ci95'][0]:+.2f}` ~ `{h3_sens['yuan_minus_adam_now_h3_excl_idx4']['ci95'][1]:+.2f}`)",
        "",
        "## 注意边界",
        "",
        "- 阿原（`yuan`）与 Adam 基线在图结构先验（11 项预置基函数 vs 通用 tanh MLP）、样本留存（36 样本滑窗 + 4 槽旧模型库 vs 单批 12 样本或 12 样本滑窗）、参数量和计算时间上未配平。",
        "- `h=3/7` 复用游戏静态预训练权重；`h=32` 复用原实验甲矿预训练种子 `20261224`。两者均独立于评估遭遇流 `83162001–83162192`。",
    ]

    md_path = OUT_DIR / "RESULTS.md"
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    # SHA256SUMS
    sums = []
    for fn in ["run_adam_compare.py", "summary_seeds.csv", "episodes.jsonl.gz", "report.json", "RESULTS.md"]:
        p = OUT_DIR / fn
        sums.append(f"{sha256_file(p)}  {fn}")
    (OUT_DIR / "SHA256SUMS").write_text("\n".join(sums) + "\n", encoding="utf-8")

    print("\n".join(lines))


if __name__ == "__main__":
    main()
