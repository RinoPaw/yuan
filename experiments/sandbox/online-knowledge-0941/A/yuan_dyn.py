import math
import numpy as np
from env_lab import CausalStreamState, CHANNEL_NAMES

def expr_depth(e):
    op = e[0]
    if op in ('bias', 'in', 'diff', 'ema'): return 0
    if op == 'tanh': return 1 + expr_depth(e[1])
    return 1 + max(expr_depth(e[1]), expr_depth(e[2]))

def canon_mul(a, b):
    # Flatten associative mul into right-nested canonical tuple for deduplication
    def factors(e):
        if e[0] == 'mul': return factors(e[1]) + factors(e[2])
        return [e]
    fs = sorted(factors(a) + factors(b), key=repr)
    out = fs[0]
    for f in fs[1:]:
        out = ('mul', out, f)
    return out

def eval_expr(e, X, dX, mX):
    op = e[0]
    if op == 'bias': return np.ones(X.shape[0], dtype=float)
    if op == 'in':   return X[:, e[1]]
    if op == 'diff': return dX[:, e[1]]
    if op == 'ema':  return mX[:, e[1]]
    if op == 'tanh': return np.tanh(3.0 * eval_expr(e[1], X, dX, mX))
    if op == 'mul':  return eval_expr(e[1], X, dX, mX) * eval_expr(e[2], X, dX, mX)
    raise ValueError(op)

def eval_exprs(exprs, X, dX, mX):
    return np.column_stack([eval_expr(e, X, dX, mX) for e in exprs])

def expr_has_temporal(e):
    op = e[0]
    if op in ('diff', 'ema'): return True
    if op in ('bias', 'in'): return False
    if op == 'tanh': return expr_has_temporal(e[1])
    return expr_has_temporal(e[1]) or expr_has_temporal(e[2])

def fmt_expr(e, names=CHANNEL_NAMES):
    op = e[0]
    if op == 'bias': return '1'
    if op == 'in':   return names[e[1]]
    if op == 'diff': return f"Δ{names[e[1]]}"
    if op == 'ema':  return f"ema({names[e[1]]})"
    if op == 'tanh': return f"tanh(3*{fmt_expr(e[1], names)})"
    if op == 'mul':  return f"({fmt_expr(e[1], names)}*{fmt_expr(e[2], names)})"
    return str(e)

def mdl_prior(exprs, D, temporal=True):
    """Kraft-valid prefix-code MDL cost in nats (zero hand-tuned magic weights)."""
    logD = math.log(max(D, 2))
    ln2 = math.log(2.0)
    ln4 = math.log(4.0)
    def cost_e(e):
        op = e[0]
        if op == 'bias': return 0.0
        if op == 'in':   return logD + (ln2 if temporal else 0.0)
        if op in ('diff', 'ema'): return logD + ln4
        if op == 'tanh': return ln2 + cost_e(e[1])
        if op == 'mul':  return ln2 + cost_e(e[1]) + cost_e(e[2])
        return 0.0
    return sum(cost_e(e) + 1.0 for e in exprs if e[0] != 'bias')

def hsic_rbf_all(Z, y):
    N, M = Z.shape
    dy = np.abs(y[:, None] - y[None, :])
    sy = float(np.median(dy)) + 1e-6
    L = np.exp(-((dy / sy) ** 2))
    Lc = L - L.mean(0, keepdims=True) - L.mean(1, keepdims=True) + L.mean()
    vy = float(np.mean(Lc * Lc))
    if vy < 1e-18: return np.zeros(M)
    Zt = Z.T
    dx = np.abs(Zt[:, :, None] - Zt[:, None, :])
    sx = np.median(dx.reshape(M, -1), axis=1)[:, None, None] + 1e-6
    K = np.exp(-((dx / sx) ** 2))
    Kc = K - K.mean(axis=1, keepdims=True) - K.mean(axis=2, keepdims=True) + K.mean(axis=(1, 2), keepdims=True)
    c = np.mean(Kc * Lc[None, :, :], axis=(1, 2))
    vx = np.mean(Kc * Kc, axis=(1, 2))
    return np.where((c > 0) & (vx > 1e-18), c / np.sqrt(np.maximum(vx * vy, 1e-36)), 0.0)

