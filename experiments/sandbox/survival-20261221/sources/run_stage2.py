import sys, json, math, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from env_lab import CausalStreamState, eval_physics, build_episode_data
from env_stage2 import build_hazard_episode_data, update_energy
from yuan_dyn import YuanAtomicHead
from baselines import Poly2DictHead, RLSLinearHead

D = 10
SIGMA_OBS = 0.03
SCHEDULE = ['river', 'mud', 'headwind', 'river']
SEG_LEN = 160

def r2_score(y, p):
    v = float(np.var(y))
    return 0.0 if v < 1e-12 else float(1.0 - np.mean((y - p) ** 2) / v)

def make_probe(ter, seed, n=120):
    rng = np.random.default_rng(7777 + seed * 31 + sum(ord(c) for c in ter))
    Xs = build_episode_data(rng, n + 20, n_opts=1)[:, 0, :]
    cs = CausalStreamState(D)
    X_l, dX_l, mX_l = [], [], []
    for t in range(n + 20):
        xo, dxo, mxo = cs.step(Xs[t])
        if t >= 20:
            X_l.append(xo); dX_l.append(dxo); mX_l.append(mxo)
    Xp, dXp, mXp = np.array(X_l), np.array(dX_l), np.array(mX_l)
    yd, yc = eval_physics(ter, Xp, dXp, mXp)
    return Xp, dXp, mXp, yd, yc

def make_backbone(name, csl=True):
    if name == 'Yuan-Atomic-Time':
        return YuanAtomicHead(D, True, cold_start_linear=csl), YuanAtomicHead(D, True, cold_start_linear=csl)
    if name == 'SINDy-Poly2-Time':
        return Poly2DictHead(D, True, cold_start_linear=csl), Poly2DictHead(D, True, cold_start_linear=csl)
    if name == 'RLS-Linear-Time':
        return RLSLinearHead(D, True), RLSLinearHead(D, True)
    raise ValueError(name)

def build_shuffled_pool(rng, T, pool_type):
    if pool_type == 'standard':
        return build_episode_data(rng, T, n_opts=6), np.zeros((T, 6), dtype=bool)
    Xs = build_hazard_episode_data(rng, T, n_normal=6, n_hazard=2)
    is_haz = np.zeros((T, 8), dtype=bool); is_haz[:, 6:] = True
    for t in range(T):
        perm = rng.permutation(8)
        Xs[t] = Xs[t, perm]; is_haz[t] = is_haz[t, perm]
    return Xs, is_haz

class SafeActiveAgent:
    def __init__(self, disp, cost, policy, r0=0.65, E_max=5.0, buf=0.35, z_risk=1.645, beta0=0.50):
        self.disp = disp; self.cost = cost; self.policy = policy
        self.r0 = r0; self.E_max = E_max; self.buf = buf
        self.z_risk = z_risk; self.beta0 = beta0

    def energy_gate(self, E):
        return float(np.clip((E - self.buf) / max(self.E_max - self.buf, 1e-6), 0.0, 1.0))

    def choose(self, X, dX, mX, E, rng):
        pd, vd, sd2 = self.disp.predict_mean_var(X, dX, mX)
        pc, vc, sc2 = self.cost.predict_mean_var(X, dX, mX)
        u_hat = pd - pc
        ig = 0.5 * np.log1p(vd / max(sd2, 1e-6)) + 0.5 * np.log1p(vc / max(sc2, 1e-6))
        c_plus = np.maximum(0.0, pc + self.z_risk * np.sqrt(np.maximum(0.0, vc) + max(sc2, 1e-6)))
        safe_mask = (E + self.r0 - c_plus) > self.buf
        g = self.energy_gate(E); fb = False; pol = self.policy
        if pol == 'Greedy': ch = int(np.argmax(u_hat))
        elif pol == 'EpsGreedy-10': ch = int(rng.integers(0, len(X))) if rng.random() < 0.10 else int(np.argmax(u_hat))
        elif pol == 'EpsGreedy-5': ch = int(rng.integers(0, len(X))) if rng.random() < 0.05 else int(np.argmax(u_hat))
        elif pol == 'Energy-Eps': ch = int(rng.integers(0, len(X))) if rng.random() < (0.20 * g) else int(np.argmax(u_hat))
        elif pol == 'Info-NoSafety': ch = int(np.argmax(u_hat + self.beta0 * ig))
        elif pol in ('SafeGreedy', 'LCB-SafeOnly', 'SafeInfo', 'LCB-Info', 'Rand-Safe'):
            if np.any(safe_mask):
                if pol == 'Rand-Safe':
                    idx_ok = np.flatnonzero(safe_mask)
                    ch = int(rng.choice(idx_ok))
                else:
                    if pol == 'SafeGreedy': sc = u_hat
                    elif pol == 'LCB-SafeOnly': sc = pd - c_plus
                    elif pol == 'LCB-Info': sc = pd - c_plus + self.beta0 * g * ig
                    else: sc = u_hat + self.beta0 * g * ig
                    ch = int(np.argmax(np.where(safe_mask, sc, -1e9)))
            else:
                ch = int(np.argmin(c_plus)); fb = True
        else: raise ValueError(pol)
        return ch, float(ig[ch]), fb, g

    def observe(self, x, dx, mx, y_d, y_c):
        self.disp.observe(x, dx, mx, y_d); self.cost.observe(x, dx, mx, y_c)

