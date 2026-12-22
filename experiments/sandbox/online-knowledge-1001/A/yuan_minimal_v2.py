import math
import numpy as np
from itertools import combinations
from models import eval_exprs, expr_depth, canon_mul

def hsic_rbf_all(X, y):
    """Vectorized HSIC-RBF between each column of X (N, D) and y (N,)."""
    N, D = X.shape
    dy = np.abs(y[:, None] - y[None, :])
    sy = float(np.median(dy)) + 1e-6
    L = np.exp(-((dy / sy) ** 2))
    Lc = L - L.mean(0, keepdims=True) - L.mean(1, keepdims=True) + L.mean()
    vy = float(np.mean(Lc * Lc))
    if vy < 1e-18: return np.zeros(D)
    # X -> (D, N, 1) - (D, 1, N)
    Xt = X.T
    dx = np.abs(Xt[:, :, None] - Xt[:, None, :])
    sx = np.median(dx.reshape(D, -1), axis=1)[:, None, None] + 1e-6
    K = np.exp(-((dx / sx) ** 2))
    Kc = K - K.mean(axis=1, keepdims=True) - K.mean(axis=2, keepdims=True) + K.mean(axis=(1, 2), keepdims=True)
    c = np.mean(Kc * Lc[None, :, :], axis=(1, 2))
    vx = np.mean(Kc * Kc, axis=(1, 2))
    out = np.where((c > 0) & (vx > 1e-18), c / np.sqrt(np.maximum(vx * vy, 1e-36)), 0.0)
    return out

def expr_leaves(e):
    if e[0] == 'bias': return 0
    if e[0] == 'in': return 1
    if e[0] == 'tanh': return expr_leaves(e[1])
    return expr_leaves(e[1]) + expr_leaves(e[2])

def mdl_prior(exprs, D):
    """Information-theoretic coding cost (nats) of specifying the expression graph."""
    logD = math.log(max(D, 2))
    return sum(expr_leaves(e) * logD + 1.0 for e in exprs if e[0] != 'bias')

def nig_log_evidence(F, y, lam=0.05, a0=1.0, b0=0.005):
    n, p = F.shape
    A = F.T @ F + lam * np.eye(p)
    Fy = F.T @ y
    w = np.linalg.solve(A, Fy)
    _, logdet = np.linalg.slogdet(A)
    an = a0 + 0.5 * n
    bn = max(1e-9, b0 + 0.5 * float(y @ y - w @ Fy))
    ev = 0.5 * p * math.log(lam) - 0.5 * logdet - an * math.log(bn)
    s2 = bn / an
    P = s2 * np.linalg.inv(A)
    return float(ev), w, P, float(s2)

class AdaptiveKalmanBrain:
    """Single-step Bayesian linear brain with self-calibrated noise & surprise forgetting."""
    def __init__(self, exprs, w=None, P=None, s2=0.15):
        self.exprs = exprs
        p = len(exprs)
        self.w = np.zeros(p) if w is None else w.copy()
        self.P = np.eye(p) if P is None else P.copy()
        self.s2 = max(0.002, float(s2))

    def predict(self, X):
        return eval_exprs(self.exprs, X) @ self.w

    def step_update(self, x, y):
        f = eval_exprs(self.exprs, x[None, :])[0]
        yhat = float(f @ self.w)
        err = float(y) - yhat
        e2 = err * err
        R = max(0.002, self.s2)
        s = float(f @ self.P @ f) + R
        nll = 0.5 * (math.log(s) + e2 / s)
        z = e2 / R
        excess = e2 - s
        if excess > 0.0:
            self.P = self.P + (excess / (float(f @ f) + 1.0)) * np.eye(len(self.w))
            s_up = float(f @ self.P @ f) + R
        else:
            s_up = s
        K = (self.P @ f) / s_up
        self.w = self.w + K * err
        self.P = self.P - np.outer(K, f @ self.P)
        # Slowly track calibrated noise level (capped so single shock doesn't hide a shift)
        self.s2 = 0.90 * self.s2 + 0.10 * min(e2, 4.0 * s)
        return err, nll, z

