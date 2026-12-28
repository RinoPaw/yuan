import numpy as np
from itertools import combinations
from models import B, W, SLOTS, RIDGE, ridge_fit, depth1_features, eval_exprs, expr_depth, canon_mul, FixedRich, OnlineMLP

def cv2_ridge_loss(F, y, lam=RIDGE):
    """Strict 2-fold out-of-sample CV loss inside a 12-point batch (zero leakage)."""
    mid = len(y) // 2
    F1, y1, F2, y2 = F[:mid], y[:mid], F[mid:], y[mid:]
    w1 = ridge_fit(F1, y1, lam=lam)
    w2 = ridge_fit(F2, y2, lam=lam)
    l1 = float(np.mean((F2 @ w1 - y2) ** 2))
    l2 = float(np.mean((F1 @ w2 - y1) ** 2))
    return 0.5 * (l1 + l2), ridge_fit(F, y, lam=lam)

class SparseOMPD1:
    """Fair sparse baseline: L0 Orthogonal Matching Pursuit over all depth-1 features + memory."""
    def __init__(self, D, memory=True, max_k=5, pen=0.008):
        self.D = D; self.memory = memory; self.max_k = max_k; self.pen = pen
        self.p = 1 + 2 * D + D * (D + 1) // 2
        self.active = [0]; self.w = np.array([0.0])
        self.past = []; self.new = []; self.bank = []
        self.cand_evals = 0

    def predict(self, X):
        F = depth1_features(X)
        return F[:, self.active] @ self.w

    def param_count(self): return len(self.active)

    def _omp_path(self, Fp, yp):
        selected = [0]
        path = [(tuple(selected), ridge_fit(Fp[:, selected], yp))]
        n_feat = Fp.shape[1]
        for _ in range(self.max_k):
            w_cur = path[-1][1]
            r = yp - Fp[:, selected] @ w_cur
            rc = r - r.mean()
            rn = np.linalg.norm(rc) + 1e-12
            Fc = Fp - Fp.mean(axis=0, keepdims=True)
            fn = np.linalg.norm(Fc, axis=0) + 1e-12
            corrs = np.abs((Fc.T @ rc) / (fn * rn))
            for idx in selected: corrs[idx] = -1.0
            best_j = int(np.argmax(corrs))
            if corrs[best_j] <= 0.05: break
            selected = selected + [best_j]
            path.append((tuple(selected), ridge_fit(Fp[:, selected], yp)))
            self.cand_evals += n_feat
        return path

    def observe(self, x, y):
        self.new.append((x.copy(), float(y)))
        if len(self.new) < B: return
        Xn = np.array([p[0] for p in self.new]); yn = np.array([p[1] for p in self.new])
        Fn = depth1_features(Xn)
        def sc(act, w):
            l = float(np.mean((Fn[:, list(act)] @ w - yn) ** 2))
            return l + self.pen * (len(act) - 1), l
        cur_c, cur_l = sc(self.active, self.w)
        cands = [('keep', tuple(self.active), self.w, cur_c, cur_l)]
        if self.past:
            Xp = np.array([p[0] for p in self.past]); yp = np.array([p[1] for p in self.past])
            Fp = depth1_features(Xp)
            for act, w_omp in self._omp_path(Fp, yp):
                c, l = sc(act, w_omp)
                cands.append(('omp', act, w_omp, c, l))
        for ba, bw in self.bank:
            c, l = sc(ba, bw)
            cands.append(('recall', ba, bw, c, l))
        best = min(cands, key=lambda it: it[3])
        if best[3] + 0.002 >= cur_c: best = cands[0]
        if self.memory and cur_l < 0.045:
            rls = [c[4] for c in cands if c[0] == 'recall']
            if all(rl > 1.25 * cur_l + 0.002 for rl in rls):
                self.bank = (self.bank + [(tuple(self.active), self.w.copy())])[-SLOTS:]
        self.past = (self.past + self.new)[-W:]; self.new = []
        if best[0] == 'recall':
            self.active, self.w = list(best[1]), best[2].copy()
        else:
            Xp = np.array([p[0] for p in self.past]); yp = np.array([p[1] for p in self.past])
            self.active = list(best[1])
            self.w = ridge_fit(depth1_features(Xp)[:, self.active], yp)

