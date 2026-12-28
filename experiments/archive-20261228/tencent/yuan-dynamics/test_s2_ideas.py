import sys, json, numpy as np
from concurrent.futures import ProcessPoolExecutor
from env_lab import CausalStreamState, eval_physics
from env_stage2 import update_energy
from yuan_dyn import YuanAtomicHead
from run_stage2 import build_shuffled_pool, make_probe, make_backbone, r2_score, D, SIGMA_OBS, SCHEDULE, SEG_LEN

class RidgeOOD:
    def __init__(self, D, lam=1.0, sigma2=0.25):
        self.A_inv = (1.0 / lam) * np.eye(1 + D)
        self.sigma2 = sigma2
        self.s_inv = (1.0 / lam) * np.eye(1 + D)
        self.n = 0
        self.y_sum = 0.0
        self.y_sq = 0.0

    def leverage(self, X):
        F = np.concatenate([np.ones((X.shape[0], 1)), X], axis=1)
        return np.maximum(0.0, np.einsum('ij,jk,ik->i', F, self.A_inv, F))

    def ood_var(self, X, mode):
        h = self.leverage(X)
        if mode == 1:
            return self.sigma2 * h
        if mode == 2:
            return self.sigma2 * h
        if mode == 3:
            # adaptive variance using observed cost spread
            if self.n >= 5:
                mean = self.y_sum / self.n
                emp_v = max(0.04, self.y_sq / self.n - mean * mean)
            else:
                emp_v = 0.25
            return emp_v * h
        if mode == 4:
            # reset-free ridge uncertainty using fixed larger prior on extrapolation
            return 0.50 * h
        return 0.0

    def update(self, x, y):
        f = np.concatenate([[1.0], x])
        g = self.A_inv @ f
        self.A_inv = self.A_inv - np.outer(g, g) / (1.0 + float(f @ g))
        self.n += 1
        self.y_sum += y
        self.y_sq += y * y

def score_policy(pol, pd, vd, sd2, pc, vc, sc2, vc_safe, c_plus, g, rng):
    u_hat = pd - pc
    ig = 0.5 * np.log1p(vd / max(sd2, 1e-6)) + 0.5 * np.log1p(vc / max(sc2, 1e-6))
    if pol == 'SafeInfo-0.5': sc = u_hat + 0.50 * g * ig
    elif pol == 'SafeInfo-0.25': sc = u_hat + 0.25 * g * ig
    elif pol == 'LCB-SafeOnly': sc = pd - c_plus
    elif pol == 'Safe-LCB-Info25': sc = pd - c_plus + 0.25 * g * ig
    elif pol == 'Safe-DispUCB': sc = pd + g * np.sqrt(np.maximum(0.0, vd)) - c_plus
    elif pol == 'Safe-UCB':
        sc = pd + g * np.sqrt(np.maximum(0.0, vd + vc)) - (1.0 - g) * c_plus - g * pc
    elif pol == 'Safe-TS':
        sc = (pd + rng.normal(0.0, 1.0, len(pd)) * np.sqrt(np.maximum(0.0, vd))) - (pc + rng.normal(0.0, 1.0, len(pc)) * np.sqrt(np.maximum(0.0, vc)))
    elif pol == 'Safe-TS-OOD':
        sc = (pd + rng.normal(0.0, 1.0, len(pd)) * np.sqrt(np.maximum(0.0, vd))) - (pc + rng.normal(0.0, 1.0, len(pc)) * np.sqrt(np.maximum(0.0, vc_safe)))
    elif pol == 'SafeGreedy': sc = u_hat
    else: raise ValueError(pol)
    return sc, ig

