"""Formal Large-Sample Online High-Dimensional Sparse Dimension Sweep.

Standalone formal script in:
  /home/ubuntu/yuan-research-notes/survival-20261221/sparse-dim-sweep-20261224/
Preserves all pilot artifacts (run_sweep.py, pilot_*) completely untouched.

Uses 64 fresh independent formal seeds (86240001..86240064), disjoint from pilot.
Adds stronger Group-Lasso sparse AdamW tiers (adamw_group_batch, adamw_group_now)
alongside the mild L1 AdamW tiers to guard against baseline under-tuning at high D.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True

OUT_DIR = Path("/home/ubuntu/yuan-research-notes/survival-20261221/sparse-dim-sweep-20261224")
if str(OUT_DIR) not in sys.path:
    sys.path.insert(0, str(OUT_DIR))

import run_sweep as rs  # noqa: E402


class GroupSparseMLP(rs.ColdStartMLP):
    """2-layer tanh MLP with AdamW + optional L1 and input-row Group-Lasso proximal shrinkage."""

    def __init__(
        self,
        dim: int,
        hidden: int,
        mode: str,
        seed: int,
        lr: float,
        wd: float = 0.0,
        l1_w1: float = 0.0,
        gl_w1: float = 0.0,
    ) -> None:
        super().__init__(dim, hidden, mode, seed, lr, wd, l1_w1)
        self.gl_w1 = gl_w1

    def observe(self, x: np.ndarray, target: float) -> None:
        if self.buf_len < rs.B:
            self.buf_x[self.buf_len] = x
            self.buf_y[self.buf_len] = target
            self.buf_len += 1
        else:
            self.buf_x[:-1] = self.buf_x[1:]
            self.buf_y[:-1] = self.buf_y[1:]
            self.buf_x[rs.B - 1] = x
            self.buf_y[rs.B - 1] = target

        is_batch = self.mode == "batch"
        if is_batch and self.buf_len < rs.B:
            return

        n = self.buf_len
        Xb = self.buf_x[:n]
        yb = self.buf_y[:n]
        inv_n = 1.0 / n
        steps = 96 if is_batch else 4
        lr = self.lr
        wd = self.wd
        l1 = self.l1_w1
        gl = self.gl_w1

        for _ in range(steps):
            u = np.tanh(Xb @ self.W1 + self.b1)
            pred = u @ self.W2 + self.b2
            err = (pred - yb) * inv_n

            gW2 = err @ u
            gb2 = float(err.sum())
            dz = err[:, None] * self.W2 * (1.0 - u * u)
            gW1 = Xb.T @ dz
            gb1 = dz.sum(axis=0)

            self.age += 1
            ca = 1.0 - 0.9 ** self.age
            cb = 1.0 - 0.999 ** self.age

            if wd > 0.0:
                decay = 1.0 - lr * wd
                self.W1 *= decay
                self.W2 *= decay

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

            if l1 > 0.0:
                thresh = lr * l1
                self.W1 = np.sign(self.W1) * np.maximum(np.abs(self.W1) - thresh, 0.0)

            if gl > 0.0:
                norms = np.linalg.norm(self.W1, axis=1, keepdims=True)
                scale = np.maximum(1.0 - (lr * gl) / np.maximum(norms, 1e-12), 0.0)
                self.W1 *= scale

        if is_batch:
            self.buf_len = 0


FORMAL_MODELS = [
    "yuan_sparse",
    "yuan_sparse_nomem",
    "adam_batch",
    "adam_now",
    "adamw_sparse_batch",
    "adamw_sparse_now",
    "adamw_group_batch",
    "adamw_group_now",
    "online_linear",
    "oracle_adam_now",
]


def make_formal_model(name: str, dim: int, seed: int):
    if name == "adamw_group_batch":
        return GroupSparseMLP(dim, hidden=16, mode="batch", seed=seed, lr=0.025, wd=0.05, l1_w1=0.0, gl_w1=0.55)
    if name == "adamw_group_now":
        return GroupSparseMLP(dim, hidden=16, mode="now", seed=seed, lr=0.03, wd=0.05, l1_w1=0.0, gl_w1=0.80)
    return rs.make_model(name, dim, seed)


def replay_formal_episode(tape: rs.EpisodeTape, family: str, model_name: str) -> dict:
    model = make_formal_model(model_name, tape.dim, tape.seed)
    skills = rs.Skills()
    sealed = np.array([False, False, True, True])
    is_oracle = model_name == "oracle_adam_now"
    is_yuan = model_name.startswith("yuan_sparse")

    nets = np.empty(rs.STEPS, dtype=np.float64)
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
    for t in range(rs.STEPS):
        p_idx = t // rs.PHASE_LEN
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
        scores = rs.utilities(pred, dist, sealed)
        choice = rpick if explore else int(np.argmax(np.where(allowed, scores, -np.inf)))

        ok = True
        if sealed[choice]:
            ok = bool(dice[0] < 0.90)
            skills.log(0, ok)
            if ok:
                ok = bool(dice[1] < 0.90)
                skills.log(1, ok)

        outcome = rs.eval_world(family, label, tape.uv_all[t], noise)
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
        "true_vars_covered_rate": float(active_recall_hits / rs.STEPS) if is_yuan else -1.0,
        "grow": ops["grow"],
        "prune": ops["prune"],
        "recall": ops["recall"],
        "saved": ops["saved"],
        "wall_ms": round(elapsed_ms, 2),
    }


def run_seed_chunk(seed: int) -> list[dict]:
    dims = [2, 8, 24, 64]
    families = ["in_grammar", "out_of_grammar"]
    out: list[dict] = []
    for dim in dims:
        tape = rs.make_tape(seed, dim)
        for family in families:
            for model_name in FORMAL_MODELS:
                out.append(replay_formal_episode(tape, family, model_name))
    return out


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seeds", type=int, default=64)
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--tag", type=str, default="formal64")
    args = parser.parse_args()

    t0 = time.time()
    dims = [2, 8, 24, 64]
    families = ["in_grammar", "out_of_grammar"]
    seeds = list(range(86240001, 86240001 + args.seeds))

    rows: list[dict] = []
    if args.workers > 1:
        with ProcessPoolExecutor(max_workers=args.workers) as ex:
            for chunk in ex.map(run_seed_chunk, seeds):
                rows.extend(chunk)
    else:
        for s in seeds:
            rows.extend(run_seed_chunk(s))

    # Deterministic ordering
    model_rank = {m: i for i, m in enumerate(FORMAL_MODELS)}
    rows.sort(key=lambda r: (r["family"], r["dim"], model_rank[r["model"]], r["seed"]))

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
            "models": FORMAL_MODELS,
            "workers": args.workers,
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
            for m in FORMAL_MODELS:
                recs = [grouped[(family, dim, m)][s] for s in seeds]
                summary["table"][family][dkey][m] = {
                    "net_total_mean": float(np.mean([r["net_total"] for r in recs])),
                    "net_total_std": float(np.std([r["net_total"] for r in recs], ddof=1)),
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
                ("yuan_sparse_minus_adamw_group_batch", "yuan_sparse", "adamw_group_batch"),
                ("yuan_sparse_minus_adamw_group_now", "yuan_sparse", "adamw_group_now"),
                ("yuan_sparse_nomem_minus_adamw_sparse_now", "yuan_sparse_nomem", "adamw_sparse_now"),
                ("yuan_sparse_nomem_minus_adamw_group_now", "yuan_sparse_nomem", "adamw_group_now"),
                ("yuan_sparse_minus_yuan_sparse_nomem", "yuan_sparse", "yuan_sparse_nomem"),
                ("adamw_group_now_minus_adamw_sparse_now", "adamw_group_now", "adamw_sparse_now"),
                ("adamw_group_now_minus_adam_now", "adamw_group_now", "adam_now"),
            ]
            for cname, a, b in comps:
                dt = np.array([grouped[(family, dim, a)][s]["net_total"] - grouped[(family, dim, b)][s]["net_total"] for s in seeds])
                cobj = {"total": rs.bootstrap_paired(dt, n_boot=20000), "phases": {}}
                for i in range(1, 5):
                    dp = np.array([grouped[(family, dim, a)][s][f"net_p{i}"] - grouped[(family, dim, b)][s][f"net_p{i}"] for s in seeds])
                    cobj["phases"][f"p{i}"] = rs.bootstrap_paired(dp, n_boot=20000, seed=902026 + i)
                summary["paired"][family][dkey][cname] = cobj

            # Also compute pointwise strongest non-oracle neural envelope per seed
            neural_rivals = [
                "adam_batch",
                "adam_now",
                "adamw_sparse_batch",
                "adamw_sparse_now",
                "adamw_group_batch",
                "adamw_group_now",
            ]
            best_neural = np.array([
                max(grouped[(family, dim, m)][s]["net_total"] for m in neural_rivals) for s in seeds
            ])
            yuan_tot = np.array([grouped[(family, dim, "yuan_sparse")][s]["net_total"] for s in seeds])
            nomem_tot = np.array([grouped[(family, dim, "yuan_sparse_nomem")][s]["net_total"] for s in seeds])
            summary["paired"][family][dkey]["yuan_sparse_minus_best_neural_envelope"] = {
                "total": rs.bootstrap_paired(yuan_tot - best_neural, n_boot=20000, seed=902099)
            }
            summary["paired"][family][dkey]["yuan_sparse_nomem_minus_best_neural_envelope"] = {
                "total": rs.bootstrap_paired(nomem_tot - best_neural, n_boot=20000, seed=902100)
            }

    report_path = OUT_DIR / f"{prefix}_report.json"
    report_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

    lines = [f"# Formal Online Sparse Dimension Sweep ({prefix}, n={len(seeds)}, elapsed={summary['config']['elapsed_sec']}s)", ""]
    for family in families:
        lines.append(f"## Family: {family}")
        for dim in dims:
            dkey = str(dim)
            lines.append(f"### D = {dim}")
            lines.append("| model | total | P1 | P2 | P3 | P4 | MSE | ms/ep | nodes | cover |")
            lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
            for m in FORMAL_MODELS:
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
                "yuan_sparse_minus_adamw_sparse_now",
                "yuan_sparse_minus_adamw_group_now",
                "yuan_sparse_nomem_minus_adamw_group_now",
                "adamw_group_now_minus_adamw_sparse_now",
                "yuan_sparse_minus_best_neural_envelope",
            ):
                c = summary["paired"][family][dkey][cname]
                t = c["total"]
                if "phases" in c:
                    p = c["phases"]
                    lines.append(
                        f"- `{cname}`: {t['mean']:+.2f} [{t['ci95'][0]:+.2f}, {t['ci95'][1]:+.2f}] "
                        f"WTL={t['w_t_l']} | P1={p['p1']['mean']:+.1f} P2={p['p2']['mean']:+.1f} "
                        f"P3={p['p3']['mean']:+.1f} P4={p['p4']['mean']:+.1f}"
                    )
                else:
                    lines.append(
                        f"- `{cname}`: {t['mean']:+.2f} [{t['ci95'][0]:+.2f}, {t['ci95'][1]:+.2f}] WTL={t['w_t_l']}"
                    )
            lines.append("")

    md_path = OUT_DIR / f"{prefix}_RESULTS.md"
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    sums = []
    for p in [OUT_DIR / "run_formal_sweep.py", csv_path, gz_path, report_path, md_path]:
        sums.append(f"{rs.sha256_file(p)}  {p.name}")
    (OUT_DIR / f"{prefix}_SHA256SUMS").write_text("\n".join(sums) + "\n", encoding="utf-8")

    print("\n".join(lines))


if __name__ == "__main__":
    main()