class OnlineMLPMem(OnlineMLP):
    """2-layer MLP equipped with the exact same 6-slot snapshot memory bank."""
    def __init__(self, D, H=32, lr=0.03, epochs=35, seed=0):
        super().__init__(D, H=H, lr=lr, epochs=epochs, seed=seed)
        self.bank = []
        self.recalls = 0

    def _pred_with(self, X, snap):
        W1, b1, W2, b2 = snap
        return (np.tanh(X @ W1 + b1) @ W2 + b2).ravel()

    def _snap(self):
        return (self.W1.copy(), self.b1.copy(), self.W2.copy(), self.b2.copy())

    def observe(self, x, y):
        self.new.append((x.copy(), float(y)))
        if len(self.new) < B: return
        Xn = np.array([p[0] for p in self.new]); yn = np.array([p[1] for p in self.new])
        cur_l = float(np.mean((self.predict(Xn) - yn) ** 2))
        rec_losses = [(float(np.mean((self._pred_with(Xn, s) - yn) ** 2)), s) for s in self.bank]
        if cur_l < 0.045:
            if all(rl > 1.25 * cur_l + 0.002 for rl, _ in rec_losses):
                self.bank = (self.bank + [self._snap()])[-SLOTS:]
        if rec_losses:
            best_rl, best_snap = min(rec_losses, key=lambda it: it[0])
            if best_rl + 0.015 < cur_l and best_rl < 0.08:
                self.W1, self.b1, self.W2, self.b2 = (a.copy() for a in best_snap)
                self.m = {k: np.zeros_like(getattr(self, k)) for k in self.params}
                self.v = {k: np.zeros_like(getattr(self, k)) for k in self.params}
                self.step_t = 0
                self.past = list(self.new); self.new = []
                self.recalls += 1
                return
        # Normal online Adam update on rolling window
        self.past = (self.past + self.new)[-W:]; self.new = []
        X = np.array([p[0] for p in self.past]); t = np.array([p[1] for p in self.past])[:, None]
        n = len(X)
        for _ in range(self.epochs):
            z1 = X @ self.W1 + self.b1; h = np.tanh(z1)
            pred = h @ self.W2 + self.b2; err = (pred - t) * (2.0 / n)
            gW2 = h.T @ err + 1e-4 * self.W2; gb2 = err.sum(axis=0)
            dh = (err @ self.W2.T) * (1.0 - h * h)
            gW1 = X.T @ dh + 1e-4 * self.W1; gb1 = dh.sum(axis=0)
            grads = {'W1': gW1, 'b1': gb1, 'W2': gW2, 'b2': gb2}
            self.step_t += 1
            for k in self.params:
                self.m[k] = 0.9 * self.m[k] + 0.1 * grads[k]
                self.v[k] = 0.999 * self.v[k] + 0.001 * (grads[k] ** 2)
                mh = self.m[k] / (1.0 - 0.9 ** self.step_t)
                vh = self.v[k] / (1.0 - 0.999 ** self.step_t)
                setattr(self, k, getattr(self, k) - self.lr * mh / (np.sqrt(vh) + 1e-8))