def run_one_s2(args):
    backbone, policy, scenario, seed = args
    if scenario.startswith('inf_'):
        base_sc = scenario[4:]
        E0, E_max, r0, buf = 1000.0, 1000.0, 0.65, 0.35
    else:
        base_sc = scenario
        if base_sc.startswith('haz_'):
            E0, E_max, r0, buf = 2.5, 5.0, 0.65, 0.35
        else:
            E0, E_max, r0, buf = 2.0, 4.0, 0.65, 0.30
    pool_type, task = ('hazard', base_sc[4:]) if base_sc.startswith('haz_') else ('standard', base_sc)
    sched, seg = (SCHEDULE, SEG_LEN) if task == 'switch' else ([task], 220)
    T = len(sched) * seg
    rng_ep = np.random.default_rng(seed * 131 + 19)
    rng_act = np.random.default_rng(seed * 257 + 11)
    Xs, is_haz = build_shuffled_pool(rng_ep, T, pool_type)
    nd = rng_ep.normal(0.0, SIGMA_OBS, T); nc = rng_ep.normal(0.0, SIGMA_OBS, T)
    disp, cost = make_backbone(backbone, csl=True)
    ag = SafeActiveAgent(disp, cost, policy, r0=r0, E_max=E_max, buf=buf)
    cs = CausalStreamState(D)
    probes = {ter: make_probe(ter, seed) for ter in set(sched)}
    E, alive, steps, min_E = E0, True, 0, E0
    u_sum, c_sum, reg_sum = 0.0, 0.0, 0.0
    norm_us, late_us, ig_hi, ig_lo = [], [], [], []
    haz_picks, fb_cnt = 0, 0
    pr2d, pr2c, plate = [], [], []
    t0 = time.time()
    for pi, ter in enumerate(sched):
        pl = []
        for s in range(seg):
            if not alive: break
            t = pi * seg + s
            Xc = Xs[t]; _, dXc, mXc = cs.peek_features(Xc)
            ch, ig_c, fb, g = ag.choose(Xc, dXc, mXc, E, rng_act)
            td, tc = eval_physics(ter, Xc, dXc, mXc)
            u = td - tc; ur, uo = float(u.mean()), float(u.max())
            u_ch, c_ch = float(u[ch]), float(tc[ch])
            u_sum += u_ch; c_sum += c_ch; reg_sum += (uo - u_ch)
            if uo - ur > 1e-6:
                nu = (u_ch - ur) / (uo - ur); norm_us.append(nu)
                if s >= seg - 40:
                    pl.append(nu)
                    if pi == len(sched) - 1: late_us.append(nu)
            if g >= 0.6: ig_hi.append(ig_c)
            elif g <= 0.35: ig_lo.append(ig_c)
            if is_haz[t, ch]: haz_picks += 1
            if fb: fb_cnt += 1
            xo, dxo, mxo = cs.step(Xc[ch])
            cn = c_ch + nc[t]; dn = float(td[ch]) + nd[t]
            ag.observe(xo, dxo, mxo, dn, cn)
            E, alive = update_energy(E, cn, r0, E_max)
            min_E = min(min_E, E); steps += 1
        Xp, dXp, mXp, ydp, ycp = probes[ter]
        pr2d.append(r2_score(ydp, ag.disp.predict(Xp, dXp, mXp)))
        pr2c.append(r2_score(ycp, ag.cost.predict(Xp, dXp, mXp)))
        plate.append(float(np.mean(pl)) * 100.0 if pl else 0.0)
        if not alive: break
    return {
        'backbone': backbone, 'policy': policy, 'scenario': scenario, 'seed': seed,
        'survived': int(alive), 'steps': steps, 'T': T, 'min_E': float(min_E),
        'cum_u': float(u_sum), 'mean_u': float(u_sum / max(1, steps)),
        'mean_c': float(c_sum / max(1, steps)), 'reg_alive': float(reg_sum),
        'norm_u': float(np.mean(norm_us) * 100.0) if norm_us else 0.0,
        'late_u': float(np.mean(late_us) * 100.0) if late_us else 0.0,
        'r2_d': float(pr2d[-1]), 'r2_c': float(pr2c[-1]),
        'r2_d_mean': float(np.mean(pr2d)), 'r2_c_mean': float(np.mean(pr2c)),
        'phase_late': plate, 'phase_r2d': pr2d, 'phase_r2c': pr2c,
        'ig_hi': float(np.mean(ig_hi)) if ig_hi else -1.0,
        'ig_lo': float(np.mean(ig_lo)) if ig_lo else -1.0,
        'haz_picks': int(haz_picks), 'fb_cnt': int(fb_cnt),
        'ms': (time.time() - t0) * 1000.0
    }

