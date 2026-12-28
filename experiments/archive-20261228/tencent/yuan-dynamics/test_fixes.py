import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from env_lab import CausalStreamState, build_episode_data, eval_physics
from yuan_dyn import YuanAtomicHead
from baselines import DualHeadAgent
from run_switch import SCHEDULE, SEG_LEN, make_probe, r2_score, D, SIGMA_OBS

def _run(args):
    csl, seed = args
    T = SEG_LEN * len(SCHEDULE)
    rng_ep = np.random.default_rng(seed * 131 + 19)
    rng_act = np.random.default_rng(seed * 257 + 11)
    Xs = build_episode_data(rng_ep, T, n_opts=6)
    nd = rng_ep.normal(0.0, SIGMA_OBS, T); nc = rng_ep.normal(0.0, SIGMA_OBS, T)
    ag = DualHeadAgent(YuanAtomicHead(D, True, cold_start_linear=csl),
                       YuanAtomicHead(D, True, cold_start_linear=csl))
    cs = CausalStreamState(D)
    probes = {ter: make_probe(ter, seed) for ter in set(SCHEDULE)}
    pr = []
    for pi, ter in enumerate(SCHEDULE):
        eu, lu = [], []
        r0 = ag.disp.stats['recall'] + ag.cost.stats['recall']
        for s in range(SEG_LEN):
            t = pi * SEG_LEN + s
            Xc = Xs[t]; _, dXc, mXc = cs.peek_features(Xc)
            ch, gr = ag.choose(Xc, dXc, mXc, rng_act)
            td, tc = eval_physics(ter, Xc, dXc, mXc)
            u = td - tc; ur, uo = float(u.mean()), float(u.max())
            if uo - ur > 1e-6:
                nu = (float(u[gr]) - ur) / (uo - ur)
                if s < 25: eu.append(nu)
                if s >= SEG_LEN - 40: lu.append(nu)
            xo, dxo, mxo = cs.step(Xc[ch])
            ag.observe(xo, dxo, mxo, td[ch] + nd[t], tc[ch] + nc[t])
        Xp, dXp, mXp, ydp, ycp = probes[ter]
        pdp, pcp = ag.predict_both(Xp, dXp, mXp)
        r1 = ag.disp.stats['recall'] + ag.cost.stats['recall']
        pr.append((np.mean(eu)*100, np.mean(lu)*100, r2_score(ydp, pdp), r2_score(ycp, pcp), r1-r0))
    return pr

def main():
    csl = bool(int(sys.argv[1]))
    with ProcessPoolExecutor(max_workers=2) as ex:
        res = list(ex.map(_run, [(csl, s) for s in range(16)]))
    print(f"=== Yuan-Atomic-Time Fixed (cold_start_linear={csl}, seeds 0..15) ===")
    for i, ter in enumerate(SCHEDULE):
        a = np.array([r[i] for r in res]).mean(axis=0)
        print(f"P{i+1}:{ter:<10} Early25={a[0]:6.2f}%  Late40={a[1]:6.2f}%  R2d={a[2]:.4f}  R2c={a[3]:.4f}  Recalls={a[4]:.2f}")

if __name__ == '__main__':
    main()