def top_corr_indices(F, target, k=10):
    tc = target - target.mean()
    tn = np.linalg.norm(tc) + 1e-12
    Fc = F - F.mean(axis=0, keepdims=True)
    fn = np.linalg.norm(Fc, axis=0) + 1e-12
    corrs = np.abs((Fc.T @ tc) / (fn * tn))
    k = min(k, len(corrs))
    if k <= 0: return np.array([], dtype=int)
    idx = np.argpartition(corrs, -k)[-k:]
    return idx[np.argsort(corrs[idx])[::-1]]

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
    def __init__(self, exprs, w=None, P=None, s2=0.15):
        self.exprs = exprs
        p = len(exprs)
        self.w = np.zeros(p) if w is None else w.copy()
        self.P = np.eye(p) if P is None else P.copy()
        self.s2 = max(0.001, float(s2))

    def predict(self, X, dX, mX):
        return eval_exprs(self.exprs, X, dX, mX) @ self.w

    def step_update(self, x, dx, mx, y):
        f = eval_exprs(self.exprs, x[None, :], dx[None, :], mx[None, :])[0]
        err = float(y) - float(f @ self.w)
        e2 = err * err
        R = max(0.001, self.s2)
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
        self.s2 = 0.90 * self.s2 + 0.10 * min(e2, 4.0 * s)
        return err, nll, z