def summarize(rows, label):
    surv = np.mean([r['survived'] for r in rows]) * 100.0
    steps = np.mean([r['steps'] for r in rows])
    nu = np.mean([r['norm_u'] for r in rows])
    cu = np.mean([r['cum_u'] for r in rows])
    r2d = np.mean([r['r2_d'] for r in rows])
    r2c = np.mean([r['r2_c'] for r in rows])
    haz = np.mean([r['haz_picks'] for r in rows])
    fb = np.mean([r['fb_cnt'] for r in rows])
    igh = [r['ig_hi'] for r in rows if r['ig_hi'] >= 0]
    igl = [r['ig_lo'] for r in rows if r['ig_lo'] >= 0]
    hi_s = f"{np.mean(igh):.2f}" if igh else "-"
    lo_s = f"{np.mean(igl):.2f}" if igl else "-"
    print(f"{label:<24} Surv={surv:5.1f}% Stp={steps:5.1f} NormU={nu:6.2f}% CumU={cu:+6.1f} R2d={r2d:+.3f} R2c={r2c:+.3f} Haz={haz:4.1f} FB={fb:4.1f} IG={hi_s}/{lo_s}", flush=True)

def main():
    scenario, out_path = sys.argv[1], sys.argv[2]
    s_lo, s_hi = int(sys.argv[3]), int(sys.argv[4])
    spec = sys.argv[5]
    configs = [tuple(x.split(':')) for x in spec.split(',')]
    seeds = list(range(s_lo, s_hi))
    print(f"=== S2 [{scenario}] seeds {s_lo}..{s_hi-1} ===", flush=True)
    out = {}
    with ProcessPoolExecutor(max_workers=2) as ex:
        for bb, pol in configs:
            rows = list(ex.map(run_one_s2, [(bb, pol, scenario, s) for s in seeds]))
            out[bb + "|" + pol] = rows
            summarize(rows, bb.split('-')[0] + "+" + pol)
    with open(out_path, 'w') as f:
        json.dump(out, f)

if __name__ == '__main__':
    main()
