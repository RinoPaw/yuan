import numpy as np

B, W, SLOTS, RIDGE = 12, 36, 6, 0.04

def eval_dag(nodes, X):
    N = X.shape[0]
    vals = []
    for spec in nodes:
        op = spec[0]
        if op == 'bias': vals.append(np.ones(N))
        elif op == 'in': vals.append(X[:, spec[1]])
        elif op == 'tanh': vals.append(np.tanh(3.0 * vals[spec[1]]))
        elif op == 'mul': vals.append(vals[spec[1]] * vals[spec[2]])
    return np.column_stack(vals)

def ridge_fit(F, y, lam=RIDGE):
    p = F.shape[1]
    return np.linalg.solve(F.T @ F + lam * np.eye(p), F.T @ y)

def depth1_features(X):
    N, D = X.shape
    cols = [np.ones(N)] + [X[:, i] for i in range(D)] + [np.tanh(3.0 * X[:, i]) for i in range(D)]
    for i in range(D):
        for j in range(i, D):
            cols.append(X[:, i] * X[:, j])
    return np.column_stack(cols)

class FixedLinear:
    def __init__(self, D):
        self.D = D; self.w = np.zeros(D + 1); self.past = []; self.new = []
    def _f(self, X): return np.column_stack([np.ones(X.shape[0]), X])
    def predict(self, X): return self._f(X) @ self.w
    def param_count(self): return len(self.w)
    def observe(self, x, y):
        self.new.append((x.copy(), float(y)))
        if len(self.new) < B: return
        self.past = (self.past + self.new)[-W:]; self.new = []
        X = np.array([p[0] for p in self.past]); t = np.array([p[1] for p in self.past])
        self.w = ridge_fit(self._f(X), t)

class FixedRich:
    def __init__(self, D, memory=True):
        self.D = D; self.memory = memory
        self.p = 1 + 2 * D + D * (D + 1) // 2
        self.w = np.zeros(self.p); self.past = []; self.new = []; self.bank = []
    def predict(self, X): return depth1_features(X) @ self.w
    def param_count(self): return self.p
    def observe(self, x, y):
        self.new.append((x.copy(), float(y)))
        if len(self.new) < B: return
        Xn = np.array([p[0] for p in self.new]); yn = np.array([p[1] for p in self.new])
        Fn = depth1_features(Xn); cur_loss = float(np.mean((Fn @ self.w - yn) ** 2))
        cands = [('keep', self.w, cur_loss)]
        if self.past:
            Xp = np.array([p[0] for p in self.past]); yp = np.array([p[1] for p in self.past])
            w_ref = ridge_fit(depth1_features(Xp), yp)
            cands.append(('refit', w_ref, float(np.mean((Fn @ w_ref - yn) ** 2))))
        for wb in self.bank:
            cands.append(('recall', wb, float(np.mean((Fn @ wb - yn) ** 2))))
        best_op, best_w, best_loss = min(cands, key=lambda c: c[2])
        if best_loss + 0.002 >= cur_loss: best_op, best_w, best_loss = cands[0]
        if self.memory and cur_loss < 0.045:
            rls = [c[2] for c in cands if c[0] == 'recall']
            if all(rl > 1.25 * cur_loss + 0.002 for rl in rls):
                self.bank = (self.bank + [self.w.copy()])[-SLOTS:]
        self.past = (self.past + self.new)[-W:]; self.new = []
        if best_op == 'recall': self.w = best_w.copy()
        else:
            Xp = np.array([p[0] for p in self.past]); yp = np.array([p[1] for p in self.past])
            self.w = ridge_fit(depth1_features(Xp), yp)

class OnlineMLP:
    """2-layer tanh MLP (D -> H -> 1) trained with Adam on rolling window."""
    def __init__(self, D, H=32, lr=0.03, epochs=35, seed=0):
        rng = np.random.default_rng(seed)
        self.D, self.H, self.lr, self.epochs = D, H, lr, epochs
        self.W1 = rng.normal(0, np.sqrt(2.0 / (D + H)), (D, H))
        self.b1 = np.zeros(H)
        self.W2 = rng.normal(0, np.sqrt(2.0 / (H + 1)), (H, 1))
        self.b2 = np.zeros(1)
        self.params = ['W1', 'b1', 'W2', 'b2']
        self.m = {k: np.zeros_like(getattr(self, k)) for k in self.params}
        self.v = {k: np.zeros_like(getattr(self, k)) for k in self.params}
        self.step_t = 0; self.past = []; self.new = []
    def predict(self, X):
        h = np.tanh(X @ self.W1 + self.b1)
        return (h @ self.W2 + self.b2).ravel()
    def param_count(self): return self.D * self.H + self.H + self.H + 1
    def observe(self, x, y):
        self.new.append((x.copy(), float(y)))
        if len(self.new) < B: return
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

def eval_expr(expr, X, cache):
    if expr in cache: return cache[expr]
    op = expr[0]
    if op == 'bias': v = np.ones(X.shape[0])
    elif op == 'in': v = X[:, expr[1]]
    elif op == 'tanh': v = np.tanh(3.0 * eval_expr(expr[1], X, cache))
    elif op == 'mul': v = eval_expr(expr[1], X, cache) * eval_expr(expr[2], X, cache)
    cache[expr] = v
    return v