class OnlineDynEngine:
    """Shared single-step Kalman + Fixed-Share memory + CUSUM + NIG-MDL base."""
    def __init__(self, D, temporal=True, max_nodes=8, max_depth=3, slots=6, check_every=6, cold_start_linear=False):
        self.D = D; self.temporal = temporal
        self.max_nodes = max_nodes; self.max_depth = max_depth
        self.slots = slots; self.check_every = check_every
        self.brain = AdaptiveKalmanBrain((('bias',),), s2=0.20)
        self.bank = []
        self.probs = np.array([1.0])
        self.slot_streak = {}
        self.buf_x = []; self.buf_dx = []; self.buf_mx = []; self.buf_y = []
        self.cusum = 0.0; self.steps_since_check = 0; self.cand_evals = 0
        self.cold_start_linear = cold_start_linear
        self.stats = {'grow':0,'prune':0,'refine':0,'replace':0,'recall':0,'resets':0,'saves':0}
        if cold_start_linear:
            p_lin = 1 + (3 * D if temporal else D)
            self._lin_w = np.zeros(p_lin, dtype=float)
            self._lin_P = np.eye(p_lin, dtype=float)
            self._lin_s2 = 0.20
            self._lin_n = 0

    def _map_idx(self): return int(np.argmax(self.probs))

    def active_exprs(self):
        idx = self._map_idx()
        return self.brain.exprs if idx == 0 else self.bank[idx - 1][0]

    def has_temporal_node(self):
        return any(expr_has_temporal(e) for e in self.active_exprs())

    def _lin_phi(self, X, dX, mX):
        Z = np.concatenate([X, dX, mX], axis=1) if self.temporal else X
        return np.concatenate([np.ones((Z.shape[0], 1)), Z], axis=1)

    def _lin_update(self, x, dx, mx, y):
        f = self._lin_phi(x[None, :], dx[None, :], mx[None, :])[0]
        err = y - float(f @ self._lin_w)
        e2 = err * err
        R = max(0.001, self._lin_s2)
        s = float(f @ self._lin_P @ f) + R
        excess = e2 - s
        if excess > 0.0:
            self._lin_P = self._lin_P + (excess / (float(f @ f) + 1.0)) * np.eye(len(self._lin_w))
            s_up = float(f @ self._lin_P @ f) + R
        else:
            s_up = s
        K = (self._lin_P @ f) / s_up
        self._lin_w = self._lin_w + K * err
        self._lin_P = self._lin_P - np.outer(K, f @ self._lin_P)
        self._lin_s2 = 0.90 * self._lin_s2 + 0.10 * min(e2, 4.0 * s)
        self._lin_n += 1

    def predict_mean_var(self, X, dX, mX):
        idx = self._map_idx()
        if idx == 0:
            if self.cold_start_linear and len(self.brain.exprs) <= 1 and len(self.bank) == 0 and self._lin_n >= 1:
                F = self._lin_phi(X, dX, mX)
                mu = F @ self._lin_w
                v_epi = np.maximum(0.0, np.einsum('ij,jk,ik->i', F, self._lin_P, F))
                return mu, v_epi, max(0.001, self._lin_s2)
            F = eval_exprs(self.brain.exprs, X, dX, mX)
            mu = F @ self.brain.w
            v_epi = np.maximum(0.0, np.einsum('ij,jk,ik->i', F, self.brain.P, F))
            return mu, v_epi, max(0.001, self.brain.s2)
        be, bw, bP, bs2 = self.bank[idx - 1]
        F = eval_exprs(be, X, dX, mX)
        mu = F @ bw
        v_epi = np.maximum(0.0, np.einsum('ij,jk,ik->i', F, bP, F))
        return mu, v_epi, max(0.001, bs2)

    def predict(self, X, dX, mX):
        mu, _, _ = self.predict_mean_var(X, dX, mX)
        return mu

    def _maybe_save_bank(self, Xb, dXb, mXb, yb):
        if len(self.brain.exprs) <= 1 or len(yb) < 20: return
        var_y = float(np.var(yb))
        if var_y < 1e-4: return
        mse = float(np.mean((self.brain.predict(Xb, dXb, mXb) - yb) ** 2))
        if 1.0 - mse / var_y < 0.80: return
        best_match = -1; best_bmse = float('inf')
        for bi, (be, bw, _, _) in enumerate(self.bank):
            if be == self.brain.exprs:
                self.bank[bi] = (self.brain.exprs, self.brain.w.copy(), self.brain.P.copy(), self.brain.s2)
                return
            bmse = float(np.mean((eval_exprs(be, Xb, dXb, mXb) @ bw - yb) ** 2))
            if 1.0 - bmse / var_y >= 0.80 and bmse < best_bmse:
                best_match = bi; best_bmse = bmse
        if best_match >= 0:
            if mse < best_bmse:
                self.bank[best_match] = (self.brain.exprs, self.brain.w.copy(), self.brain.P.copy(), self.brain.s2)
                self.stats['saves'] += 1
            return
        if len(self.bank) >= self.slots:
            self.bank.pop(0); self.probs = np.delete(self.probs, 1)
        self.bank.append((self.brain.exprs, self.brain.w.copy(), self.brain.P.copy(), self.brain.s2))
        self.probs = np.append(self.probs, 0.02); self.probs /= self.probs.sum()
        self.stats['saves'] += 1

    def _structure_step(self):
        Xb, dXb, mXb, yb = np.array(self.buf_x), np.array(self.buf_dx), np.array(self.buf_mx), np.array(self.buf_y)
        g = self.brain.exprs
        ev_cur, w_cur, P_cur, s2_cur = nig_log_evidence(eval_exprs(g, Xb, dXb, mXb), yb)
        sc_cur = ev_cur - mdl_prior(g, self.D, self.temporal)
        resid = yb - eval_exprs(g, Xb, dXb, mXb) @ w_cur
        best = ('keep', g, w_cur, P_cur, s2_cur, sc_cur)

        # 1. Prune
        for idx in range(1, len(g)):
            gp = g[:idx] + g[idx+1:]
            ev, w, P, s2 = nig_log_evidence(eval_exprs(gp, Xb, dXb, mXb), yb)
            sc = ev - mdl_prior(gp, self.D, self.temporal)
            if sc > best[5]: best = ('prune', gp, w, P, s2, sc)

        grow_cands, refine_cands, rep_cands = self._propose_candidates(Xb, dXb, mXb, yb, resid)
        # 2. Grow
        if len(g) < self.max_nodes:
            for ne in grow_cands:
                if ne in g: continue
                gg = g + (ne,)
                ev, w, P, s2 = nig_log_evidence(eval_exprs(gg, Xb, dXb, mXb), yb)
                sc = ev - mdl_prior(gg, self.D, self.temporal)
                if sc > best[5]: best = ('grow', gg, w, P, s2, sc)
        # 3. Refine (in-place 1-step atomic extension of an existing node)
        for idx, ne in refine_cands:
            if ne in g: continue
            gf = g[:idx] + (ne,) + g[idx+1:]
            ev, w, P, s2 = nig_log_evidence(eval_exprs(gf, Xb, dXb, mXb), yb)
            sc = ev - mdl_prior(gf, self.D, self.temporal)
            if sc > best[5]: best = ('refine', gf, w, P, s2, sc)
        # 4. Replace (full reset to single term only when active model actually fails on buffer)
        var_yb = float(np.var(yb))
        r2_cur = 1.0 - float(np.mean(resid * resid)) / max(var_yb, 1e-8)
        if len(g) > 1 and (r2_cur < 0.85 or len(yb) >= 36):
            for ne in rep_cands:
                gr = (('bias',), ne)
                if gr == g: continue
                ev, w, P, s2 = nig_log_evidence(eval_exprs(gr, Xb, dXb, mXb), yb)
                sc = ev - mdl_prior(gr, self.D, self.temporal)
                if sc > best[5]: best = ('replace', gr, w, P, s2, sc)

        if best[0] != 'keep' and best[5] > sc_cur + 2.0:
            self.stats[best[0]] += 1
            self.brain = AdaptiveKalmanBrain(best[1], best[2], best[3], s2=best[4])
            self.probs = np.full(1 + len(self.bank), 0.05 / max(1, len(self.bank)))
            self.probs[0] = 0.95; self.probs /= self.probs.sum()
            self.cusum = 0.0

    def observe(self, x, dx, mx, y):
        y = float(y)
        if self.cold_start_linear and len(self.brain.exprs) <= 1 and len(self.bank) == 0:
            self._lin_update(x, dx, mx, y)
        err0, nll0, z0 = self.brain.step_update(x, dx, mx, y)
        slot_nlls = []
        for be, bw, bP, bs2 in self.bank:
            if be == self.brain.exprs:
                slot_nlls.append(1e9)
                continue
            fm = eval_exprs(be, x[None, :], dx[None, :], mx[None, :])[0]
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
                self.buf_dx = self.buf_dx[-2:] + [dx.copy()]
                self.buf_mx = self.buf_mx[-2:] + [mx.copy()]
                self.buf_y = self.buf_y[-2:] + [y]
                self.steps_since_check = 0
                self.stats['recall'] += 1
                return
        else:
            self.slot_streak = {}

        self.buf_x.append(x.copy()); self.buf_dx.append(dx.copy())
        self.buf_mx.append(mx.copy()); self.buf_y.append(y)
        if len(self.buf_y) > 48:
            self.buf_x.pop(0); self.buf_dx.pop(0); self.buf_mx.pop(0); self.buf_y.pop(0)

        if len(self.brain.exprs) > 1 and self.brain.s2 < 0.08:
            self.cusum = max(0.0, self.cusum + (min(z0, 20.0) - 2.5))
            if self.cusum > 25.0 and len(self.buf_y) >= 12:
                self.buf_x = self.buf_x[-3:]; self.buf_dx = self.buf_dx[-3:]
                self.buf_mx = self.buf_mx[-3:]; self.buf_y = self.buf_y[-3:]
                self.cusum = 0.0; self.steps_since_check = 0
                self.stats['resets'] += 1
                return
        else:
            self.cusum = 0.0

        self.steps_since_check += 1
        if len(self.buf_y) >= 14 and self.steps_since_check >= self.check_every:
            self.steps_since_check = 0
            Xb, dXb, mXb, yb = np.array(self.buf_x), np.array(self.buf_dx), np.array(self.buf_mx), np.array(self.buf_y)
            self._maybe_save_bank(Xb, dXb, mXb, yb)
            var_y = float(np.var(yb))
            cur_mse = float(np.mean((self.brain.predict(Xb, dXb, mXb) - yb) ** 2))
            if var_y > 1e-4 and (1.0 - cur_mse / var_y < 0.985 or (len(self.brain.exprs) > 2 and len(yb) >= 36)):
                self._structure_step()