def run_exp(args):
    bb, pol, ood_m, sc, seed = args
    if sc.startswith('inf_'):
        bs, E0, Em, r0, buf = sc[4:], 1000.0, 1000.0, 0.65, 0.35
    elif sc.startswith('haz_'):
        bs, E0, Em, r0, buf = sc, 2.5, 5.0, 0.65, 0.35
    else:
        bs, E0, Em, r0, buf = sc, 2.0, 4.0, 0.65, 0.30
    pt, task = ('hazard', bs[4:]) if bs.startswith('haz_') else ('standard', bs)
    sched, seg = (SCHEDULE, SEG_LEN) if task == 'switch' else ([task], 220)
    T = len(sched) * seg
    re_ = np.random.default_rng(seed * 131 + 19); ra = np.random.default_rng(seed * 257 + 11)
    Xs, ih = build_shuffled_pool(re_, T, pt)
    nd = re_.normal(0.0, SIGMA_OBS, T); nc = re_.normal(0.0, SIGMA_OBS, T)
    disp, cost = make_backbone(bb, csl=True)
    ood = RidgeOOD(D, lam=1.0, sigma2=0.25); cs = CausalStreamState(D)
    probes = {ter: make_probe(ter, seed) for ter in set(sched)}
    E, alive, stp, usum, hp, fbc = E0, True, 0, 0.0, 0, 0
    nus, pr2d, pr2c, igh, igl = [], [], [], [], []
    for pi, ter in enumerate(sched):
        for s in range(seg):
            if not alive: break
            t = pi * seg + s; Xc = Xs[t]; _, dXc, mXc = cs.peek_features(Xc)
            pd, vd, sd2 = disp.predict_mean_var(Xc, dXc, mXc)
            pc, vc, sc2 = cost.predict_mean_var(Xc, dXc, mXc)
            vo = ood.ood_var(Xc, ood_m)
            vcs = np.maximum(vc, vo) if ood_m in (1, 3, 4) else (vc + vo if ood_m == 2 else vc)
            cp = np.maximum(0.0, pc + 1.645 * np.sqrt(np.maximum(0.0, vcs) + max(sc2, 1e-6)))
            sm = (E + r0 - cp) > buf; g = float(np.clip((E - buf) / max(Em - buf, 1e-6), 0.0, 1.0))
            sv, ig = score_policy(pol, pd, vd, sd2, pc, vc, sc2, vcs, cp, g, ra)
            if np.any(sm): ch, fb = int(np.argmax(np.where(sm, sv, -1e9))), False
            else: ch, fb = int(np.argmin(cp)), True
            td, tc = eval_physics(ter, Xc, dXc, mXc); u = td - tc; ur, uo = float(u.mean()), float(u.max())
            usum += float(u[ch])
            if uo - ur > 1e-6: nus.append((float(u[ch]) - ur) / (uo - ur))
            if g >= 0.6: igh.append(float(ig[ch]))
            elif g <= 0.35: igl.append(float(ig[ch]))
            if ih[t, ch]: hp += 1
            if fb: fbc += 1
            xo, dxo, mxo = cs.step(Xc[ch])
            cn = float(tc[ch]) + nc[t]; disp.observe(xo, dxo, mxo, float(td[ch]) + nd[t]); cost.observe(xo, dxo, mxo, cn)
            ood.update(xo, cn); E, alive = update_energy(E, cn, r0, Em); stp += 1
        Xp, dXp, mXp, ydp, ycp = probes[ter]
        pr2d.append(r2_score(ydp, disp.predict(Xp, dXp, mXp))); pr2c.append(r2_score(ycp, cost.predict(Xp, dXp, mXp)))
        if not alive: break
    return (int(alive), stp, float(np.mean(nus)*100) if nus else 0.0, usum, pr2d[-1], pr2c[-1],
            float(np.mean(pr2d)), float(np.mean(pr2c)), hp, fbc,
            float(np.mean(igh)) if igh else -1.0, float(np.mean(igl)) if igl else -1.0)

def show(rows, label):
    a = np.array(rows)
    ih = a[:,10][a[:,10]>=0]; il = a[:,11][a[:,11]>=0]
    hi_s = f"{np.mean(ih):.2f}" if len(ih) else "-"
    lo_s = f"{np.mean(il):.2f}" if len(il) else "-"
    print(f"{label:<26} Surv={a[:,0].mean()*100:5.1f}% Stp={a[:,1].mean():5.1f} NormU={a[:,2].mean():6.2f}% CumU={a[:,3].mean():+6.1f} R2d={a[:,4].mean():+.3f} R2c={a[:,5].mean():+.3f} Haz={a[:,8].mean():4.1f} FB={a[:,9].mean():4.1f} IG={hi_s}/{lo_s}", flush=True)

if __name__ == '__main__':
    sc, ood_m = sys.argv[1], int(sys.argv[2])
    s_lo, s_hi = int(sys.argv[3]), int(sys.argv[4])
    spec = sys.argv[5] # comma list bb:pol
    out_p = sys.argv[6] if len(sys.argv) > 6 else ''
    items = [tuple(x.split(':')) for x in spec.split(',')]
    seeds = list(range(s_lo, s_hi))
    print(f"=== TEST [{sc}] ood={ood_m} seeds {s_lo}..{s_hi-1} ===", flush=True)
    res = {}
    with ProcessPoolExecutor(max_workers=2) as ex:
        for bb, pol in items:
            rows = list(ex.map(run_exp, [(bb, pol, ood_m, sc, s) for s in seeds]))
            res[bb + '|' + pol] = rows
            show(rows, bb.split('-')[0] + '+' + pol)
    if out_p:
        with open(out_p, 'w') as f: json.dump(res, f)
