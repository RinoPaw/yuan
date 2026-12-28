import time, numpy as np
from itertools import combinations
from models import ridge_fit, depth1_features, B, W, SLOTS, RIDGE

SEEDS = list(range(2000, 2016))
RULES = ['T_3way', 'T_xsq', 'T_tt', 'T_3way', 'T_n3way', 'T_tt']
def eval_truth(rule, X):
    if rule == 'T_3way':  return 2.5 * X[:, 1] * X[:, 6] * X[:, 12]
    if rule == 'T_n3way': return -2.5 * X[:, 1] * X[:, 6] * X[:, 12]
    if rule == 'T_xsq':   return 1.5 * X[:, 0] * (X[:, 4] ** 2 - 1.0 / 3.0)
    if rule == 'T_tt':    return np.tanh(3.0 * X[:, 2]) * np.tanh(3.0 * X[:, 9])

def depth2_features(X):
    D = X.shape[1]; T = np.tanh(3.0 * X)
    tri = [X[:, a] * X[:, b] * X[:, c] for a, b, c in combinations(range(D), 3)]
    xsq = [X[:, a] * (X[:, b] ** 2) for a in range(D) for b in range(D) if a != b]
    thp = [np.tanh(3.0 * X[:, a] * X[:, b]) for a in range(D) for b in range(a, D)]
    tt  = [T[:, a] * T[:, b] for a, b in combinations(range(D), 2)]
    return np.hstack([depth1_features(X), np.column_stack(tri), np.column_stack(xsq), np.column_stack(thp), np.column_stack(tt)])

def dual_ridge(F, y, lam=RIDGE):
    return F.T @ np.linalg.solve(F @ F.T + lam * np.eye(F.shape[0]), y)

class FixedRichD2:
    def __init__(self, D):
        self.p = depth2_features(np.zeros((1, D))).shape[1]
        self.w = np.zeros(self.p); self.past = []; self.new = []; self.bank = []
    def predict(self, X): return depth2_features(X) @ self.w
    def observe(self, x, y):
        self.new.append((x.copy(), float(y)))
        if len(self.new) < B: return
        Xn = np.array([p[0] for p in self.new]); yn = np.array([p[1] for p in self.new])
        Fn = depth2_features(Xn); cur_l = float(np.mean((Fn @ self.w - yn) ** 2))
        cands = [('keep', self.w, cur_l)]
        if self.past:
            Xp = np.array([p[0] for p in self.past]); yp = np.array([p[1] for p in self.past])
            wr = dual_ridge(depth2_features(Xp), yp)
            cands.append(('refit', wr, float(np.mean((Fn @ wr - yn) ** 2))))
        for wb in self.bank: cands.append(('recall', wb, float(np.mean((Fn @ wb - yn) ** 2))))
        best = min(cands, key=lambda c: c[2])
        if best[2] + 0.002 >= cur_l: best = cands[0]
        if cur_l < 0.045 and all(c[2] > 1.25 * cur_l + 0.002 for c in cands if c[0] == 'recall'):
            self.bank = (self.bank + [self.w.copy()])[-SLOTS:]
        self.past = (self.past + self.new)[-W:]; self.new = []
        if best[0] == 'recall': self.w = best[1].copy()
        else:
            Xp = np.array([p[0] for p in self.past]); yp = np.array([p[1] for p in self.past])
            self.w = dual_ridge(depth2_features(Xp), yp)