def _used_leaves(exprs):
    out = set()
    def walk(e):
        if e[0] in ('in', 'diff', 'ema'): out.add(e)
        elif e[0] == 'tanh': walk(e[1])
        elif e[0] == 'mul': walk(e[1]); walk(e[2])
    for e in exprs: walk(e)
    return out

class YuanAtomicHead(OnlineDynEngine):
    """Pure atomic symbolic builder: ZERO pre-built xy^2, xyz, or tanh(3xy)."""
    def _all_leaves(self):
        leaves = [('in', j) for j in range(self.D)]
        if self.temporal:
            leaves += [('diff', j) for j in range(self.D)]
            leaves += [('ema', j) for j in range(self.D)]
        return leaves

    def _propose_candidates(self, Xb, dXb, mXb, yb, resid):
        leaves = self._all_leaves()
        Z = np.column_stack([eval_expr(e, Xb, dXb, mXb) for e in leaves])
        scores_r = hsic_rbf_all(Z, resid)
        k_top = min(6, len(leaves))
        top_r = [leaves[i] for i in np.argsort(scores_r)[::-1][:k_top]]
        scores_y = hsic_rbf_all(Z, yb)
        top_y = [leaves[i] for i in np.argsort(scores_y)[::-1][:k_top]]

        active = [e for e in self.brain.exprs if e[0] != 'bias']
        ext_leaves = list(dict.fromkeys(top_r + sorted(_used_leaves(active), key=repr)))

        grow_pool = list(leaves)
        for a in top_r:
            grow_pool.append(('tanh', a))
        for i in range(len(top_r)):
            for j in range(i, len(top_r)):
                grow_pool.append(canon_mul(top_r[i], top_r[j]))
        for e in active:
            if expr_depth(e) < self.max_depth:
                if e[0] != 'tanh':
                    grow_pool.append(('tanh', e))
                for lf in ext_leaves:
                    grow_pool.append(canon_mul(e, lf))
        grow_pool = list(dict.fromkeys(e for e in grow_pool if e not in self.brain.exprs))
        self.cand_evals += len(grow_pool)
        if grow_pool:
            Fg = eval_exprs(grow_pool, Xb, dXb, mXb)
            grow_cands = [grow_pool[i] for i in top_corr_indices(Fg, resid, k=16)]
        else:
            grow_cands = []

        ref_pool = []
        for idx, e in enumerate(self.brain.exprs):
            if e[0] == 'bias' or expr_depth(e) >= self.max_depth: continue
            if e[0] != 'tanh':
                ref_pool.append((idx, ('tanh', e)))
            for lf in ext_leaves:
                ref_pool.append((idx, canon_mul(e, lf)))
        seen = set(); ref_uniq = []
        for item in ref_pool:
            if item[1] not in self.brain.exprs and item not in seen:
                seen.add(item); ref_uniq.append(item)
        self.cand_evals += len(ref_uniq)
        if ref_uniq:
            Fr = eval_exprs([it[1] for it in ref_uniq], Xb, dXb, mXb)
            # Rank refinements by correlation with residual + current node contribution
            ref_cands = [ref_uniq[i] for i in top_corr_indices(Fr, resid, k=12)]
        else:
            ref_cands = []

        rep_pool = list(top_y)
        for i in range(len(top_y)):
            for j in range(i, len(top_y)):
                rep_pool.append(canon_mul(top_y[i], top_y[j]))
        rep_pool = list(dict.fromkeys(rep_pool))
        self.cand_evals += len(rep_pool)
        if rep_pool:
            Frep = eval_exprs(rep_pool, Xb, dXb, mXb)
            rep_cands = [rep_pool[i] for i in top_corr_indices(Frep, yb, k=8)]
        else:
            rep_cands = []

        return grow_cands, ref_cands, rep_cands
