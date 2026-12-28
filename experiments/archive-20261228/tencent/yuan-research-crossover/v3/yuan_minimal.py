import numpy as np
from itertools import combinations
from models import eval_exprs, expr_depth, canon_mul

def hsic_rbf(x, y):
    dx = np.abs(x[:, None] - x[None, :])
    dy = np.abs(y[:, None] - y[None, :])
    sx = float(np.median(dx)) + 1e-6
    sy = float(np.median(dy)) + 1e-6
    K = np.exp(-((dx / sx) ** 2))
    L = np.exp(-((dy / sy) ** 2))
    Kc = K - K.mean(0, keepdims=True) - K.mean(1, keepdims=True) + K.mean()
    Lc = L - L.mean(0, keepdims=True) - L.mean(1, keepdims=True) + L.mean()
    c = float(np.mean(Kc * Lc))
    vx = float(np.mean(Kc * Kc)); vy = float(np.mean(Lc * Lc))
    return 0.0 if c <= 0 or vx < 1e-18 or vy < 1e-18 else c / np.sqrt(vx * vy)

def nig_log_evidence(F, y, lam=0.05, a0=1.0, b0=0.005):
    """Exact Normal-Inverse-Gamma log marginal likelihood (scale-invariant Occam's razor)."""
    n, p = F.shape
    A = F.T @ F + lam * np.eye(p)
    Fy = F.T @ y
    w = np.linalg.solve(A, Fy)
    sign, logdet = np.linalg.slogdet(A)
    an = a0 + 0.5 * n
    bn = max(1e-9, b0 + 0.5 * float(y @ y - w @ Fy))
    score = 0.5 * p * np.log(lam) - 0.5 * logdet - an * np.log(bn)
    P = (bn / an) * np.linalg.inv(A)
    return float(score), w, P

class AdaptiveKalmanBrain:
    """Single-step Bayesian linear brain with surprise-driven forgetting."""
    def __init__(self, exprs, w=None, P=None, R=0.01):
        self.exprs = exprs
        p = len(exprs)
        self.w = np.zeros(p) if w is None else w.copy()
        self.P = np.eye(p) if P is None else P.copy()
        self.R = R

    def phi(self, X):
        return eval_exprs(self.exprs, X)

    def predict(self, X):
        return self.phi(X) @ self.w

    def step_update(self, x, y):
        f = self.phi(x[None, :])[0]
        yhat = float(f @ self.w)
        err = float(y) - yhat
        s = float(f @ self.P @ f) + self.R
        nll = 0.5 * (np.log(s) + (err * err) / s)
        # Surprise-driven variance inflation (zero extra hyperparams)
        excess = err * err - s
        if excess > 0.0:
            self.P = self.P + (excess / (float(f @ f) + 1.0)) * np.eye(len(self.w))
            s_up = float(f @ self.P @ f) + self.R
        else:
            s_up = s
        K = (self.P @ f) / s_up
        self.w = self.w + K * err
        self.P = self.P - np.outer(K, f @ self.P)
        return err, nll, (excess > 4.0 * s)