def d2_expr_library(D):
    """Pre-enumerated D2 expression library in the exact same expr AST format."""
    lib = [('in', i) for i in range(D)] + [('tanh', ('in', i)) for i in range(D)]
    for i in range(D):
        for j in range(i, D):
            lib.append(canon_mul(('in', i), ('in', j)))
    for a, b, c in combinations(range(D), 3):
        lib.append(canon_mul(canon_mul(('in', a), ('in', b)), ('in', c)))
    for a in range(D):
        for b in range(D):
            if a != b:
                lib.append(canon_mul(('in', a), canon_mul(('in', b), ('in', b))))
    for a, b in combinations(range(D), 2):
        lib.append(('tanh', canon_mul(('in', a), ('in', b))))
        lib.append(canon_mul(('tanh', ('in', a)), ('tanh', ('in', b))))
    return lib

def top_corr_indices(F, target, k=8):
    tc = target - target.mean()
    tn = np.linalg.norm(tc) + 1e-12
    Fc = F - F.mean(axis=0, keepdims=True)
    fn = np.linalg.norm(Fc, axis=0) + 1e-12
    corrs = np.abs((Fc.T @ tc) / (fn * tn))
    k = min(k, len(corrs))
    idx = np.argpartition(corrs, -k)[-k:]
    return idx[np.argsort(corrs[idx])[::-1]]

