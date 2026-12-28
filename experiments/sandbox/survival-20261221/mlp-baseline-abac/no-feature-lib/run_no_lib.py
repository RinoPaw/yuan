"""Ablation on ABAC 192 seeds: removing Yuan's hardcoded 11-item feature library.

Preserves all files in parent (/home/ubuntu/yuan-research-notes/survival-20261221/
mlp-baseline-abac/) and adam-followup/ untouched. Uses the exact same external
encounter stream as 03-crystals/yuan.py (seeds 83162001..83162192, ABAC x 120).

All library-free variants keep Yuan's core learning loop unchanged:
  - B=12 update cadence, W=36 sliding past window, SLOTS=4 memory bank
  - Closed-form ridge regression (lam=0.04)
  - Validation cost = MSE(self.new) + PEN * n_extra_nodes (PEN=0.006, MARGIN=0.002)
  - Memory save rule: cur_loss < 0.045 and all(recall_loss > 1.25 * cur_loss + MARGIN)
  - Same Skills gating, utility formula, and 22% exogenous exploration

Variants tested:
  1. yuan_orig            : Original 03-crystals Yuan (11-item hardcoded library)
  2. yuan_linear          : Bare linear [1, x, z] only (library stripped, nothing added)
  3. yuan_open_sym        : Generic primitives {mul, tanh(u)} (slope 1, NO hardcoded 3*
                            and NO pre-written 11-node graph), dynamic AST growth (cap=3)
  4. yuan_grow_rand_tanh  : Zero symbolic prior; grows generic random tanh(ax+bz+c)
                            nodes (12 proposals/update, cap=7)
  5. yuan_grow_resid_tanh : Zero symbolic prior; Cascade-Correlation style — fits new
                            generic tanh(ax+bz+c) units to residual on self.past
                            (8 restarts x 40 vectorized Adam steps, cap=7)
  6. yuan_grow_rbf        : Zero symbolic prior, gradient-free; grows data-driven
                            Gaussian RBF nodes centered on self.past points (cap=7)
"""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import json
import sys
import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True

CRYSTAL_DIR = Path("/home/ubuntu/yuan-research-notes/survival-20261221/03-crystals")
PARENT_DIR = Path("/home/ubuntu/yuan-research-notes/survival-20261221/mlp-baseline-abac")
ADAM_DIR = PARENT_DIR / "adam-followup"
OUT_DIR = PARENT_DIR / "no-feature-lib"

if str(CRYSTAL_DIR) not in sys.path:
    sys.path.insert(0, str(CRYSTAL_DIR))

import yuan as y  # noqa: E402

B = y.B            # 12
W = y.W            # 36
SLOTS = y.SLOTS    # 4
PEN = y.PEN        # 0.006
MARGIN = y.MARGIN  # 0.002
RIDGE = 0.04


def solve_ridge(F: np.ndarray, t: np.ndarray) -> np.ndarray:
    p = F.shape[1]
    return np.linalg.solve(F.T @ F + RIDGE * np.eye(p), F.T @ t)


# ---------------------------------------------------------------------------
# Generic basis-list learner (shared engine for linear / rand_tanh / resid_tanh / rbf)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class BasisModel:
    nodes: tuple  # tuple of immutable node specs; base [1, x, z] always implicit
    weights: np.ndarray  # shape (3 + len(nodes),)

    def eval_design(self, X: np.ndarray) -> np.ndarray:
        n = X.shape[0]
        cols = [np.ones(n, dtype=np.float64), X[:, 0], X[:, 1]]
        for node in self.nodes:
            kind = node[0]
            if kind == "tanh":
                _, a, b, c = node
                cols.append(np.tanh(a * X[:, 0] + b * X[:, 1] + c))
            elif kind == "rbf":
                _, cx, cz, inv2s2 = node
                dx = X[:, 0] - cx
                dz = X[:, 1] - cz
                cols.append(np.exp(-(dx * dx + dz * dz) * inv2s2))
            else:
                raise ValueError(f"Unknown node kind: {kind}")
        return np.column_stack(cols)

    def predict(self, X: np.ndarray) -> np.ndarray:
        return self.eval_design(X) @ self.weights