class YuanMinimal:
    """Minimalist Yuan: single-step surprise-Kalman + Fixed-Share memory + HSIC-RBF + NIG evidence."""
    def __init__(self, D, max_nodes=6, max_depth=3, slots=6, check_every=6, R=0.01):
        self.D = D; self.max_nodes = max_nodes; self.max_depth = max_depth
        self.slots = slots; self.check_every = check_every; self.R = R
        self.brain = AdaptiveKalmanBrain((('bias',),), R=R)
        self.bank = []            # list of (exprs, w, P)
        self.probs = np.array([1.0])
        self.slot_streak = {}
        self.buf_x = []; self.buf_y = []
        self.surp_hist = []
        self.steps_since_check = 0
        self.cand_evals = 0
        self.stats = {'grow':0,'prune':0,'replace':0,'recall':0,'resets':0,'saves':0}

    def _map_idx(self):
        return int(np.argmax(self.probs))

    def predict(self, X):
        idx = self._map_idx()
        if idx == 0:
            return self.brain.predict(X)
        be, bw, _ = self.bank[idx - 1]
        return eval_exprs(be, X) @ bw

    def param_count(self):
        idx = self._map_idx()
        return len(self.brain.exprs) if idx == 0 else len(self.bank[idx - 1][0])

    def _maybe_save_bank(self, Xb, yb):
        if len(self.brain.exprs) <= 1 or len(yb) < 18: return
        var_y = float(np.var(yb))
        if var_y < 1e-4: return
        pred = self.brain.predict(Xb)
        mse = float(np.mean((pred - yb) ** 2))
        if 1.0 - mse / var_y < 0.78: return
        for be, bw, _ in self.bank:
            bmse = float(np.mean((eval_exprs(be, Xb) @ bw - yb) ** 2))
            if bmse <= 1.25 * mse + 0.002: return
        if len(self.bank) >= self.slots:
            self.bank.pop(0)
            self.probs = np.delete(self.probs, 1)
        self.bank.append((self.brain.exprs, self.brain.w.copy(), self.brain.P.copy()))
        self.probs = np.append(self.probs, 0.02)
        self.probs = self.probs / self.probs.sum()
        self.stats['saves'] += 1

    def _propose_hsic(self, Xb, resid):
        cur = set(self.brain.exprs)
        sc = [hsic_rbf(Xb[:, i], resid) for i in range(self.D)]
        K = min(5, self.D)
        top_v = [int(i) for i in np.argsort(sc)[::-1][:K]]
        pool = []
        for a in top_v:
            for e in (('in', a), ('tanh', ('in', a))):
                if e not in cur: pool.append(e)
        for a in top_v:
            for b in top_v:
                if a <= b:
                    em = canon_mul(('in', a), ('in', b))
                    if em not in cur: pool.append(em)
                    if a < b:
                        for e in (('tanh', em), canon_mul(('tanh', ('in', a)), ('tanh', ('in', b)))):
                            if e not in cur: pool.append(e)
                else:
                    e_sq = canon_mul(('in', a), canon_mul(('in', b), ('in', b)))
                    if e_sq not in cur: pool.append(e_sq)
                if a != b:
                    e_sq2 = canon_mul(('in', b), canon_mul(('in', a), ('in', a)))
                    if e_sq2 not in cur: pool.append(e_sq2)
        for a, b, c in combinations(top_v, 3):
            e3 = canon_mul(canon_mul(('in', a), ('in', b)), ('in', c))
            if e3 not in cur: pool.append(e3)
        for e in self.brain.exprs:
            if e[0] != 'bias' and expr_depth(e) < self.max_depth:
                et = ('tanh', e)
                if et not in cur: pool.append(et)
                for a in top_v:
                    em = canon_mul(e, ('in', a))
                    if em not in cur: pool.append(em)
        # deduplicate preserving order
        seen = set(); uniq = []
        for e in pool:
            if e not in seen: seen.add(e); uniq.append(e)
        return uniq

    def _structure_step(self):
        Xb = np.array(self.buf_x); yb = np.array(self.buf_y)
        g = self.brain.exprs
        ev_cur, w_cur, P_cur = nig_log_evidence(eval_exprs(g, Xb), yb)
        resid = yb - eval_exprs(g, Xb) @ w_cur
        best = ('keep', g, w_cur, P_cur, ev_cur)
        # Prune candidates
        for idx in range(1, len(g)):
            gp = g[:idx] + g[idx+1:]
            ev, w, P = nig_log_evidence(eval_exprs(gp, Xb), yb)
            self.cand_evals += 1
            if ev > best[4]: best = ('prune', gp, w, P, ev)
        # Grow & Replace candidates from unified HSIC top-5
        cands = self._propose_hsic(Xb, resid)
        for ne in cands:
            if len(g) < self.max_nodes:
                gg = g + (ne,)
                ev, w, P = nig_log_evidence(eval_exprs(gg, Xb), yb)
                self.cand_evals += 1
                if ev > best[4]: best = ('grow', gg, w, P, ev)
            if len(g) > 1:
                gr = (('bias',), ne)
                ev, w, P = nig_log_evidence(eval_exprs(gr, Xb), yb)
                self.cand_evals += 1
                if ev > best[4]: best = ('replace', gr, w, P, ev)
        if best[0] != 'keep' and best[4] > ev_cur + 3.0:
            self.stats[best[0]] += 1
            self.brain = AdaptiveKalmanBrain(best[1], best[2], best[3], R=self.R)
            self.probs = np.full(1 + len(self.bank), 0.05 / max(1, len(self.bank)))
            self.probs[0] = 0.95
            self.probs /= self.probs.sum()

    def observe(self, x, y):
        y = float(y)
        if not hasattr(self, 'ema_mse'): self.ema_mse = 0.25
        # 1. Score active brain + all frozen memory slots BEFORE updating
        err0, nll0, _ = self.brain.step_update(x, y)
        slot_nlls = []
        for be, bw, bP in self.bank:
            fm = eval_exprs(be, x[None, :])[0]
            em = y - float(fm @ bw)
            sm = float(fm @ bP @ fm) + self.R
            slot_nlls.append(0.5 * (np.log(sm) + (em * em) / sm))
        # 2. Fixed-Share Bayesian posterior update over {active} U {bank}
        K = len(self.probs)
        prior = 0.95 * self.probs + (0.05 / K)
        nlls = np.array([nll0] + slot_nlls)
        log_p = np.log(np.maximum(prior, 1e-12)) - nlls
        log_p -= log_p.max()
        p_new = np.exp(log_p)
        self.probs = p_new / p_new.sum()
        # 3. 2-step confirmation to adopt a winning memory slot
        top = int(np.argmax(self.probs))
        if top > 0 and self.probs[top] > 0.8:
            self.slot_streak = {top: self.slot_streak.get(top, 0) + 1}
            if self.slot_streak[top] >= 2:
                be, bw, bP = self.bank[top - 1]
                self.brain = AdaptiveKalmanBrain(be, bw, bP, R=self.R)
                self.probs = np.full(1 + len(self.bank), 0.05 / max(1, len(self.bank)))
                self.probs[0] = 0.95; self.probs /= self.probs.sum()
                self.slot_streak = {}
                self.buf_x = [x.copy()]; self.buf_y = [y]
                self.ema_mse = self.R; self.steps_since_check = 0
                self.stats['recall'] += 1
                return
        else:
            self.slot_streak = {}
        # 4. Self-calibrating shift detection -> flush stale buffer (without touching converged weights)
        e2 = err0 * err0
        if len(self.brain.exprs) > 1 and len(self.buf_y) >= 12 and e2 > 8.0 * max(self.ema_mse, self.R):
            self.buf_x = [x.copy()]; self.buf_y = [y]
            self.ema_mse = 0.25; self.steps_since_check = 0
            self.stats['resets'] += 1
            return
        self.ema_mse = 0.85 * self.ema_mse + 0.15 * e2
        self.buf_x.append(x.copy()); self.buf_y.append(y)
        if len(self.buf_x) > 48:
            self.buf_x.pop(0); self.buf_y.pop(0)
        # 5. Periodic structure search & steady-state memory archiving
        self.steps_since_check += 1
        if len(self.buf_y) >= 12 and self.steps_since_check >= self.check_every:
            self.steps_since_check = 0
            Xb = np.array(self.buf_x); yb = np.array(self.buf_y)
            self._maybe_save_bank(Xb, yb)
            var_y = float(np.var(yb))
            cur_mse = float(np.mean((self.brain.predict(Xb) - yb) ** 2))
            if var_y > 1e-4 and (1.0 - cur_mse / var_y < 0.92 or len(self.brain.exprs) > 2):
                self._structure_step()