class OnlineStructureEngine:
    """Shared single-step Kalman + Fixed-Share memory + CUSUM + NIG-MDL engine."""
    def __init__(self, D, max_nodes=6, max_depth=3, slots=6, check_every=6):
        self.D = D; self.max_nodes = max_nodes; self.max_depth = max_depth
        self.slots = slots; self.check_every = check_every
        self.brain = AdaptiveKalmanBrain((('bias',),), s2=0.20)
        self.bank = []            # list of (exprs, w, P, s2)
        self.probs = np.array([1.0])
        self.slot_streak = {}
        self.buf_x = []; self.buf_y = []
        self.cusum = 0.0
        self.steps_since_check = 0
        self.cand_evals = 0
        self.stats = {'grow':0,'prune':0,'replace':0,'recall':0,'resets':0,'saves':0}

    def _map_idx(self): return int(np.argmax(self.probs))

    def predict(self, X):
        idx = self._map_idx()
        if idx == 0: return self.brain.predict(X)
        be, bw, _, _ = self.bank[idx - 1]
        return eval_exprs(be, X) @ bw

    def param_count(self):
        idx = self._map_idx()
        return len(self.brain.exprs) if idx == 0 else len(self.bank[idx - 1][0])

    def _maybe_save_bank(self, Xb, yb):
        if len(self.brain.exprs) <= 1 or len(yb) < 18: return
        var_y = float(np.var(yb))
        if var_y < 1e-4: return
        mse = float(np.mean((self.brain.predict(Xb) - yb) ** 2))
        if 1.0 - mse / var_y < 0.78: return
        for be, bw, _, _ in self.bank:
            bmse = float(np.mean((eval_exprs(be, Xb) @ bw - yb) ** 2))
            if bmse <= 1.25 * mse + 0.002: return
        if len(self.bank) >= self.slots:
            self.bank.pop(0); self.probs = np.delete(self.probs, 1)
        self.bank.append((self.brain.exprs, self.brain.w.copy(), self.brain.P.copy(), self.brain.s2))
        self.probs = np.append(self.probs, 0.02); self.probs /= self.probs.sum()
        self.stats['saves'] += 1

    def _structure_step(self):
        Xb = np.array(self.buf_x); yb = np.array(self.buf_y)
        g = self.brain.exprs
        ev_cur, w_cur, P_cur, s2_cur = nig_log_evidence(eval_exprs(g, Xb), yb)
        sc_cur = ev_cur - mdl_prior(g, self.D)
        resid = yb - eval_exprs(g, Xb) @ w_cur
        best = ('keep', g, w_cur, P_cur, s2_cur, sc_cur)

        for idx in range(1, len(g)):
            gp = g[:idx] + g[idx+1:]
            ev, w, P, s2 = nig_log_evidence(eval_exprs(gp, Xb), yb)
            sc = ev - mdl_prior(gp, self.D)
            if sc > best[5]: best = ('prune', gp, w, P, s2, sc)

        grow_cands, rep_cands = self._propose_candidates(Xb, yb, resid)
        if len(g) < self.max_nodes:
            for ne in grow_cands:
                if ne in g: continue
                gg = g + (ne,)
                ev, w, P, s2 = nig_log_evidence(eval_exprs(gg, Xb), yb)
                sc = ev - mdl_prior(gg, self.D)
                if sc > best[5]: best = ('grow', gg, w, P, s2, sc)
        if len(g) > 1:
            for ne in rep_cands:
                gr = (('bias',), ne)
                if gr == g: continue
                ev, w, P, s2 = nig_log_evidence(eval_exprs(gr, Xb), yb)
                sc = ev - mdl_prior(gr, self.D)
                if sc > best[5]: best = ('replace', gr, w, P, s2, sc)

        if best[0] != 'keep' and best[5] > sc_cur + 2.0:
            self.stats[best[0]] += 1
            self.brain = AdaptiveKalmanBrain(best[1], best[2], best[3], s2=best[4])
            self.probs = np.full(1 + len(self.bank), 0.05 / max(1, len(self.bank)))
            self.probs[0] = 0.95; self.probs /= self.probs.sum()
            self.cusum = 0.0

    def observe(self, x, y):
        y = float(y)
        err0, nll0, z0 = self.brain.step_update(x, y)
        slot_nlls = []
        for be, bw, bP, bs2 in self.bank:
            fm = eval_exprs(be, x[None, :])[0]
            em = y - float(fm @ bw)
            sm = float(fm @ bP @ fm) + max(0.005, bs2)
            slot_nlls.append(0.5 * (math.log(sm) + (em * em) / sm))

        K = len(self.probs)
        prior = 0.95 * self.probs + (0.05 / K)
        nlls = np.array([nll0] + slot_nlls)
        log_p = np.log(np.maximum(prior, 1e-12)) - nlls
        log_p -= log_p.max()
        p_new = np.exp(log_p)
        self.probs = p_new / p_new.sum()

        top = int(np.argmax(self.probs))
        if top > 0 and self.probs[top] > 0.85:
            self.slot_streak = {top: self.slot_streak.get(top, 0) + 1}
            if self.slot_streak[top] >= 3:
                be, bw, bP, bs2 = self.bank[top - 1]
                self.brain = AdaptiveKalmanBrain(be, bw, bP, s2=bs2)
                self.probs = np.full(1 + len(self.bank), 0.05 / max(1, len(self.bank)))
                self.probs[0] = 0.95; self.probs /= self.probs.sum()
                self.slot_streak = {}; self.cusum = 0.0
                self.buf_x = self.buf_x[-2:] + [x.copy()]
                self.buf_y = self.buf_y[-2:] + [y]
                self.steps_since_check = 0
                self.stats['recall'] += 1
                return
        else:
            self.slot_streak = {}

        self.buf_x.append(x.copy()); self.buf_y.append(y)
        if len(self.buf_x) > 48:
            self.buf_x.pop(0); self.buf_y.pop(0)

        if len(self.brain.exprs) > 1 and self.brain.s2 < 0.08:
            self.cusum = max(0.0, self.cusum + (min(z0, 20.0) - 2.5))
            if self.cusum > 25.0 and len(self.buf_y) >= 12:
                self.buf_x = self.buf_x[-3:]; self.buf_y = self.buf_y[-3:]
                self.cusum = 0.0; self.steps_since_check = 0
                self.stats['resets'] += 1
                return
        else:
            self.cusum = 0.0

        self.steps_since_check += 1
        if len(self.buf_y) >= 14 and self.steps_since_check >= self.check_every:
            self.steps_since_check = 0
            Xb = np.array(self.buf_x); yb = np.array(self.buf_y)
            self._maybe_save_bank(Xb, yb)
            var_y = float(np.var(yb))
            cur_mse = float(np.mean((self.brain.predict(Xb) - yb) ** 2))
            if var_y > 1e-4 and (1.0 - cur_mse / var_y < 0.92 or len(self.brain.exprs) > 2):
                self._structure_step()