def fit_basis(nodes: tuple, X: np.ndarray, t: np.ndarray) -> BasisModel:
    dummy = BasisModel(nodes, np.zeros(3 + len(nodes), dtype=np.float64))
    F = dummy.eval_design(X)
    w = solve_ridge(F, t)
    return BasisModel(nodes, w)


class GenericGrowLearner:
    """Yuan's exact update/memory engine with pluggable library-free node proposals."""

    def __init__(self, mode: str, seed: int, cap: int = 7):
        self.mode = mode  # linear | rand_tanh | resid_tanh | rbf
        self.cap = cap if mode != "linear" else 0
        self.rng = np.random.default_rng(seed + 10_000_000)
        self.model = BasisModel((), np.zeros(3, dtype=np.float64))
        self.past: list[tuple[float, float, float]] = []
        self.new: list[tuple[float, float, float]] = []
        self.bank: list[tuple[int, BasisModel]] = []
        self.serial = 0

    def predict(self, X: np.ndarray) -> np.ndarray:
        return self.model.predict(X)

    def n_extra(self) -> int:
        return len(self.model.nodes)

    def _propose_nodes(self, Xp: np.ndarray, tp: np.ndarray, cur_refit: BasisModel) -> list[tuple]:
        if self.cap <= 0 or len(self.model.nodes) >= self.cap:
            return []

        if self.mode == "rand_tanh":
            # 12 generic random tanh(a*x + b*z + c) neurons
            a = self.rng.normal(0.0, 1.5, size=12)
            b = self.rng.normal(0.0, 1.5, size=12)
            c = self.rng.uniform(-1.0, 1.0, size=12)
            return [("tanh", float(a[i]), float(b[i]), float(c[i])) for i in range(12)]

        if self.mode == "rbf":
            # Propose local Gaussian RBF centers directly from self.past points
            # Pick top-4 highest-residual points + 4 random points, each with 2 generic widths
            resid = np.abs(tp - cur_refit.predict(Xp))
            n = len(Xp)
            top_k = np.argsort(resid)[-min(4, n):]
            rand_k = self.rng.choice(n, size=min(4, n), replace=False)
            idxs = list(dict.fromkeys(list(top_k) + list(rand_k)))
            existing = set(self.model.nodes)
            props = []
            for idx in idxs:
                cx, cz = float(Xp[idx, 0]), float(Xp[idx, 1])
                for sigma in (0.45, 0.90):
                    node = ("rbf", cx, cz, 0.5 / (sigma * sigma))
                    if node not in existing:
                        props.append(node)
            return props

        if self.mode == "resid_tanh":
            # Cascade-Correlation style: fit generic tanh(a*x + b*z + c) to residual on self.past
            # Vectorized over K=8 independent restarts simultaneously for speed
            r = tp - cur_refit.predict(Xp)  # (n,)
            r_centered = r - r.mean()
            n = len(Xp)
            K = 8
            # P shape (K, 4): [a, b, c, alpha] minimizing 0.5 * mean((alpha * tanh(ax+bz+c) - r_c)^2)
            P = np.empty((K, 4), dtype=np.float64)
            P[:, 0] = self.rng.normal(0.0, 1.5, size=K)
            P[:, 1] = self.rng.normal(0.0, 1.5, size=K)
            P[:, 2] = self.rng.uniform(-0.8, 0.8, size=K)
            P[:, 3] = self.rng.normal(0.0, 0.5, size=K)

            m = np.zeros_like(P)
            v = np.zeros_like(P)
            x0 = Xp[:, 0]  # (n,)
            x1 = Xp[:, 1]  # (n,)
            inv_n = 1.0 / n
            lr = 0.08
            for step in range(1, 41):
                z = P[:, 0:1] * x0[None, :] + P[:, 1:2] * x1[None, :] + P[:, 2:3]  # (K, n)
                h = np.tanh(z)  # (K, n)
                pred = P[:, 3:4] * h  # (K, n)
                err = (pred - r_centered[None, :]) * inv_n  # (K, n)

                g_alpha = np.sum(err * h, axis=1)
                dz = err * P[:, 3:4] * (1.0 - h * h)
                g_a = dz @ x0
                g_b = dz @ x1
                g_c = np.sum(dz, axis=1)
                grad = np.column_stack([g_a, g_b, g_c, g_alpha])

                m = 0.9 * m + 0.1 * grad
                v = 0.999 * v + 0.001 * (grad * grad)
                mh = m / (1.0 - 0.9 ** step)
                vh = v / (1.0 - 0.999 ** step)
                P -= lr * mh / (np.sqrt(vh) + 1e-8)

            # Evaluate residual MSE for each restart and propose top 3
            z = P[:, 0:1] * x0[None, :] + P[:, 1:2] * x1[None, :] + P[:, 2:3]
            h = np.tanh(z)
            losses = np.mean((P[:, 3:4] * h - r_centered[None, :]) ** 2, axis=1)
            best_idx = np.argsort(losses)[:3]
            return [("tanh", float(P[i, 0]), float(P[i, 1]), float(P[i, 2])) for i in best_idx]

        return []

    def observe(self, xz: np.ndarray, target: float) -> dict | None:
        self.new.append((float(xz[0]), float(xz[1]), float(target)))
        if len(self.new) < B:
            return None

        old = self.model
        v_arr = np.array(self.new, dtype=np.float64)
        Xv, yv = v_arr[:, :2], v_arr[:, 2]

        def score(m: BasisModel) -> tuple[float, float]:
            loss = float(np.mean((m.predict(Xv) - yv) ** 2))
            return loss + PEN * len(m.nodes), loss

        candidates: list[tuple[str, BasisModel, int | None]] = [("keep", old, None)]
        if self.past:
            u_arr = np.array(self.past, dtype=np.float64)
            Xp, tp = u_arr[:, :2], u_arr[:, 2]
            refit_m = fit_basis(old.nodes, Xp, tp)
            candidates.append(("refit", refit_m, None))

            # Grow proposals
            for node in self._propose_nodes(Xp, tp, refit_m):
                candidates.append(("grow", fit_basis(old.nodes + (node,), Xp, tp), None))

            # Prune proposals (any single extra node can be pruned)
            for i in range(len(old.nodes)):
                pruned = old.nodes[:i] + old.nodes[i + 1 :]
                candidates.append(("prune", fit_basis(pruned, Xp, tp), None))

        for key, bm in self.bank:
            candidates.append(("recall", bm, key))

        scores = [score(m) for _, m, _ in candidates]
        idx = min(range(len(scores)), key=lambda k: scores[k][0])
        if scores[idx][0] + MARGIN >= scores[0][0]:
            idx = 0
        event, chosen, key = candidates[idx]

        saved = None
        if scores[0][1] < 0.045 and all(
            s[1] > 1.25 * scores[0][1] + MARGIN
            for c, s in zip(candidates, scores)
            if c[0] == "recall"
        ):
            self.serial += 1
            saved = self.serial
            self.bank = (self.bank + [(saved, old)])[-SLOTS:]

        self.past = (self.past + self.new)[-W:]
        self.new = []
        u_arr = np.array(self.past, dtype=np.float64)
        self.model = chosen if event == "recall" else fit_basis(chosen.nodes, u_arr[:, :2], u_arr[:, 2])
        return {"event": event, "slot": key, "saved": saved}