class YuanV2:
    """Ablatable RecursiveYuan V2 with 2-fold CV fast adaptation & residual-energy probe."""
    def __init__(self, D, memory=True, transfer=True, max_depth=3, fast_adapt=True, energy_probe=True, max_nodes=6, pen=0.008):
        self.D = D; self.memory = memory; self.transfer = transfer
        self.max_depth = max_depth; self.fast_adapt = fast_adapt; self.energy_probe = energy_probe
        self.max_nodes = max_nodes; self.pen = pen
        self.exprs = (('bias',),); self.w = np.array([0.0])
        self.past = []; self.new = []; self.bank = []
        self.cand_evals = 0
        self.stats = {'grow':0,'prune':0,'recall':0,'transfer':0,'fast_adapt':0,'e_grow':0,'max_depth_seen':0}

    def predict(self, X): return eval_exprs(self.exprs, X) @ self.w
    def param_count(self): return len(self.exprs)

    def _screen_pool(self, pool, Xp, resid, top_k=8):
        if not pool: return []
        self.cand_evals += len(pool)
        F_pool = eval_exprs(pool, Xp)
        r = resid - resid.mean(); rn = np.linalg.norm(r) + 1e-12
        Fc = F_pool - F_pool.mean(axis=0, keepdims=True)
        norms = np.linalg.norm(Fc, axis=0) + 1e-12
        corrs = np.abs((Fc.T @ r) / (norms * rn))
        idx = np.argsort(corrs)[::-1][:top_k]
        return [pool[i] for i in idx if corrs[i] > 0.05]

    def _propose_standard(self, Xp, resid):
        cur = set(self.exprs); pool = []
        for i in range(self.D):
            e_in = ('in', i)
            if e_in not in cur: pool.append(e_in)
            e_th = ('tanh', e_in)
            if e_th not in cur: pool.append(e_th)
        for i in range(self.D):
            for j in range(i, self.D):
                em = canon_mul(('in', i), ('in', j))
                if em not in cur: pool.append(em)
        if self.max_depth >= 2:
            active = [e for e in self.exprs if e[0] != 'bias']
            for e in active:
                if expr_depth(e) < self.max_depth:
                    et = ('tanh', e)
                    if et not in cur: pool.append(et)
                    for i in range(self.D):
                        em = canon_mul(e, ('in', i))
                        if em not in cur: pool.append(em)
                    for e2 in active:
                        em2 = canon_mul(e, e2)
                        if em2 not in cur and expr_depth(em2) <= self.max_depth:
                            pool.append(em2)
        return self._screen_pool(pool, Xp, resid, top_k=8)

    def _propose_energy(self, Xp, resid):
        """Second-moment (heteroscedasticity) screen: Corr(r^2, x_i^2) to escape flat plateaus."""
        cur = set(self.exprs)
        r2 = resid ** 2; r2c = r2 - r2.mean(); r2n = np.linalg.norm(r2c) + 1e-12
        X2 = Xp ** 2; X2c = X2 - X2.mean(axis=0, keepdims=True)
        x2n = np.linalg.norm(X2c, axis=0) + 1e-12
        scores = np.abs((X2c.T @ r2c) / (x2n * r2n))
        K = min(5, self.D)
        top_v = [int(i) for i in np.argsort(scores)[::-1][:K]]
        pool = []
        for a, b, c in combinations(top_v, 3):
            e3 = canon_mul(canon_mul(('in', a), ('in', b)), ('in', c))
            if e3 not in cur: pool.append(e3)
        for a, b in combinations(top_v, 2):
            e_th = ('tanh', canon_mul(('in', a), ('in', b)))
            if e_th not in cur: pool.append(e_th)
            e_tt = canon_mul(('tanh', ('in', a)), ('tanh', ('in', b)))
            if e_tt not in cur: pool.append(e_tt)
        for a in top_v:
            for b in top_v:
                if a != b:
                    e_sq = canon_mul(('in', a), canon_mul(('in', b), ('in', b)))
                    if e_sq not in cur: pool.append(e_sq)
        return self._screen_pool(pool, Xp, resid, top_k=6)

    def observe(self, x, y):
        self.new.append((x.copy(), float(y)))
        if len(self.new) < B: return
        Xn = np.array([p[0] for p in self.new]); yn = np.array([p[1] for p in self.new])
        def sc(exprs, w):
            l = float(np.mean((eval_exprs(exprs, Xn) @ w - yn) ** 2))
            return l + self.pen * (len(exprs) - 1), l
        cur_c, cur_l = sc(self.exprs, self.w)
        cands = [('keep', self.exprs, self.w, cur_c, cur_l)]
        if self.past:
            Xp = np.array([p[0] for p in self.past]); yp = np.array([p[1] for p in self.past])
            Fp = eval_exprs(self.exprs, Xp); w_ref = ridge_fit(Fp, yp)
            c, l = sc(self.exprs, w_ref); cands.append(('refit', self.exprs, w_ref, c, l))
            resid = yp - (Fp @ w_ref)
            if len(self.exprs) < self.max_nodes:
                for ne in self._propose_standard(Xp, resid):
                    g = self.exprs + (ne,); wg = ridge_fit(eval_exprs(g, Xp), yp)
                    cg, lg = sc(g, wg); cands.append(('grow', g, wg, cg, lg))
                if self.energy_probe and self.max_depth >= 2 and cur_l > 0.03 and len(Xp) >= 24:
                    for ne in self._propose_energy(Xp, resid):
                        g = self.exprs + (ne,); wg = ridge_fit(eval_exprs(g, Xp), yp)
                        cg, lg = sc(g, wg); cands.append(('e_grow', g, wg, cg, lg))
            for idx in range(1, len(self.exprs)):
                g = self.exprs[:idx] + self.exprs[idx+1:]
                wg = ridge_fit(eval_exprs(g, Xp), yp)
                cg, lg = sc(g, wg); cands.append(('prune', g, wg, cg, lg))
        for be, bw in self.bank:
            cr, lr = sc(be, bw); cands.append(('recall', be, bw, cr, lr))
            if self.transfer and self.past and be != self.exprs:
                Xp = np.array([p[0] for p in self.past]); yp = np.array([p[1] for p in self.past])
                wt = ridge_fit(eval_exprs(be, Xp), yp)
                ct, lt = sc(be, wt); cands.append(('transfer', be, wt, ct, lt))
        if self.fast_adapt:
            seen_g = set()
            for g in [self.exprs] + [be for be, _ in self.bank]:
                if len(g) <= 1 or g in seen_g: continue
                seen_g.add(g)
                cv_l, w_fast = cv2_ridge_loss(eval_exprs(g, Xn), yn)
                if cv_l < 0.08:
                    cands.append(('fast_adapt', g, w_fast, cv_l + self.pen * (len(g) - 1), cv_l))
        best = min(cands, key=lambda it: it[3])
        if best[3] + 0.002 >= cur_c: best = cands[0]
        if self.memory and cur_l < 0.045:
            rls = [c[4] for c in cands if c[0] == 'recall']
            if all(rl > 1.25 * cur_l + 0.002 for rl in rls):
                self.bank = (self.bank + [(self.exprs, self.w.copy())])[-SLOTS:]
        op, ch_e, ch_w = best[0], best[1], best[2]
        if op in self.stats: self.stats[op] += 1
        if op == 'fast_adapt':
            self.past = list(self.new); self.new = []
            self.exprs, self.w = ch_e, ch_w.copy()
        else:
            self.past = (self.past + self.new)[-W:]; self.new = []
            if op == 'recall': self.exprs, self.w = ch_e, ch_w.copy()
            else:
                Xp = np.array([p[0] for p in self.past]); yp = np.array([p[1] for p in self.past])
                self.exprs = ch_e; self.w = ridge_fit(eval_exprs(ch_e, Xp), yp)
        md = max(expr_depth(e) for e in self.exprs)
        if md > self.stats['max_depth_seen']: self.stats['max_depth_seen'] = md
