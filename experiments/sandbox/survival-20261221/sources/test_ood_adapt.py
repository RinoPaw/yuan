import sys, json, numpy as np
from concurrent.futures import ProcessPoolExecutor
from env_lab import CausalStreamState, eval_physics
from env_stage2 import update_energy
from run_stage2 import build_shuffled_pool, make_probe, make_backbone, r2_score, D, SIGMA_OBS, SCHEDULE, SEG_LEN
from test_s2_ideas import score_policy

class AdaptOOD:
    def __init__(self, D, lam=1.0, sigma2=0.25, gamma=1.0, rst_z=0.0):
        self.p = 1 + D; self.lam = lam; self.sigma2 = sigma2
        self.gamma = gamma; self.rst_z = rst_z
        self.A_inv = (1.0 / lam) * np.eye(self.p)
        self.n = 0; self.resets = 0; self.hi_cnt = 0

    def ood_var(self, X):
        F = np.concatenate([np.ones((X.shape[0], 1)), X], axis=1)
        h = np.maximum(0.0, np.einsum('ij,jk,ik->i', F, self.A_inv, F))
        return self.sigma2 * h

    def update(self, x, err=0.0, pred_sd=1.0):
        if self.rst_z > 0.0 and self.n >= 5:
            z = abs(err) / max(pred_sd, 0.03)
            self.hi_cnt = self.hi_cnt + 1 if z > self.rst_z else max(0, self.hi_cnt - 1)
            if self.hi_cnt >= 2 or z > self.rst_z * 1.8:
                self.A_inv = (1.0 / self.lam) * np.eye(self.p)
                self.n = 0; self.hi_cnt = 0; self.resets += 1
        f = np.concatenate([[1.0], x])
        Ainv = self.A_inv / self.gamma
        g = Ainv @ f
        self.A_inv = Ainv - np.outer(g, g) / (1.0 + float(f @ g))
        mx = 1.0 / self.lam
        dmx = float(np.max(np.diag(self.A_inv)))
        if dmx > mx: self.A_inv *= (mx / dmx)
        self.n += 1

def run_one(args):
    bb, pol, sc, gamma, rst_z, s2, seed = args
    if sc.startswith('inf_'): bs, E0, Em, r0, buf = sc[4:], 1000.0, 1000.0, 0.65, 0.35
    elif sc.startswith('haz_'): bs, E0, Em, r0, buf = sc, 2.5, 5.0, 0.65, 0.35
    else: bs, E0, Em, r0, buf = sc, 2.0, 4.0, 0.65, 0.30
    pt, task = ('hazard', bs[4:]) if bs.startswith('haz_') else ('standard', bs)
    sched, seg = (SCHEDULE, SEG_LEN) if task == 'switch' else ([task], 220)
    T = len(sched) * seg
    re_ = np.random.default_rng(seed * 131 + 19); ra = np.random.default_rng(seed * 257 + 11)
    Xs, ih = build_shuffled_pool(re_, T, pt)
    nd = re_.normal(0.0, SIGMA_OBS, T); nc = re_.normal(0.0, SIGMA_OBS, T)
    disp, cost = make_backbone(bb, csl=True)
    ood = AdaptOOD(D, lam=1.0, sigma2=s2, gamma=gamma, rst_z=max(0.0, rst_z))
    cs = CausalStreamState(D); probes = {ter: make_probe(ter, seed) for ter in set(sched)}
    E, alive, stp, usum, hp, fbc, prev_bl = E0, True, 0, 0.0, 0, 0, 0
    nus, pr2d, pr2c = [], [], []
    for pi, ter in enumerate(sched):
        for s in range(seg):
            if not alive: break
            t = pi * seg + s; Xc = Xs[t]; _, dXc, mXc = cs.peek_features(Xc)
            pd, vd, sd2 = disp.predict_mean_var(Xc, dXc, mXc)
            pc, vc, sc2 = cost.predict_mean_var(Xc, dXc, mXc)
            vo = ood.ood_var(Xc) if s2 > 0 else 0.0
            vcs = np.maximum(vc, vo)
            cp = np.maximum(0.0, pc + 1.645 * np.sqrt(np.maximum(0.0, vcs) + max(sc2, 1e-6)))
            sm = (E + r0 - cp) > buf; g = float(np.clip((E - buf) / max(Em - buf, 1e-6), 0.0, 1.0))
            sv, _ = score_policy(pol, pd, vd, sd2, pc, vc, sc2, vcs, cp, g, ra)
            ch, fb = (int(np.argmax(np.where(sm, sv, -1e9))), False) if np.any(sm) else (int(np.argmin(cp)), True)
            td, tc = eval_physics(ter, Xc, dXc, mXc); u = td - tc; ur, uo = float(u.mean()), float(u.max())
            usum += float(u[ch])
            if uo - ur > 1e-6: nus.append((float(u[ch]) - ur) / (uo - ur))
            if ih[t, ch]: hp += 1
            if fb: fbc += 1
            xo, dxo, mxo = cs.step(Xc[ch])
            cn = float(tc[ch]) + nc[t]; err = cn - float(pc[ch])
            psd = float(np.sqrt(max(float(vc[ch]) + max(sc2, 1e-6), 1e-6)))
            disp.observe(xo, dxo, mxo, float(td[ch]) + nd[t]); cost.observe(xo, dxo, mxo, cn)
            if rst_z < 0 and hasattr(cost, 'buf_y'):
                bl = len(cost.buf_y)
                if bl < prev_bl:
                    ood.A_inv = (1.0 / ood.lam) * np.eye(ood.p); ood.n = 0; ood.resets += 1
                prev_bl = bl
            ood.update(xo, err, psd); E, alive = update_energy(E, cn, r0, Em); stp += 1
        Xp, dXp, mXp, ydp, ycp = probes[ter]
        pr2d.append(r2_score(ydp, disp.predict(Xp, dXp, mXp))); pr2c.append(r2_score(ycp, cost.predict(Xp, dXp, mXp)))
        if not alive: break
    return (int(alive), stp, float(np.mean(nus)*100) if nus else 0.0, usum, pr2d[-1], pr2c[-1], hp, fbc, ood.resets)

if __name__ == '__main__':
    sc, out_p = sys.argv[1], sys.argv[2]
    s_lo, s_hi = int(sys.argv[3]), int(sys.argv[4])
    spec = sys.argv[5] # bb:pol:gamma:rst_z:s2
    seeds = list(range(s_lo, s_hi))
    res = {}
    print(f"=== ADAPT [{sc}] seeds {s_lo}..{s_hi-1} ===", flush=True)
    with ProcessPoolExecutor(max_workers=2) as ex:
        for item in spec.split(','):
            bb, pol, gm, rz, s2 = item.split(':')
            rows = list(ex.map(run_one, [(bb, pol, sc, float(gm), float(rz), float(s2), s) for s in seeds]))
            res[item] = rows
            a = np.array(rows)
            print(f"{bb.split('-')[0]}+{pol} g={gm} z={rz} s2={s2} -> Surv={a[:,0].mean()*100:5.1f}% Stp={a[:,1].mean():5.1f} NormU={a[:,2].mean():6.2f}% CumU={a[:,3].mean():+6.1f} R2d={a[:,4].mean():+.3f} R2c={a[:,5].mean():+.3f} Haz={a[:,6].mean():4.1f} FB={a[:,7].mean():4.1f} Rst={a[:,8].mean():4.1f}", flush=True)
    if out_p != '-':
        with open(out_p, 'w') as f: json.dump(res, f)