# ---------------------------------------------------------------------------
# Open symbolic learner: generic {mul, tanh(u)} (slope 1, NO hardcoded 3*)
# ---------------------------------------------------------------------------

def canon_expr(e: tuple) -> tuple:
    if e[0] == "mul":
        a, b = canon_expr(e[1]), canon_expr(e[2])
        return ("mul", a, b) if repr(a) <= repr(b) else ("mul", b, a)
    if e[0] == "tanh":
        return ("tanh", canon_expr(e[1]))
    return e


def expr_depth(e: tuple) -> int:
    if e[0] in ("bias", "in"):
        return 0
    if e[0] == "tanh":
        return 1 + expr_depth(e[1])
    return 1 + max(expr_depth(e[1]), expr_depth(e[2]))


def eval_expr(e: tuple, X: np.ndarray) -> np.ndarray:
    op = e[0]
    if op == "bias":
        return np.ones(X.shape[0], dtype=np.float64)
    if op == "in":
        return X[:, e[1]]
    if op == "tanh":
        # Generic unit-slope tanh(u) — NO hardcoded slope 3!
        return np.tanh(eval_expr(e[1], X))
    if op == "mul":
        return eval_expr(e[1], X) * eval_expr(e[2], X)
    raise ValueError(op)


@dataclass(frozen=True)
class SymModel:
    exprs: tuple  # always starts with (('bias',), ('in', 0), ('in', 1))
    weights: np.ndarray

    def eval_design(self, X: np.ndarray) -> np.ndarray:
        return np.column_stack([eval_expr(e, X) for e in self.exprs])

    def predict(self, X: np.ndarray) -> np.ndarray:
        return self.eval_design(X) @ self.weights


