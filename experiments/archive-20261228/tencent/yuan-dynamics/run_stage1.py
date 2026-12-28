import time
import numpy as np
from env_lab import CausalStreamState, build_episode_data, eval_physics
from yuan_dyn import YuanAtomicHead, fmt_expr
from baselines import RLSLinearHead, Poly2DictHead, OnlineMLPHead, DualHeadAgent

D = 10
SIGMA_OBS = 0.03

def make_agent(name, seed):
    if name == 'Yuan-Atomic-Time':
        return DualHeadAgent(YuanAtomicHead(D, temporal=True), YuanAtomicHead(D, temporal=True))
    if name == 'Yuan-Atomic-NoTime':
        return DualHeadAgent(YuanAtomicHead(D, temporal=False), YuanAtomicHead(D, temporal=False))
    if name == 'SINDy-Poly2-Time':
        return DualHeadAgent(Poly2DictHead(D, temporal=True), Poly2DictHead(D, temporal=True))
    if name == 'RLS-Linear-Time':
        return DualHeadAgent(RLSLinearHead(D, temporal=True), RLSLinearHead(D, temporal=True))
    if name == 'Online-MLP-Time':
        return DualHeadAgent(OnlineMLPHead(D, temporal=True, seed=seed*2+1),
                             OnlineMLPHead(D, temporal=True, seed=seed*2+2))
    raise ValueError(name)

def make_probe(terrain, seed, T_probe=200):
    rng = np.random.default_rng(100000 + seed)
    Xs = build_episode_data(rng, T_probe, n_opts=1)[:, 0, :]
    cs = CausalStreamState(D)
    X_l, dX_l, mX_l = [], [], []
    for t in range(T_probe):
        x, dx, mx = cs.step(Xs[t])
        X_l.append(x); dX_l.append(dx); mX_l.append(mx)
    X, dX, mX = np.array(X_l), np.array(dX_l), np.array(mX_l)
    phys_name = 'static_ctrl' if terrain == 'shuffled_ctrl' else terrain
    yd, yc = eval_physics(phys_name, X, dX, mX)
    return X, dX, mX, yd, yc

def r2_score(y_true, y_pred):
    v = float(np.var(y_true))
    if v < 1e-12: return 0.0
    return 1.0 - float(np.mean((y_true - y_pred) ** 2)) / v

def run_one(agent_name, terrain, seed, T=160):
    rng_ep = np.random.default_rng(seed * 97 + 13)
    rng_act = np.random.default_rng(seed * 193 + 7)
    Xs = build_episode_data(rng_ep, T, n_opts=6)
    noise_d = rng_ep.normal(0.0, SIGMA_OBS, T)
    noise_c = rng_ep.normal(0.0, SIGMA_OBS, T)
    if terrain == 'shuffled_ctrl':
        rng_sh = np.random.default_rng(seed * 311 + 5)
        cs_tmp = CausalStreamState(D)
        d_pool, m_pool = [], []
        for t in range(T):
            _, dx_t, mx_t = cs_tmp.step(Xs[t, 0])
            d_pool.append(dx_t); m_pool.append(mx_t)
        perm = rng_sh.permutation(T)
        d_shuf, m_shuf = np.array(d_pool)[perm], np.array(m_pool)[perm]

    agent = make_agent(agent_name, seed)
    cs = CausalStreamState(D)
    phys_name = 'static_ctrl' if terrain == 'shuffled_ctrl' else terrain
    norm_utils = []
    t0 = time.perf_counter()
    for t in range(T):
        X_cand = Xs[t]
        if terrain == 'shuffled_ctrl':
            dX_cand = np.broadcast_to(d_shuf[t][None, :], X_cand.shape).copy()
            mX_cand = np.broadcast_to(m_shuf[t][None, :], X_cand.shape).copy()
        else:
            _, dX_cand, mX_cand = cs.peek_features(X_cand)
        chosen, greedy = agent.choose(X_cand, dX_cand, mX_cand, rng_act)
        td_all, tc_all = eval_physics(phys_name, X_cand, dX_cand, mX_cand)
        u_all = td_all - tc_all
        if t >= T - 40:
            ur, uo = float(np.mean(u_all)), float(np.max(u_all))
            if uo - ur > 1e-6:
                norm_utils.append((float(u_all[greedy]) - ur) / (uo - ur))
        x_obs = X_cand[chosen]
        if terrain == 'shuffled_ctrl':
            dx_obs, mx_obs = d_shuf[t], m_shuf[t]
        else:
            x_obs, dx_obs, mx_obs = cs.step(x_obs)
        agent.observe(x_obs, dx_obs, mx_obs, td_all[chosen] + noise_d[t], tc_all[chosen] + noise_c[t])

    ms = (time.perf_counter() - t0) * 1000.0
    Xp, dXp, mXp, yd_p, yc_p = make_probe(terrain, seed)
    pd_p, pc_p = agent.predict_both(Xp, dXp, mXp)
    return {
        'r2_d': r2_score(yd_p, pd_p), 'r2_c': r2_score(yc_p, pc_p),
        'norm_u': float(np.mean(norm_utils)) * 100.0, 'ms': ms,
        'sp_d': int(agent.disp.has_temporal_node()), 'sp_c': int(agent.cost.has_temporal_node()),
        'f_d': ' + '.join(fmt_expr(e) for e in agent.disp.active_exprs()),
        'f_c': ' + '.join(fmt_expr(e) for e in agent.cost.active_exprs()),
        'evals': agent.disp.cand_evals + agent.cost.cand_evals
    }

def main():
    seeds = list(range(16))
    models = ['Yuan-Atomic-Time', 'Yuan-Atomic-NoTime', 'SINDy-Poly2-Time', 'RLS-Linear-Time', 'Online-MLP-Time']
    terrains = ['river', 'mud', 'headwind', 'static_ctrl', 'shuffled_ctrl']
    print(f"=== Stage 1 Dev Benchmark (D={D}, T=160, seeds=0..15, sigma={SIGMA_OBS}) ===")
    for ter in terrains:
        print(f"\n--- Terrain: {ter} ---")
        print(f"{'Model':<20} {'R2_disp':>8} {'R2_cost':>8} {'NormU%':>8} {'ms':>7} {'Evals':>8} {'TempRate':>9}")
        for m in models:
            res = [run_one(m, ter, s) for s in seeds]
            print(f"{m:<20} {np.mean([r['r2_d'] for r in res]):8.4f} {np.mean([r['r2_c'] for r in res]):8.4f} "
                  f"{np.mean([r['norm_u'] for r in res]):7.2f}% {np.mean([r['ms'] for r in res]):7.1f} "
                  f"{np.mean([r['evals'] for r in res]):8.0f} {np.mean([r['sp_d']+r['sp_c'] for r in res])/2*100:8.1f}%")
            if m in ('Yuan-Atomic-Time', 'SINDy-Poly2-Time'):
                print(f"  [{m} s0 disp] {res[0]['f_d']}")
                print(f"  [{m} s0 cost] {res[0]['f_c']}")

if __name__ == '__main__':
    main()