def eval_exprs(exprs, X):
    cache = {}
    return np.column_stack([eval_expr(e, X, cache) for e in exprs])

def expr_depth(e):
    if e[0] in ('bias', 'in'): return 0
    if e[0] == 'tanh': return 1 + expr_depth(e[1])
    return 1 + max(expr_depth(e[1]), expr_depth(e[2]))

def canon_mul(a, b):
    return ('mul', a, b) if str(a) <= str(b) else ('mul', b, a)

class RecursiveYuan:
    def __init__(self, D, memory=True, transfer=True, max_nodes=6, max_depth=3, pen=0.008):
        self.D = D; self.memory = memory; self.transfer = transfer
        self.max_nodes = max_nodes; self.max_depth = max_depth; self.pen = pen
        self.exprs = (('bias',),); self.w = np.array([0.0])
        self.past = []; self.new = []; self.bank = []
        self.stats = {'grow': 0, 'prune': 0, 'recall': 0, 'transfer': 0, 'max_depth_seen': 0}

    def predict(self, X): return eval_exprs(self.exprs, X) @ self.w
    def param_count(self): return len(self.exprs)

    def _propose_new_exprs(self, Xp, resid):
        cur = set(self.exprs)
        pool = []
        for i in range(self.D):
            e_in = ('in', i)
            if e_in not in cur: pool.append(e_in)
            e_th = ('tanh', e_in)
            if e_th not in cur: pool.append(e_th)
        for i in range(self.D):
            for j in range(i, self.D):
                e_m = canon_mul(('in', i), ('in', j))
                if e_m not in cur: pool.append(e_m)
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
        if not pool: return []
        F_pool = eval_exprs(pool, Xp)
        r = resid - resid.mean()
        r_norm = np.linalg.norm(r) + 1e-12
        Fc = F_pool - F_pool.mean(axis=0, keepdims=True)
        norms = np.linalg.norm(Fc, axis=0) + 1e-12
        corrs = np.abs((Fc.T @ r) / (norms * r_norm))
        top_idx = np.argsort(corrs)[::-1][:8]
        return [pool[i] for i in top_idx if corrs[i] > 0.05]

    def observe(self, x, y):
        self.new.append((x.copy(), float(y)))
        if len(self.new) < B: return
        Xn = np.array([p[0] for p in self.new]); yn = np.array([p[1] for p in self.new])
        def score_cand(exprs, w):
            loss = float(np.mean((eval_exprs(exprs, Xn) @ w - yn) ** 2))
            return loss + self.pen * (len(exprs) - 1), loss
        cur_cost, cur_loss = score_cand(self.exprs, self.w)
        cands = [('keep', self.exprs, self.w, cur_cost, cur_loss)]
        if self.past:
            Xp = np.array([p[0] for p in self.past]); yp = np.array([p[1] for p in self.past])
            Fp = eval_exprs(self.exprs, Xp); w_ref = ridge_fit(Fp, yp)
            c, l = score_cand(self.exprs, w_ref)
            cands.append(('refit', self.exprs, w_ref, c, l))
            resid = yp - (Fp @ w_ref)
            if len(self.exprs) < self.max_nodes:
                for ne in self._propose_new_exprs(Xp, resid):
                    g = self.exprs + (ne,)
                    wg = ridge_fit(eval_exprs(g, Xp), yp)
                    cg, lg = score_cand(g, wg)
                    cands.append(('grow', g, wg, cg, lg))
            for idx in range(1, len(self.exprs)):
                g = self.exprs[:idx] + self.exprs[idx+1:]
                wg = ridge_fit(eval_exprs(g, Xp), yp)
                cg, lg = score_cand(g, wg)
                cands.append(('prune', g, wg, cg, lg))
        for be, bw in self.bank:
            cr, lr = score_cand(be, bw)
            cands.append(('recall', be, bw, cr, lr))
            if self.transfer and self.past and be != self.exprs:
                Xp = np.array([p[0] for p in self.past]); yp = np.array([p[1] for p in self.past])
                wt = ridge_fit(eval_exprs(be, Xp), yp)
                ct, lt = score_cand(be, wt)
                cands.append(('transfer', be, wt, ct, lt))
        best = min(cands, key=lambda item: item[3])
        if best[3] + 0.002 >= cur_cost: best = cands[0]
        if self.memory and cur_loss < 0.045:
            rls = [c[4] for c in cands if c[0] == 'recall']
            if all(rl > 1.25 * cur_loss + 0.002 for rl in rls):
                self.bank = (self.bank + [(self.exprs, self.w.copy())])[-SLOTS:]
        op, chosen_exprs, chosen_w = best[0], best[1], best[2]
        if op in self.stats: self.stats[op] += 1
        self.past = (self.past + self.new)[-W:]; self.new = []
        if op == 'recall': self.exprs, self.w = chosen_exprs, chosen_w.copy()
        else:
            Xp = np.array([p[0] for p in self.past]); yp = np.array([p[1] for p in self.past])
            self.exprs = chosen_exprs; self.w = ridge_fit(eval_exprs(chosen_exprs, Xp), yp)
        md = max(expr_depth(e) for e in self.exprs)
        if md > self.stats['max_depth_seen']: self.stats['max_depth_seen'] = md