BASE_EXPRS = (("bias",), ("in", 0), ("in", 1))


def fit_sym(exprs: tuple, X: np.ndarray, t: np.ndarray) -> SymModel:
    F = np.column_stack([eval_expr(e, X) for e in exprs])
    return SymModel(exprs, solve_ridge(F, t))


class OpenSymLearner:
    """Dynamic expression composition from raw (1, x, z) using generic {mul, tanh(u)}."""

    def __init__(self, cap: int = 3, max_depth: int = 2):
        self.cap = cap
        self.max_depth = max_depth
        self.model = SymModel(BASE_EXPRS, np.zeros(3, dtype=np.float64))
        self.past: list[tuple[float, float, float]] = []
        self.new: list[tuple[float, float, float]] = []
        self.bank: list[tuple[int, SymModel]] = []
        self.serial = 0

    def predict(self, X: np.ndarray) -> np.ndarray:
        return self.model.predict(X)

    def n_extra(self) -> int:
        return len(self.model.exprs) - 3

    def _propose_exprs(self, cur_exprs: tuple) -> list[tuple]:
        if len(cur_exprs) - 3 >= self.cap:
            return []
        non_bias = [e for e in cur_exprs if e[0] != "bias"]
        existing = set(cur_exprs)
        props: set[tuple] = set()
        # Unary generic tanh(u)
        for u in non_bias:
            if u[0] != "tanh":  # avoid tanh(tanh(...)) redundancy
                cand = canon_expr(("tanh", u))
                if expr_depth(cand) <= self.max_depth and cand not in existing:
                    props.add(cand)
        # Binary multiplication u * v
        for i, u in enumerate(non_bias):
            for v in non_bias[i:]:
                cand = canon_expr(("mul", u, v))
                if expr_depth(cand) <= self.max_depth and cand not in existing:
                    props.add(cand)
        return sorted(props, key=repr)

    def observe(self, xz: np.ndarray, target: float) -> dict | None:
        self.new.append((float(xz[0]), float(xz[1]), float(target)))
        if len(self.new) < B:
            return None

        old = self.model
        v_arr = np.array(self.new, dtype=np.float64)
        Xv, yv = v_arr[:, :2], v_arr[:, 2]

        def score(m: SymModel) -> tuple[float, float]:
            loss = float(np.mean((m.predict(Xv) - yv) ** 2))
            return loss + PEN * (len(m.exprs) - 3), loss

        candidates: list[tuple[str, SymModel, int | None]] = [("keep", old, None)]
        if self.past:
            u_arr = np.array(self.past, dtype=np.float64)
            Xp, tp = u_arr[:, :2], u_arr[:, 2]
            candidates.append(("refit", fit_sym(old.exprs, Xp, tp), None))

            for cand_e in self._propose_exprs(old.exprs):
                candidates.append(("grow", fit_sym(old.exprs + (cand_e,), Xp, tp), None))

            for i in range(3, len(old.exprs)):
                pruned = old.exprs[:i] + old.exprs[i + 1 :]
                candidates.append(("prune", fit_sym(pruned, Xp, tp), None))

        for key, bm in self.bank:
            candidates.append(("recall", bm, key))

        scores = [score(m) for _, m, _ in candidates]
        idx = min(range(len(scores)), key=lambda k: scores[k][0])
        if scores[idx][0] + MARGIN >= scores[0][0]:
            idx = 0
        event, chosen, key = candidates[idx]

        saved = None
        if scores[0][1] < 0.045 and all(
            s[1] > 1.25 * scores[0][1] + MARGIN
            for c, s in zip(candidates, scores)
            if c[0] == "recall"
        ):
            self.serial += 1
            saved = self.serial
            self.bank = (self.bank + [(saved, old)])[-SLOTS:]

        self.past = (self.past + self.new)[-W:]
        self.new = []
        u_arr = np.array(self.past, dtype=np.float64)
        self.model = chosen if event == "recall" else fit_sym(chosen.exprs, u_arr[:, :2], u_arr[:, 2])
        return {"event": event, "slot": key, "saved": saved}