class FastD2Base:
    def __init__(self, p, sparse=False, max_k=5, pen=0.008):
        self.p, self.sparse, self.max_k, self.pen = p, sparse, max_k, pen
        self.active = [0] if sparse else None
        self.w = np.array([0.0]) if sparse else np.zeros(p)
        self.past = []; self.new = []; self.bank = []; self.evals = 0
    def predict_F(self, F): return F[:, self.active] @ self.w if self.sparse else F @ self.w
    def observe_F(self, f, y):
        self.new.append((f, float(y)))
        if len(self.new) < B: return
        Fn = np.array([q[0] for q in self.new]); yn = np.array([q[1] for q in self.new])
        if not self.sparse:
            cur_l = float(np.mean((Fn @ self.w - yn) ** 2))
            cands = [('keep', self.w, cur_l)]
            if self.past:
                Fp = np.array([q[0] for q in self.past]); yp = np.array([q[1] for q in self.past])
                wr = dual_ridge(Fp, yp)
                cands.append(('refit', wr, float(np.mean((Fn @ wr - yn) ** 2))))
            for wb in self.bank: cands.append(('recall', wb, float(np.mean((Fn @ wb - yn) ** 2))))
            best = min(cands, key=lambda c: c[2])
            if best[2] + 0.002 >= cur_l: best = cands[0]
            if cur_l < 0.045 and all(c[2] > 1.25 * cur_l + 0.002 for c in cands if c[0] == 'recall'):
                self.bank = (self.bank + [self.w.copy()])[-SLOTS:]
            self.past = (self.past + self.new)[-W:]; self.new = []
            if best[0] == 'recall': self.w = best[1].copy()
            else:
                Fp = np.array([q[0] for q in self.past]); yp = np.array([q[1] for q in self.past])
                self.w = dual_ridge(Fp, yp)
            return
        def sc(act, w):
            l = float(np.mean((Fn[:, list(act)] @ w - yn) ** 2))
            return l + self.pen * (len(act) - 1), l
        cur_c, cur_l = sc(self.active, self.w)
        cands = [('keep', tuple(self.active), self.w, cur_c, cur_l)]
        if self.past:
            Fp = np.array([q[0] for q in self.past]); yp = np.array([q[1] for q in self.past])
            Fc = Fp - Fp.mean(axis=0, keepdims=True); fn = np.linalg.norm(Fc, axis=0) + 1e-12
            sel = [0]; wc = ridge_fit(Fp[:, sel], yp)
            c, l = sc(sel, wc); cands.append(('omp', tuple(sel), wc, c, l))
            for _ in range(self.max_k):
                r = yp - Fp[:, sel] @ wc; rc = r - r.mean(); rn = np.linalg.norm(rc) + 1e-12
                corrs = np.abs((Fc.T @ rc) / (fn * rn))
                for idx in sel: corrs[idx] = -1.0
                j = int(np.argmax(corrs)); self.evals += self.p
                if corrs[j] <= 0.05: break
                sel = sel + [j]; wc = ridge_fit(Fp[:, sel], yp)
                c, l = sc(sel, wc); cands.append(('omp', tuple(sel), wc, c, l))
        for ba, bw in self.bank:
            c, l = sc(ba, bw); cands.append(('recall', ba, bw, c, l))
        best = min(cands, key=lambda it: it[3])
        if best[3] + 0.002 >= cur_c: best = cands[0]
        if cur_l < 0.045 and all(c[4] > 1.25 * cur_l + 0.002 for c in cands if c[0] == 'recall'):
            self.bank = (self.bank + [(tuple(self.active), self.w.copy())])[-SLOTS:]
        self.past = (self.past + self.new)[-W:]; self.new = []
        if best[0] == 'recall': self.active, self.w = list(best[1]), best[2].copy()
        else:
            Fp = np.array([q[0] for q in self.past]); yp = np.array([q[1] for q in self.past])
            self.active = list(best[1]); self.w = ridge_fit(Fp[:, self.active], yp)

if __name__ == '__main__':
    p = depth2_features(np.zeros((1, 16))).shape[1]
    print("Depth-2 full library dim p =", p)
    for name, sp in [('FixedRich-D2+Mem', False), ('SparseOMP-D2+Mem', True)]:
        am, rt, rv, nt, a1, a2, a3, ev, dt = [], [], [], [], [], [], [], [], []
        for seed in SEEDS:
            rng = np.random.default_rng(seed); T = len(RULES) * 120
            Xs = rng.uniform(-1, 1, (T, 4, 16)); dists = rng.uniform(0.2, 1.4, (T, 4))
            noises = rng.normal(0, 0.035, (T, 4)); coins = rng.random(T); rpicks = rng.integers(0, 4, T)
            t0 = time.perf_counter()
            Fs = depth2_features(Xs.reshape(-1, 16)).reshape(T, 4, p)
            m = FastD2Base(p, sparse=sp)
            ms, rtm, rvm, nts, p1, p2, p3 = [], [], [], [], [], [], []
            for s in range(T):
                pidx = s // 120; rule = RULES[pidx]
                truth = np.clip(eval_truth(rule, Xs[s]), -1, 1)
                pred = np.clip(m.predict_F(Fs[s]), -1, 1)
                mse = float(np.mean((pred - truth) ** 2)); ms.append(mse); pos = s % 120
                if pidx == 3 and pos < 36: rtm.append(mse)
                if pidx == 4 and pos < 36: rvm.append(mse)
                if pidx == 0 and pos >= 60: p1.append(mse)
                if pidx == 1 and pos >= 60: p2.append(mse)
                if pidx == 2 and pos >= 60: p3.append(mse)
                pick = int(rpicks[s]) if coins[s] < 0.18 else int(np.argmax(5 + 4 * pred - dists[s]))
                obs = float(np.clip(truth[pick] + noises[s, pick], -1, 1))
                nts.append(float(5 + 4 * obs - dists[s, pick])); m.observe_F(Fs[s, pick], obs)
            dt.append((time.perf_counter()-t0)*1000); am.append(np.mean(ms))
            rt.append(np.mean(rtm)); rv.append(np.mean(rvm)); nt.append(np.mean(nts))
            a1.append(np.mean(p1)); a2.append(np.mean(p2)); a3.append(np.mean(p3)); ev.append(m.evals)
        print(f"{name:17s} | All={np.mean(am):.4f} | Ret36={np.mean(rt):.4f} | Rev36={np.mean(rv):.4f} | Net={np.mean(nt):.3f} | P1L={np.mean(a1):.4f} | P2L={np.mean(a2):.4f} | P3L={np.mean(a3):.4f} | ms={np.mean(dt):.0f} | evals={np.mean(ev):.0f}")
