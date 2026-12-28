"""Online High-Dimensional Sparse Dimension Sweep: Library-Free Sparse Yuan vs Cold-Start Adam / Sparse AdamW.

Standalone experiment in:
  /home/ubuntu/yuan-research-notes/survival-20261221/sparse-dim-sweep-20261224/
Does NOT modify any existing files on disk.

Design:
  - Exogenous crystal-foraging encounter stream (480 steps = 4 phases x 120: A -> B -> A -> C).
  - Same latent 2D signal (u, v), distances, noise, dice, exploration coin, random_pick per seed
    across all total dimensions D in {2, 8, 24, 64}, embedded with (D - 2) i.i.d. U[-1, 1]
    distractors and a seed-specific blind coordinate permutation.
  - Two rule families:
      * in_grammar:
          A: u * v
          B: 0.80 * tanh(3 * u)
          C: -u * v
      * out_of_grammar (smooth 2D non-polynomial/non-separable targets):
          A: 0.90 * sin(2.2 * u + 1.8 * v)
          B: 1.55 * exp(-2.2 * ((u - 0.35)^2 + (v + 0.35)^2)) - 0.60
          C: -0.90 * sin(2.2 * u + 1.8 * v)
  - Models (all cold-start from scratch, zero pretraining, blind to active coordinates and phase IDs):
      1. yuan_sparse        : Constant base, coordinate-blind linear + 2nd-order screen,
                              generic {in, mul, tanh(u)} growth/pruning (no hardcoded 3* or 11-item lib),
                              ridge fit, 4-slot memory bank.
      2. yuan_sparse_nomem  : Identical to yuan_sparse with memory bank disabled.
      3. adam_batch         : Cold-start 2-layer tanh MLP (H=16), batch=12 / 96 Adam steps, clear buffer.
      4. adam_now           : Cold-start 2-layer tanh MLP (H=16), sliding=12 / 4 Adam steps per obs.
      5. adamw_sparse_batch : Cold-start 2-layer tanh MLP (H=16), batch=12, AdamW + input L1 proximal shrinkage.
      6. adamw_sparse_now   : Cold-start 2-layer tanh MLP (H=16), sliding=12, AdamW + input L1 proximal shrinkage.
      7. online_linear      : Cold-start ridge regression on all D raw inputs (batch=12, window=36).
      8. oracle_adam_now    : Upper bound — same as adam_now, but fed ONLY the true 2 active coordinates.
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

OUT_DIR = Path("/home/ubuntu/yuan-research-notes/survival-20261221/sparse-dim-sweep-20261224")

STEPS = 480
PHASE_LEN = 120
B = 12
W = 36
SLOTS = 4
PEN = 0.006
MARGIN = 0.002
RIDGE = 0.04


# ---------------------------------------------------------------------------
# Environment mechanics (mirroring 03-crystals without importing or mutating it)
# ---------------------------------------------------------------------------

class Skills:
    def __init__(self) -> None:
        self.counts = [[0, 0], [0, 0]]

    def log(self, edge: int, ok: bool) -> None:
        self.counts[edge][0] += int(ok)
        self.counts[edge][1] += 1

    def ready(self) -> bool:
        return all(n >= 2 and k / n >= 0.75 for k, n in self.counts)


def utilities(pred: np.ndarray, dist: np.ndarray, sealed: np.ndarray) -> np.ndarray:
    p = np.where(sealed, 0.81, 1.0)
    return p * (5.0 + 4.0 * np.clip(pred, -1.0, 1.0) + sealed * 3.0) - dist - 0.65 * sealed


def eval_world(family: str, label: str, uv: np.ndarray, noise: np.ndarray) -> np.ndarray:
    u = uv[:, 0]
    v = uv[:, 1]
    if family == "in_grammar":
        if label == "A":
            y = u * v
        elif label == "B":
            y = 0.80 * np.tanh(3.0 * u)
        elif label == "C":
            y = -(u * v)
        else:
            raise ValueError(label)
    elif family == "out_of_grammar":
        if label == "A":
            y = 0.90 * np.sin(2.2 * u + 1.8 * v)
        elif label == "B":
            y = 1.55 * np.exp(-2.2 * ((u - 0.35) ** 2 + (v + 0.35) ** 2)) - 0.60
        elif label == "C":
            y = -0.90 * np.sin(2.2 * u + 1.8 * v)
        else:
            raise ValueError(label)
    else:
        raise ValueError(family)
    return np.clip(y + noise, -1.0, 1.0)


@dataclass
class EpisodeTape:
    seed: int
    dim: int
    active_cols: tuple[int, int]
    X_all: np.ndarray       # (480, 4, D)
    uv_all: np.ndarray      # (480, 4, 2)
    dist_all: np.ndarray    # (480, 4)
    noise_all: np.ndarray   # (480, 4)
    dice_all: np.ndarray    # (480, 2)
    coin_all: np.ndarray    # (480,)
    rpick_all: np.ndarray   # (480,)


def make_tape(seed: int, dim: int) -> EpisodeTape:
    # Shared base latent stream across D so dimension sweep is strictly controlled
    base_rng = np.random.default_rng(seed)
    uv_all = base_rng.uniform(-1.0, 1.0, size=(STEPS, 4, 2))
    dist_all = base_rng.uniform(0.2, 1.4, size=(STEPS, 4))
    noise_all = base_rng.normal(0.0, 0.035, size=(STEPS, 4))
    dice_all = base_rng.random(size=(STEPS, 2))
    coin_all = base_rng.random(size=STEPS)
    rpick_all = base_rng.integers(0, 4, size=STEPS)

    # Separate stream for distractors & blind coordinate permutation
    ext_rng = np.random.default_rng(seed * 1009 + dim * 9176 + 17)
    perm = ext_rng.permutation(dim)
    if dim == 2:
        raw = uv_all
    else:
        distractors = ext_rng.uniform(-1.0, 1.0, size=(STEPS, 4, dim - 2))
        raw = np.concatenate([uv_all, distractors], axis=2)

    X_all = np.empty_like(raw)
    X_all[:, :, perm] = raw
    active_cols = (int(perm[0]), int(perm[1]))
    return EpisodeTape(
        seed=seed,
        dim=dim,
        active_cols=active_cols,
        X_all=X_all,
        uv_all=uv_all,
        dist_all=dist_all,
        noise_all=noise_all,
        dice_all=dice_all,
        coin_all=coin_all,
        rpick_all=rpick_all,
    )


# ---------------------------------------------------------------------------
# 1. Library-Free Sparse Yuan (constant base + blind screening + generic {in, mul, tanh})
# ---------------------------------------------------------------------------

def solve_ridge(F: np.ndarray, t: np.ndarray) -> np.ndarray:
    p = F.shape[1]
    return np.linalg.solve(F.T @ F + RIDGE * np.eye(p), F.T @ t)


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
        return np.tanh(eval_expr(e[1], X))
    if op == "mul":
        return eval_expr(e[1], X) * eval_expr(e[2], X)
    raise ValueError(op)


def expr_vars(e: tuple) -> set[int]:
    op = e[0]
    if op == "bias":
        return set()
    if op == "in":
        return {int(e[1])}
    if op == "tanh":
        return expr_vars(e[1])
    if op == "mul":
        return expr_vars(e[1]) | expr_vars(e[2])
    return set()


@dataclass(frozen=True)
class SymModel:
    exprs: tuple  # starts with (('bias',),)
    weights: np.ndarray

    def predict(self, X: np.ndarray) -> np.ndarray:
        F = np.column_stack([eval_expr(e, X) for e in self.exprs])
        return F @ self.weights


def fit_sym(exprs: tuple, X: np.ndarray, t: np.ndarray) -> SymModel:
    F = np.column_stack([eval_expr(e, X) for e in exprs])
    return SymModel(exprs, solve_ridge(F, t))


def abs_corr_vec(M: np.ndarray, target: np.ndarray) -> np.ndarray:
    """Vectorized |corr(M[:, j], target)| for all columns j."""
    tc = target - target.mean()
    tn = np.linalg.norm(tc)
    if tn < 1e-12:
        return np.zeros(M.shape[1], dtype=np.float64)
    Mc = M - M.mean(axis=0, keepdims=True)
    mn = np.linalg.norm(Mc, axis=0)
    return np.abs((Mc.T @ tc) / (mn * tn + 1e-12))


class SparseYuanLearner:
    """Constant-base, library-free sparse Yuan with blind linear + 2nd-order screening."""

    def __init__(self, dim: int, memory: bool = True, cap: int = 5, max_depth: int = 2, screen_k: int = 6):
        self.dim = dim
        self.memory = memory
        self.cap = cap
        self.max_depth = max_depth
        self.screen_k = min(screen_k, dim)
        self.model = SymModel((("bias",),), np.zeros(1, dtype=np.float64))
        self.past_x: list[np.ndarray] = []
        self.past_y: list[float] = []
        self.new_x: list[np.ndarray] = []
        self.new_y: list[float] = []
        self.bank: list[tuple[int, SymModel]] = []
        self.serial = 0

    def predict(self, X: np.ndarray) -> np.ndarray:
        return self.model.predict(X)

    def n_extra(self) -> int:
        return len(self.model.exprs) - 1

    def active_vars(self) -> set[int]:
        out: set[int] = set()
        for e in self.model.exprs:
            out |= expr_vars(e)
        return out

    def _screen_coords(self, Xp: np.ndarray, resid: np.ndarray) -> list[int]:
        if self.dim <= self.screen_k:
            return list(range(self.dim))
        # Combine linear correlation |corr(x_j, r)| and 2nd-order magnitude |corr(x_j^2, r^2)|
        # Completely blind to coordinate identities & permutation-invariant.
        c_lin = abs_corr_vec(Xp, resid)
        c_sq = abs_corr_vec(Xp * Xp, resid * resid)
        k_half = max(2, self.screen_k // 2)
        top_lin = np.argsort(c_lin)[-k_half:][::-1]
        top_sq = np.argsort(c_sq)[-k_half:][::-1]
        chosen: list[int] = []
        for idx in list(top_lin) + list(top_sq):
            ii = int(idx)
            if ii not in chosen:
                chosen.append(ii)
        # Also include up to 2 already-used coordinates if room
        for v in sorted(self.active_vars()):
            if v not in chosen and len(chosen) < self.screen_k + 2:
                chosen.append(v)
        return chosen[: self.screen_k + 2]

    def _propose_grow(self, Xp: np.ndarray, tp: np.ndarray, refit_m: SymModel) -> list[tuple]:
        if len(self.model.exprs) - 1 >= self.cap:
            return []
        resid = tp - refit_m.predict(Xp)
        coords = self._screen_coords(Xp, resid)
        existing = set(self.model.exprs)
        raw_props: set[tuple] = set()

        # Raw screened variables and unary generic tanh(x_j)
        for j in coords:
            e_in = ("in", j)
            if e_in not in existing:
                raw_props.add(e_in)
            e_th = ("tanh", e_in)
            if e_th not in existing:
                raw_props.add(e_th)

        # Pairwise products among screened coords (allows 1-step discovery of pure interactions u*v)
        for a_i, j in enumerate(coords):
            for k in coords[a_i:]:
                cand = canon_expr(("mul", ("in", j), ("in", k)))
                if cand not in existing:
                    raw_props.add(cand)

        # Compose existing non-bias nodes with screened coords (depth <= max_depth)
        non_bias = [e for e in self.model.exprs if e[0] != "bias"]
        for u in non_bias:
            if u[0] != "tanh":
                cand = canon_expr(("tanh", u))
                if expr_depth(cand) <= self.max_depth and cand not in existing:
                    raw_props.add(cand)
            for j in coords[:4]:
                cand = canon_expr(("mul", u, ("in", j)))
                if expr_depth(cand) <= self.max_depth and cand not in existing:
                    raw_props.add(cand)

        if not raw_props:
            return []

        props_list = sorted(raw_props, key=repr)
        # Rank strictly on self.past residual correlation and keep top 12 for ridge + validation
        if len(props_list) > 12:
            C = np.column_stack([eval_expr(e, Xp) for e in props_list])
            scores = abs_corr_vec(C, resid)
            top_idx = np.argsort(scores)[-12:][::-1]
            props_list = [props_list[int(i)] for i in top_idx]
        return props_list

    def observe(self, x: np.ndarray, target: float) -> dict | None:
        self.new_x.append(x.copy())
        self.new_y.append(float(target))
        if len(self.new_y) < B:
            return None

        old = self.model
        Xv = np.asarray(self.new_x, dtype=np.float64)
        yv = np.asarray(self.new_y, dtype=np.float64)

        def score(m: SymModel) -> tuple[float, float]:
            loss = float(np.mean((m.predict(Xv) - yv) ** 2))
            return loss + PEN * (len(m.exprs) - 1), loss

        candidates: list[tuple[str, SymModel, int | None]] = [("keep", old, None)]
        if self.past_y:
            Xp = np.asarray(self.past_x, dtype=np.float64)
            tp = np.asarray(self.past_y, dtype=np.float64)
            refit_m = fit_sym(old.exprs, Xp, tp)
            candidates.append(("refit", refit_m, None))

            for cand_e in self._propose_grow(Xp, tp, refit_m):
                candidates.append(("grow", fit_sym(old.exprs + (cand_e,), Xp, tp), None))

            for i in range(1, len(old.exprs)):
                pruned = old.exprs[:i] + old.exprs[i + 1 :]
                candidates.append(("prune", fit_sym(pruned, Xp, tp), None))

        if self.memory:
            for key, bm in self.bank:
                candidates.append(("recall", bm, key))

        scores = [score(m) for _, m, _ in candidates]
        idx = min(range(len(scores)), key=lambda k: scores[k][0])
        if scores[idx][0] + MARGIN >= scores[0][0]:
            idx = 0
        event, chosen, key = candidates[idx]

        saved = None
        if self.memory and scores[0][1] < 0.045 and all(
            s[1] > 1.25 * scores[0][1] + MARGIN
            for c, s in zip(candidates, scores)
            if c[0] == "recall"
        ):
            self.serial += 1
            saved = self.serial
            self.bank = (self.bank + [(saved, old)])[-SLOTS:]

        self.past_x = (self.past_x + self.new_x)[-W:]
        self.past_y = (self.past_y + self.new_y)[-W:]
        self.new_x = []
        self.new_y = []

        Xp_all = np.asarray(self.past_x, dtype=np.float64)
        tp_all = np.asarray(self.past_y, dtype=np.float64)
        self.model = chosen if event == "recall" else fit_sym(chosen.exprs, Xp_all, tp_all)
        return {"event": event, "slot": key, "saved": saved}


# ---------------------------------------------------------------------------
# 2. Cold-Start MLP Baselines (Adam / AdamW + Input L1 Proximal Sparsity)
# ---------------------------------------------------------------------------

class ColdStartMLP:
    """2-layer tanh MLP (D -> H -> 1) with Adam or AdamW + proximal L1 on W1."""

    def __init__(
        self,
        dim: int,
        hidden: int,
        mode: str,
        seed: int,
        lr: float,
        wd: float = 0.0,
        l1_w1: float = 0.0,
    ) -> None:
        assert mode in ("batch", "now")
        self.dim = dim
        self.h = hidden
        self.mode = mode
        self.lr = lr
        self.wd = wd
        self.l1_w1 = l1_w1

        rng = np.random.default_rng(seed * 31337 + dim * 131 + hidden)
        # Xavier/Glorot-style init so pre-activations stay O(1) across D=2..64
        self.W1 = rng.normal(0.0, np.sqrt(1.0 / max(dim, 1)), size=(dim, hidden))
        self.b1 = np.zeros(hidden, dtype=np.float64)
        self.W2 = rng.normal(0.0, np.sqrt(1.0 / hidden), size=hidden)
        self.b2 = 0.0

        self.mW1 = np.zeros_like(self.W1)
        self.vW1 = np.zeros_like(self.W1)
        self.mb1 = np.zeros_like(self.b1)
        self.vb1 = np.zeros_like(self.b1)
        self.mW2 = np.zeros_like(self.W2)
        self.vW2 = np.zeros_like(self.W2)
        self.mb2 = 0.0
        self.vb2 = 0.0
        self.age = 0

        self.buf_x = np.empty((B, dim), dtype=np.float64)
        self.buf_y = np.empty(B, dtype=np.float64)
        self.buf_len = 0

    def predict(self, X: np.ndarray) -> np.ndarray:
        return np.tanh(X @ self.W1 + self.b1) @ self.W2 + self.b2

    def observe(self, x: np.ndarray, target: float) -> None:
        if self.buf_len < B:
            self.buf_x[self.buf_len] = x
            self.buf_y[self.buf_len] = target
            self.buf_len += 1
        else:
            self.buf_x[:-1] = self.buf_x[1:]
            self.buf_y[:-1] = self.buf_y[1:]
            self.buf_x[B - 1] = x
            self.buf_y[B - 1] = target

        is_batch = self.mode == "batch"
        if is_batch and self.buf_len < B:
            return

        n = self.buf_len
        Xb = self.buf_x[:n]
        yb = self.buf_y[:n]
        inv_n = 1.0 / n
        steps = 96 if is_batch else 4
        lr = self.lr
        wd = self.wd
        l1 = self.l1_w1

        for _ in range(steps):
            u = np.tanh(Xb @ self.W1 + self.b1)  # (n, H)
            pred = u @ self.W2 + self.b2         # (n,)
            err = (pred - yb) * inv_n            # (n,)

            gW2 = err @ u                        # (H,)
            gb2 = float(err.sum())
            dz = err[:, None] * self.W2 * (1.0 - u * u)  # (n, H)
            gW1 = Xb.T @ dz                      # (D, H)
            gb1 = dz.sum(axis=0)                 # (H,)

            self.age += 1
            ca = 1.0 - 0.9 ** self.age
            cb = 1.0 - 0.999 ** self.age

            # Decoupled weight decay (AdamW)
            if wd > 0.0:
                decay = 1.0 - lr * wd
                self.W1 *= decay
                self.W2 *= decay

            # Adam updates
            self.mW1 = 0.9 * self.mW1 + 0.1 * gW1
            self.vW1 = 0.999 * self.vW1 + 0.001 * (gW1 * gW1)
            self.W1 -= lr * (self.mW1 / ca) / (np.sqrt(self.vW1 / cb) + 1e-8)

            self.mb1 = 0.9 * self.mb1 + 0.1 * gb1
            self.vb1 = 0.999 * self.vb1 + 0.001 * (gb1 * gb1)
            self.b1 -= lr * (self.mb1 / ca) / (np.sqrt(self.vb1 / cb) + 1e-8)

            self.mW2 = 0.9 * self.mW2 + 0.1 * gW2
            self.vW2 = 0.999 * self.vW2 + 0.001 * (gW2 * gW2)
            self.W2 -= lr * (self.mW2 / ca) / (np.sqrt(self.vW2 / cb) + 1e-8)

            self.mb2 = 0.9 * self.mb2 + 0.1 * gb2
            self.vb2 = 0.999 * self.vb2 + 0.001 * (gb2 * gb2)
            self.b2 -= lr * (self.mb2 / ca) / (np.sqrt(self.vb2 / cb) + 1e-8)

            # Proximal L1 shrinkage on input layer W1 to suppress distractor dimensions
            if l1 > 0.0:
                thresh = lr * l1
                self.W1 = np.sign(self.W1) * np.maximum(np.abs(self.W1) - thresh, 0.0)

        if is_batch:
            self.buf_len = 0


# ---------------------------------------------------------------------------
# 3. Online Linear Baseline (all D raw inputs, ridge regression)
# ---------------------------------------------------------------------------

class OnlineLinear:
    def __init__(self, dim: int) -> None:
        self.dim = dim
        self.w = np.zeros(dim + 1, dtype=np.float64)
        self.past_x: list[np.ndarray] = []
        self.past_y: list[float] = []
        self.new_x: list[np.ndarray] = []
        self.new_y: list[float] = []

    def _design(self, X: np.ndarray) -> np.ndarray:
        return np.column_stack([np.ones(X.shape[0], dtype=np.float64), X])

    def predict(self, X: np.ndarray) -> np.ndarray:
        return self._design(X) @ self.w

    def observe(self, x: np.ndarray, target: float) -> None:
        self.new_x.append(x.copy())
        self.new_y.append(float(target))
        if len(self.new_y) < B:
            return
        self.past_x = (self.past_x + self.new_x)[-W:]
        self.past_y = (self.past_y + self.new_y)[-W:]
        self.new_x = []
        self.new_y = []
        F = self._design(np.asarray(self.past_x, dtype=np.float64))
        t = np.asarray(self.past_y, dtype=np.float64)
        self.w = solve_ridge(F, t)


# ---------------------------------------------------------------------------
# Episode Replay
# ---------------------------------------------------------------------------

MODEL_LIST = [
    "yuan_sparse",
    "yuan_sparse_nomem",
    "adam_batch",
    "adam_now",
    "adamw_sparse_batch",
    "adamw_sparse_now",
    "online_linear",
    "oracle_adam_now",
]


def make_model(name: str, dim: int, seed: int):
    if name == "yuan_sparse":
        return SparseYuanLearner(dim, memory=True, cap=5, max_depth=2, screen_k=6)
    if name == "yuan_sparse_nomem":
        return SparseYuanLearner(dim, memory=False, cap=5, max_depth=2, screen_k=6)
    if name == "adam_batch":
        return ColdStartMLP(dim, hidden=16, mode="batch", seed=seed, lr=0.025, wd=0.0, l1_w1=0.0)
    if name == "adam_now":
        return ColdStartMLP(dim, hidden=16, mode="now", seed=seed, lr=0.03, wd=0.0, l1_w1=0.0)
    if name == "adamw_sparse_batch":
        return ColdStartMLP(dim, hidden=16, mode="batch", seed=seed, lr=0.025, wd=0.03, l1_w1=0.02)
    if name == "adamw_sparse_now":
        return ColdStartMLP(dim, hidden=16, mode="now", seed=seed, lr=0.03, wd=0.03, l1_w1=0.025)
    if name == "online_linear":
        return OnlineLinear(dim)
    if name == "oracle_adam_now":
        return ColdStartMLP(2, hidden=16, mode="now", seed=seed, lr=0.03, wd=0.0, l1_w1=0.0)
    raise ValueError(name)


def replay_episode(tape: EpisodeTape, family: str, model_name: str) -> dict:
    model = make_model(model_name, tape.dim, tape.seed)
    skills = Skills()
    sealed = np.array([False, False, True, True])
    is_oracle = model_name == "oracle_adam_now"
    is_yuan = model_name.startswith("yuan_sparse")

    nets = np.empty(STEPS, dtype=np.float64)
    phase_nets = [0.0, 0.0, 0.0, 0.0]
    half_nets = [0.0] * 8
    mse_all: list[float] = []
    phase_mses: list[list[float]] = [[], [], [], []]
    fails = 0
    extra_nodes: list[int] = []
    active_recall_hits = 0
    ops = {"grow": 0, "prune": 0, "recall": 0, "saved": 0}
    true_set = set(tape.active_cols)

    t0 = time.perf_counter()
    for t in range(STEPS):
        p_idx = t // PHASE_LEN
        label = "ABAC"[p_idx]
        X_in = tape.uv_all[t] if is_oracle else tape.X_all[t]
        dist = tape.dist_all[t]
        noise = tape.noise_all[t]
        dice = tape.dice_all[t]
        explore = bool(tape.coin_all[t] < 0.22)
        rpick = int(tape.rpick_all[t])

        pred = model.predict(X_in)
        if is_yuan:
            extra_nodes.append(model.n_extra())
            if true_set.issubset(model.active_vars()):
                active_recall_hits += 1

        allowed = ~sealed | skills.ready()
        scores = utilities(pred, dist, sealed)
        choice = rpick if explore else int(np.argmax(np.where(allowed, scores, -np.inf)))

        ok = True
        if sealed[choice]:
            ok = bool(dice[0] < 0.90)
            skills.log(0, ok)
            if ok:
                ok = bool(dice[1] < 0.90)
                skills.log(1, ok)

        outcome = eval_world(family, label, tape.uv_all[t], noise)
        base_val = float(outcome[choice])
        net = float(ok * (5.0 + 4.0 * base_val + 3.0 * sealed[choice]) - dist[choice] - 0.65 * sealed[choice])

        nets[t] = net
        phase_nets[p_idx] += net
        half_nets[t // 60] += net
        if not ok:
            fails += 1

        if ok:
            sq = (float(pred[choice]) - base_val) ** 2
            mse_all.append(sq)
            phase_mses[p_idx].append(sq)
            ev = model.observe(X_in[choice], base_val)
            if is_yuan and ev is not None:
                if ev["event"] in ops:
                    ops[ev["event"]] += 1
                if ev["saved"] is not None:
                    ops["saved"] += 1

    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    return {
        "family": family,
        "dim": tape.dim,
        "seed": tape.seed,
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
        "mse_obs": float(np.mean(mse_all)),
        "mse_p1": float(np.mean(phase_mses[0])),
        "mse_p2": float(np.mean(phase_mses[1])),
        "mse_p3": float(np.mean(phase_mses[2])),
        "mse_p4": float(np.mean(phase_mses[3])),
        "avg_extra_nodes": float(np.mean(extra_nodes)) if extra_nodes else -1.0,
        "true_vars_covered_rate": float(active_recall_hits / STEPS) if is_yuan else -1.0,
        "grow": ops["grow"],
        "prune": ops["prune"],
        "recall": ops["recall"],
        "saved": ops["saved"],
        "wall_ms": round(elapsed_ms, 2),
    }


def bootstrap_paired(diff: np.ndarray, n_boot: int = 10000, seed: int = 902026) -> dict:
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


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seeds", type=int, default=16, help="Number of seeds (default 16 for pilot)")
    parser.add_argument("--tag", type=str, default="pilot", help="Output filename prefix tag")
    args = parser.parse_args()

    t0 = time.time()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    dims = [2, 8, 24, 64]
    families = ["in_grammar", "out_of_grammar"]
    seeds = list(range(85240001, 85240001 + args.seeds))

    rows: list[dict] = []
    # Pre-generate tapes once per (dim, seed) so both families share exact same X/dist/noise/dice/coin
    for dim in dims:
        tapes = [make_tape(s, dim) for s in seeds]
        for family in families:
            for model_name in MODEL_LIST:
                for tape in tapes:
                    rows.append(replay_episode(tape, family, model_name))

    prefix = args.tag
    csv_path = OUT_DIR / f"{prefix}_summary_seeds.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    gz_path = OUT_DIR / f"{prefix}_episodes.jsonl.gz"
    with gzip.open(gz_path, "wt", encoding="utf-8") as gz:
        for r in rows:
            gz.write(json.dumps(r, ensure_ascii=False) + "\n")

    # Organize summary
    grouped: dict[tuple[str, int, str], dict[int, dict]] = {}
    for r in rows:
        grouped.setdefault((r["family"], r["dim"], r["model"]), {})[r["seed"]] = r

    summary = {
        "config": {
            "tag": args.tag,
            "seeds_count": len(seeds),
            "seed_range": [seeds[0], seeds[-1]],
            "dims": dims,
            "families": families,
            "models": MODEL_LIST,
            "elapsed_sec": round(time.time() - t0, 3),
        },
        "table": {},
        "paired": {},
    }

    for family in families:
        summary["table"][family] = {}
        summary["paired"][family] = {}
        for dim in dims:
            dkey = str(dim)
            summary["table"][family][dkey] = {}
            summary["paired"][family][dkey] = {}
            for m in MODEL_LIST:
                recs = [grouped[(family, dim, m)][s] for s in seeds]
                summary["table"][family][dkey][m] = {
                    "net_total_mean": float(np.mean([r["net_total"] for r in recs])),
                    "net_total_std": float(np.std([r["net_total"] for r in recs], ddof=1)) if len(recs) > 1 else 0.0,
                    "phase_means": [float(np.mean([r[f"net_p{i}"] for r in recs])) for i in range(1, 5)],
                    "mse_obs_mean": float(np.mean([r["mse_obs"] for r in recs])),
                    "wall_ms_mean": float(np.mean([r["wall_ms"] for r in recs])),
                    "avg_extra_nodes": float(np.mean([r["avg_extra_nodes"] for r in recs])),
                    "true_vars_covered_rate": float(np.mean([r["true_vars_covered_rate"] for r in recs])),
                    "recall_mean": float(np.mean([r["recall"] for r in recs])),
                }

            comps = [
                ("yuan_sparse_minus_adam_batch", "yuan_sparse", "adam_batch"),
                ("yuan_sparse_minus_adam_now", "yuan_sparse", "adam_now"),
                ("yuan_sparse_minus_adamw_sparse_batch", "yuan_sparse", "adamw_sparse_batch"),
                ("yuan_sparse_minus_adamw_sparse_now", "yuan_sparse", "adamw_sparse_now"),
                ("yuan_sparse_nomem_minus_adam_batch", "yuan_sparse_nomem", "adam_batch"),
                ("yuan_sparse_nomem_minus_adamw_sparse_now", "yuan_sparse_nomem", "adamw_sparse_now"),
                ("yuan_sparse_minus_yuan_sparse_nomem", "yuan_sparse", "yuan_sparse_nomem"),
                ("adamw_sparse_now_minus_adam_now", "adamw_sparse_now", "adam_now"),
            ]
            for cname, a, b in comps:
                dt = np.array([grouped[(family, dim, a)][s]["net_total"] - grouped[(family, dim, b)][s]["net_total"] for s in seeds])
                cobj = {"total": bootstrap_paired(dt), "phases": {}}
                for i in range(1, 5):
                    dp = np.array([grouped[(family, dim, a)][s][f"net_p{i}"] - grouped[(family, dim, b)][s][f"net_p{i}"] for s in seeds])
                    cobj["phases"][f"p{i}"] = bootstrap_paired(dp, seed=902026 + i)
                summary["paired"][family][dkey][cname] = cobj

    report_path = OUT_DIR / f"{prefix}_report.json"
    report_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

    # Readable console/markdown summary
    lines = [f"# Online Sparse Dimension Sweep ({prefix}, n={len(seeds)}, elapsed={summary['config']['elapsed_sec']}s)", ""]
    for family in families:
        lines.append(f"## Family: {family}")
        for dim in dims:
            dkey = str(dim)
            lines.append(f"### D = {dim}")
            lines.append("| model | total | P1 | P2 | P3 | P4 | MSE | ms/ep | nodes | cover |")
            lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
            for m in MODEL_LIST:
                v = summary["table"][family][dkey][m]
                pm = v["phase_means"]
                lines.append(
                    f"| {m} | {v['net_total_mean']:.2f} | {pm[0]:.2f} | {pm[1]:.2f} | {pm[2]:.2f} | {pm[3]:.2f} | "
                    f"{v['mse_obs_mean']:.4f} | {v['wall_ms_mean']:.1f} | {v['avg_extra_nodes']:.2f} | {v['true_vars_covered_rate']:.2f} |"
                )
            lines.append("")
            for cname in (
                "yuan_sparse_minus_adam_batch",
                "yuan_sparse_minus_adam_now",
                "yuan_sparse_minus_adamw_sparse_batch",
                "yuan_sparse_minus_adamw_sparse_now",
                "yuan_sparse_nomem_minus_adamw_sparse_now",
            ):
                c = summary["paired"][family][dkey][cname]
                t = c["total"]
                p = c["phases"]
                lines.append(
                    f"- `{cname}`: {t['mean']:+.2f} [{t['ci95'][0]:+.2f}, {t['ci95'][1]:+.2f}] "
                    f"WTL={t['w_t_l']} | P1={p['p1']['mean']:+.1f} P2={p['p2']['mean']:+.1f} "
                    f"P3={p['p3']['mean']:+.1f} P4={p['p4']['mean']:+.1f}"
                )
            lines.append("")

    md_path = OUT_DIR / f"{prefix}_RESULTS.md"
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    # SHA256SUMS for this tag
    sums = []
    for p in [OUT_DIR / "run_sweep.py", csv_path, gz_path, report_path, md_path]:
        sums.append(f"{sha256_file(p)}  {p.name}")
    (OUT_DIR / f"{prefix}_SHA256SUMS").write_text("\n".join(sums) + "\n", encoding="utf-8")

    print("\n".join(lines))


if __name__ == "__main__":
    main()