class YuanMinimalV2(OnlineStructureEngine):
    """Open-ended recursive growth guided by unified HSIC-RBF + NIG-MDL."""
    def _build_pool(self, Xb, target):
        sc = hsic_rbf_all(Xb, target)
        K = min(5, self.D)
        top_v = [int(i) for i in np.argsort(sc)[::-1][:K]]
        pool = []
        for a in top_v:
            pool.append(('in', a)); pool.append(('tanh', ('in', a)))
        for a in top_v:
            for b in top_v:
                if a <= b:
                    em = canon_mul(('in', a), ('in', b))
                    pool.append(em)
                    if a < b:
                        pool.append(('tanh', em))
                        pool.append(canon_mul(('tanh', ('in', a)), ('tanh', ('in', b))))
                if a != b:
                    pool.append(canon_mul(('in', a), canon_mul(('in', b), ('in', b))))
        for a, b, c in combinations(top_v, 3):
            pool.append(canon_mul(canon_mul(('in', a), ('in', b)), ('in', c)))
        for e in self.brain.exprs:
            if e[0] != 'bias' and expr_depth(e) < self.max_depth:
                pool.append(('tanh', e))
                for a in top_v: pool.append(canon_mul(e, ('in', a)))
        seen = set(); uniq = []
        for e in pool:
            if e not in seen: seen.add(e); uniq.append(e)
        return uniq

    def _propose_candidates(self, Xb, yb, resid):
        g = self.brain.exprs
        pool_g = self._build_pool(Xb, resid)
        Fg = eval_exprs(pool_g, Xb)
        self.cand_evals += len(pool_g)
        grow_cands = [pool_g[i] for i in top_corr_indices(Fg, resid, k=8)]
        if len(g) <= 1:
            return grow_cands, []
        pool_r = self._build_pool(Xb, yb)
        Fr = eval_exprs(pool_r, Xb)
        self.cand_evals += len(pool_r)
        rep_cands = [pool_r[i] for i in top_corr_indices(Fr, yb, k=8)]
        return grow_cands, rep_cands

class DictOnlineBaseline(OnlineStructureEngine):
    """Fair competitor: exact same Kalman+Memory+CUSUM+NIG-MDL, brute-force D2 dictionary."""
    def __init__(self, D, depth=2, **kw):
        super().__init__(D, **kw)
        self.lib = d2_expr_library(D) if depth == 2 else (
            [('in', i) for i in range(D)] + [('tanh', ('in', i)) for i in range(D)] +
            [canon_mul(('in', i), ('in', j)) for i in range(D) for j in range(i, D)]
        )
        # Fast spec mapping matching self.lib order
        self._d2 = (depth == 2)

    def _eval_lib(self, X):
        N, D = X.shape
        T = np.tanh(3.0 * X); X2 = X * X
        cols = [X[:, i] for i in range(D)] + [T[:, i] for i in range(D)]
        for i in range(D):
            for j in range(i, D): cols.append(X[:, i] * X[:, j])
        if self._d2:
            for a, b, c in combinations(range(D), 3): cols.append(X[:, a] * X[:, b] * X[:, c])
            for a in range(D):
                for b in range(D):
                    if a != b: cols.append(X[:, a] * X2[:, b])
            for a, b in combinations(range(D), 2):
                cols.append(np.tanh(3.0 * X[:, a] * X[:, b]))
                cols.append(T[:, a] * T[:, b])
        return np.column_stack(cols)

    def _propose_candidates(self, Xb, yb, resid):
        F = self._eval_lib(Xb)
        self.cand_evals += F.shape[1]
        grow_cands = [self.lib[i] for i in top_corr_indices(F, resid, k=8)]
        if len(self.brain.exprs) <= 1:
            return grow_cands, []
        rep_cands = [self.lib[i] for i in top_corr_indices(F, yb, k=8)]
        return grow_cands, rep_cands
