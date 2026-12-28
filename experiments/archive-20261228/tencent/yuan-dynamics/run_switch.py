import sys, json, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from env_lab import CausalStreamState, build_episode_data, eval_physics
from run_stage1 import make_agent, make_probe, r2_score, D, SIGMA_OBS

SCHEDULE = ['river', 'mud', 'headwind', 'river']
SEG_LEN = 160

def run_switch_one(args):
    model_name, seed = args
    T = SEG_LEN * len(SCHEDULE)
    rng_ep = np.random.default_rng(seed * 131 + 19)
    rng_act = np.random.default_rng(seed * 257 + 11)
    Xs = build_episode_data(rng_ep, T, n_opts=6)
    noise_d = rng_ep.normal(0.0, SIGMA_OBS, T)
    noise_c = rng_ep.normal(0.0, SIGMA_OBS, T)

    agent = make_agent(model_name, seed)
    cs = CausalStreamState(D)
    probes = {ter: make_probe(ter, seed) for ter in set(SCHEDULE)}

    phase_res = []
    t0 = time.perf_counter()
    for p_idx, ter in enumerate(SCHEDULE):
        early_u, late_u = [], []
        rec0 = getattr(agent.disp, 'stats', {}).get('recall', 0) + getattr(agent.cost, 'stats', {}).get('recall', 0)
        for step_in_seg in range(SEG_LEN):
            t = p_idx * SEG_LEN + step_in_seg
            X_cand = Xs[t]
            _, dX_cand, mX_cand = cs.peek_features(X_cand)
            chosen, greedy = agent.choose(X_cand, dX_cand, mX_cand, rng_act)
            td_all, tc_all = eval_physics(ter, X_cand, dX_cand, mX_cand)
            u_all = td_all - tc_all
            ur, uo = float(np.mean(u_all)), float(np.max(u_all))
            if uo - ur > 1e-6:
                nu = (float(u_all[greedy]) - ur) / (uo - ur)
                if step_in_seg < 25: early_u.append(nu)
                if step_in_seg >= SEG_LEN - 40: late_u.append(nu)
            x_obs, dx_obs, mx_obs = cs.step(X_cand[chosen])
            agent.observe(x_obs, dx_obs, mx_obs, td_all[chosen] + noise_d[t], tc_all[chosen] + noise_c[t])

        Xp, dXp, mXp, yd_p, yc_p = probes[ter]
        pd_p, pc_p = agent.predict_both(Xp, dXp, mXp)
        rec1 = getattr(agent.disp, 'stats', {}).get('recall', 0) + getattr(agent.cost, 'stats', {}).get('recall', 0)
        phase_res.append({
            'early_u': float(np.mean(early_u)) * 100.0,
            'late_u': float(np.mean(late_u)) * 100.0,
            'r2_d': r2_score(yd_p, pd_p),
            'r2_c': r2_score(yc_p, pc_p),
            'recalls': rec1 - rec0
        })
    return {'ms': (time.perf_counter() - t0) * 1000.0, 'phases': phase_res}

def main():
    models = sys.argv[1:-1]
    out_path = sys.argv[-1]
    seeds = list(range(16))
    out = {}
    with ProcessPoolExecutor(max_workers=2) as ex:
        for m in models:
            res = list(ex.map(run_switch_one, [(m, s) for s in seeds]))
            out[m] = res
            print(f"\n=== Model: {m} (avg {np.mean([r['ms'] for r in res]):.0f} ms / 640 steps) ===")
            print(f"{'Phase':<14} {'Early25%':>9} {'Late40%':>9} {'R2_disp':>8} {'R2_cost':>8} {'Recalls':>8}")
            for i, ter in enumerate(SCHEDULE):
                lbl = f"P{i+1}:{ter}"
                eu = np.mean([r['phases'][i]['early_u'] for r in res])
                lu = np.mean([r['phases'][i]['late_u'] for r in res])
                rd = np.mean([r['phases'][i]['r2_d'] for r in res])
                rc = np.mean([r['phases'][i]['r2_c'] for r in res])
                rec = np.mean([r['phases'][i]['recalls'] for r in res])
                print(f"{lbl:<14} {eu:8.2f}% {lu:8.2f}% {rd:8.4f} {rc:8.4f} {rec:8.2f}", flush=True)
    with open(out_path, 'w') as f:
        json.dump(out, f)

if __name__ == '__main__':
    main()