# ---------------------------------------------------------------------------
# Replay runner (exact same exogenous stream as 03-crystals/yuan.py)
# ---------------------------------------------------------------------------

def make_learner(model_name: str, seed: int):
    if model_name == "yuan_orig":
        return y.Learner()
    if model_name == "yuan_linear":
        return GenericGrowLearner("linear", seed, cap=0)
    if model_name == "yuan_open_sym":
        return OpenSymLearner(cap=3, max_depth=2)
    if model_name == "yuan_grow_rand_tanh":
        return GenericGrowLearner("rand_tanh", seed, cap=7)
    if model_name == "yuan_grow_resid_tanh":
        return GenericGrowLearner("resid_tanh", seed, cap=7)
    if model_name == "yuan_grow_rbf":
        return GenericGrowLearner("rbf", seed, cap=7)
    raise ValueError(model_name)


def replay_seed(seed: int, model_name: str) -> dict:
    rng = np.random.default_rng(seed)
    skills = y.Skills()
    is_orig = model_name == "yuan_orig"
    learner = make_learner(model_name, seed)

    nets = np.empty(y.STEPS, dtype=np.float64)
    phase_nets = [0.0, 0.0, 0.0, 0.0]
    half_nets = [0.0] * 8
    mse_all: list[float] = []
    phase_mses: list[list[float]] = [[], [], [], []]
    extra_nodes_trace: list[int] = []
    fails = 0
    explores = 0
    ops = {"keep": 0, "refit": 0, "grow": 0, "prune": 0, "recall": 0, "saved": 0}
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

        if is_orig:
            pred = learner.model.predict(y.features(x))
            extra_nodes_trace.append(len(learner.model.graph) - 3)
        else:
            pred = learner.predict(x)
            extra_nodes_trace.append(learner.n_extra())

        scores = y.utilities(pred, dist, sealed)
        choice = random_pick if explore else int(np.argmax(np.where(allowed, scores, -np.inf)))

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
            ev = learner.observe(x[choice], base_val)
            if ev is not None:
                ops[ev["event"]] += 1
                if ev["saved"] is not None:
                    ops["saved"] += 1

    return {
        "seed": seed,
        "model": model_name,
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
        "mse_obs": float(np.mean(mse_all)),
        "mse_p1": float(np.mean(phase_mses[0])),
        "mse_p2": float(np.mean(phase_mses[1])),
        "mse_p3": float(np.mean(phase_mses[2])),
        "mse_p4": float(np.mean(phase_mses[3])),
        "avg_extra_nodes": float(np.mean(extra_nodes_trace)),
        "grow": ops["grow"],
        "prune": ops["prune"],
        "recall": ops["recall"],
        "saved": ops["saved"],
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


def load_csv_by_model(path: Path) -> dict[str, dict[int, dict]]:
    out: dict[str, dict[int, dict]] = {}
    with open(path, "r", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            m = r["model"]
            s = int(r["seed"])
            rec = {
                "net_total": float(r["net_total"]),
                "net_p1": float(r["net_p1"]),
                "net_p2": float(r["net_p2"]),
                "net_p3": float(r["net_p3"]),
                "net_p4": float(r["net_p4"]),
                "fails": int(r["fails"]),
                "mse_obs": float(r["mse_obs"]),
            }
            for k in ("net_p2_first60", "net_p2_last60", "net_p3_first60", "net_p3_last60", "net_p4_first60", "net_p4_last60"):
                if k in r:
                    rec[k] = float(r[k])
            out.setdefault(m, {})[s] = rec
    return out


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--smoke", action="store_true", help="Run first 5 seeds only for timing/sanity")
    args = parser.parse_args()

    t0 = time.time()
    models = [
        "yuan_orig",
        "yuan_linear",
        "yuan_open_sym",
        "yuan_grow_rand_tanh",
        "yuan_grow_resid_tanh",
        "yuan_grow_rbf",
    ]
    seeds = list(range(83162001, 83162006 if args.smoke else 83162193))

    rows: list[dict] = []
    timings: dict[str, float] = {}
    for m in models:
        mt0 = time.time()
        for s in seeds:
            rows.append(replay_seed(s, m))
        timings[m] = round(time.time() - mt0, 3)

    by_model: dict[str, dict[int, dict]] = {}
    for r in rows:
        by_model.setdefault(r["model"], {})[r["seed"]] = r

    if args.smoke:
        print(f"SMOKE ({len(seeds)} seeds) elapsed={time.time()-t0:.2f}s")
        for m in models:
            arr = [by_model[m][s] for s in seeds]
            print(
                f"{m:22s} tot={np.mean([r['net_total'] for r in arr]):7.2f} "
                f"P1={np.mean([r['net_p1'] for r in arr]):6.2f} "
                f"P2={np.mean([r['net_p2'] for r in arr]):6.2f} "
                f"P3={np.mean([r['net_p3'] for r in arr]):6.2f} "
                f"P4={np.mean([r['net_p4'] for r in arr]):6.2f} "
                f"mse={np.mean([r['mse_obs'] for r in arr]):.4f} "
                f"nodes={np.mean([r['avg_extra_nodes'] for r in arr]):.2f} "
                f"g/p/r/s={np.mean([r['grow'] for r in arr]):.1f}/{np.mean([r['prune'] for r in arr]):.1f}/"
                f"{np.mean([r['recall'] for r in arr]):.1f}/{np.mean([r['saved'] for r in arr]):.1f} "
                f"t={timings[m]:.2f}s"
            )
        return

    # Full 192-seed mode: cross-check yuan_orig against parent
    parent = load_csv_by_model(PARENT_DIR / "summary_seeds.csv")
    adam = load_csv_by_model(ADAM_DIR / "summary_seeds.csv")

    max_diff = max(abs(by_model["yuan_orig"][s]["net_total"] - parent["yuan"][s]["net_total"]) for s in seeds)
    assert max_diff < 1e-12, f"yuan_orig mismatch: {max_diff}"

    # Attach read-only references
    for ref_name in ("adam_batch_h7", "adam_now_h7", "frozen_h7"):
        by_model[ref_name] = adam[ref_name]

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with open(OUT_DIR / "summary_seeds.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    with gzip.open(OUT_DIR / "episodes.jsonl.gz", "wt", encoding="utf-8") as gz:
        for r in rows:
            gz.write(json.dumps(r, ensure_ascii=False) + "\n")

    model_means = {}
    for m in models + ["adam_batch_h7", "adam_now_h7", "frozen_h7"]:
        is_new = m in models
        arr = np.array([by_model[m][s]["net_total"] for s in seeds])
        p_arr = np.array([[by_model[m][s][f"net_p{i}"] for i in range(1, 5)] for s in seeds])
        entry = {
            "source": "new" if is_new else "adam-followup",
            "net_total_mean": float(arr.mean()),
            "net_total_std": float(arr.std(ddof=1)),
            "phase_means": [float(x) for x in p_arr.mean(axis=0)],
            "fails_mean": float(np.mean([by_model[m][s]["fails"] for s in seeds])),
            "mse_obs_mean": float(np.mean([by_model[m][s]["mse_obs"] for s in seeds])),
            "half_means": {
                k: float(np.mean([by_model[m][s][k] for s in seeds]))
                for k in ["net_p2_first60", "net_p2_last60", "net_p3_first60", "net_p3_last60", "net_p4_first60", "net_p4_last60"]
            },
        }
        if is_new:
            entry["phase_mse_means"] = [float(np.mean([by_model[m][s][f"mse_p{i}"] for s in seeds])) for i in range(1, 5)]
            entry["avg_extra_nodes"] = float(np.mean([by_model[m][s]["avg_extra_nodes"] for s in seeds]))
            entry["ops_mean"] = {
                k: float(np.mean([by_model[m][s][k] for s in seeds]))
                for k in ("grow", "prune", "recall", "saved")
            }
            entry["wall_sec"] = timings[m]
        model_means[m] = entry

    comp_specs = [
        ("yuan_linear_minus_yuan_orig", "yuan_linear", "yuan_orig"),
        ("yuan_open_sym_minus_yuan_orig", "yuan_open_sym", "yuan_orig"),
        ("yuan_grow_rand_tanh_minus_yuan_orig", "yuan_grow_rand_tanh", "yuan_orig"),
        ("yuan_grow_resid_tanh_minus_yuan_orig", "yuan_grow_resid_tanh", "yuan_orig"),
        ("yuan_grow_rbf_minus_yuan_orig", "yuan_grow_rbf", "yuan_orig"),
        ("yuan_grow_resid_tanh_minus_yuan_linear", "yuan_grow_resid_tanh", "yuan_linear"),
        ("yuan_grow_resid_tanh_minus_adam_batch_h7", "yuan_grow_resid_tanh", "adam_batch_h7"),
        ("yuan_grow_rbf_minus_adam_batch_h7", "yuan_grow_rbf", "adam_batch_h7"),
        ("yuan_open_sym_minus_adam_batch_h7", "yuan_open_sym", "adam_batch_h7"),
        ("yuan_grow_resid_tanh_minus_frozen_h7", "yuan_grow_resid_tanh", "frozen_h7"),
    ]
    paired = {}
    for cname, a, b in comp_specs:
        d_tot = np.array([by_model[a][s]["net_total"] - by_model[b][s]["net_total"] for s in seeds])
        res = {"total": bootstrap_paired_ci(d_tot), "phases": {}}
        for i in range(1, 5):
            dp = np.array([by_model[a][s][f"net_p{i}"] - by_model[b][s][f"net_p{i}"] for s in seeds])
            res["phases"][f"phase_{i}"] = bootstrap_paired_ci(dp, seed=900956 + i)
        paired[cname] = res

    report = {
        "config": {
            "seeds_count": len(seeds),
            "seed_range": [seeds[0], seeds[-1]],
            "elapsed_sec": round(time.time() - t0, 3),
        },
        "verification": {"yuan_orig_vs_parent_max_diff": float(max_diff)},
        "model_means": model_means,
        "paired_comparisons": paired,
    }
    (OUT_DIR / "report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    # Compact RESULTS.md
    lines = ["# ABAC 192 种子消融：拿掉阿原的手写特征库", ""]
    lines.append("| 模型 | 全程净能 | P1(A) | P2(B) | P3(A) | P4(C) | MSE | 均增节点 | 增/剪/召/存 |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    for m in models + ["adam_batch_h7", "adam_now_h7", "frozen_h7"]:
        d = model_means[m]
        pm = d["phase_means"]
        nodes_s = f"{d['avg_extra_nodes']:.2f}" if "avg_extra_nodes" in d else "—"
        ops_s = (
            f"{d['ops_mean']['grow']:.1f}/{d['ops_mean']['prune']:.1f}/{d['ops_mean']['recall']:.1f}/{d['ops_mean']['saved']:.1f}"
            if "ops_mean" in d
            else "—"
        )
        lines.append(
            f"| `{m}` | {d['net_total_mean']:.2f} | {pm[0]:.2f} | {pm[1]:.2f} | {pm[2]:.2f} | {pm[3]:.2f} | "
            f"{d['mse_obs_mean']:.4f} | {nodes_s} | {ops_s} |"
        )
    lines.append("")
    lines.append("## 配对差值")
    lines.append("")
    lines.append("| 对比 | 总差值 | 95% CI | 胜/平/负 | P1 | P2 | P3 | P4 |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|")
    for cname, _, _ in comp_specs:
        c = paired[cname]
        t = c["total"]
        p = c["phases"]
        lines.append(
            f"| `{cname}` | {t['mean']:+.2f} | [{t['ci95'][0]:+.2f}, {t['ci95'][1]:+.2f}] | "
            f"{t['w_t_l'][0]}/{t['w_t_l'][1]}/{t['w_t_l'][2]} | "
            f"{p['phase_1']['mean']:+.2f} | {p['phase_2']['mean']:+.2f} | {p['phase_3']['mean']:+.2f} | {p['phase_4']['mean']:+.2f} |"
        )
    (OUT_DIR / "RESULTS.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    sums = []
    for fn in ["run_no_lib.py", "summary_seeds.csv", "episodes.jsonl.gz", "report.json", "RESULTS.md"]:
        sums.append(f"{sha256_file(OUT_DIR / fn)}  {fn}")
    (OUT_DIR / "SHA256SUMS").write_text("\n".join(sums) + "\n", encoding="utf-8")

    print("\n".join(lines))


if __name__ == "__main__":
    main()
