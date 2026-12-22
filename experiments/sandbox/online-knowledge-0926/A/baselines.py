import math
import numpy as np
from yuan_dyn import (
    OnlineDynEngine, AdaptiveKalmanBrain, canon_mul,
    eval_exprs, top_corr_indices, expr_has_temporal
)

def _concat_feats(X, dX, mX, temporal=True):
    if temporal:
        return np.concatenate([X, dX, mX], axis=1)
    return X

class RLSLinearHead:
    """Strong linear temporal baseline: Adaptive Kalman / RLS over all 3D+1 linear terms."""
    def __init__(self, D, temporal=True):
        self.D = D; self.temporal = temporal
        p = 1 + (3 * D if temporal else D)
        self.w = np.zeros(p, dtype=float)
        self.P = np.eye(p, dtype=float)
        self.s2 = 0.20
        self.cand_evals = 0

    def _phi(self, X, dX, mX):
        Z = _concat_feats(X, dX, mX, self.temporal)
        return np.concatenate([np.ones((Z.shape[0], 1)), Z], axis=1)

    def predict_mean_var(self, X, dX, mX):
        F = self._phi(X, dX, mX)
        mu = F @ self.w
        v_epi = np.maximum(0.0, np.einsum('ij,jk,ik->i', F, self.P, F))
        return mu, v_epi, max(0.001, self.s2)

    def predict(self, X, dX, mX):
        return self._phi(X, dX, mX) @ self.w

    def observe(self, x, dx, mx, y):
        f = self._phi(x[None, :], dx[None, :], mx[None, :])[0]
        err = float(y) - float(f @ self.w)
        e2 = err * err
        R = max(0.001, self.s2)
        s = float(f @ self.P @ f) + R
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

    def active_exprs(self): return (('bias',),)
    def has_temporal_node(self): return self.temporal

class Poly2DictHead(OnlineDynEngine):
    """SINDy-MPC style fixed 2nd-order polynomial dictionary over [in, diff, ema] (495 terms)."""
    def __init__(self, D, temporal=True, **kw):
        super().__init__(D, temporal=temporal, **kw)
        leaves = [('in', j) for j in range(D)]
        if temporal:
            leaves += [('diff', j) for j in range(D)] + [('ema', j) for j in range(D)]
        pool = list(leaves)
        for i in range(len(leaves)):
            for j in range(i, len(leaves)):
                pool.append(canon_mul(leaves[i], leaves[j]))
        self.dict_pool = list(dict.fromkeys(pool))

    def _propose_candidates(self, Xb, dXb, mXb, yb, resid):
        self.cand_evals += len(self.dict_pool)
        Fd = eval_exprs(self.dict_pool, Xb, dXb, mXb)
        grow = [self.dict_pool[i] for i in top_corr_indices(Fd, resid, k=16) if self.dict_pool[i] not in self.brain.exprs]
        rep = [self.dict_pool[i] for i in top_corr_indices(Fd, yb, k=8)]
        return grow, [], rep

class OnlineMLPHead:
    """Lightweight online 1-hidden-layer MLP (3D -> 24 tanh -> 1) with Adam + 48-step replay."""
    def __init__(self, D, temporal=True, hidden=24, lr=0.015, wd=1e-3, seed=0):
        self.D = D; self.temporal = temporal
        in_dim = 3 * D if temporal else D
        rng = np.random.default_rng(seed)
        self.W1 = rng.normal(0.0, 1.0 / math.sqrt(in_dim), (in_dim, hidden))
        self.b1 = np.zeros(hidden)
        self.W2 = rng.normal(0.0, 1.0 / math.sqrt(hidden), (hidden, 1))
        self.b2 = np.zeros(1)
        self.lr = lr; self.wd = wd; self.t = 0
        self.m = [np.zeros_like(p) for p in self._params()]
        self.v = [np.zeros_like(p) for p in self._params()]
        self.buf_z = []; self.buf_y = []
        self.cand_evals = 0

    def _params(self): return [self.W1, self.b1, self.W2, self.b2]

    def predict(self, X, dX, mX):
        Z = _concat_feats(X, dX, mX, self.temporal)
        h = np.tanh(Z @ self.W1 + self.b1)
        return (h @ self.W2 + self.b2)[:, 0]

    def observe(self, x, dx, mx, y):
        z = _concat_feats(x[None, :], dx[None, :], mx[None, :], self.temporal)[0]
        self.buf_z.append(z); self.buf_y.append(float(y))
        if len(self.buf_y) > 48:
            self.buf_z.pop(0); self.buf_y.pop(0)
        Zb = np.array(self.buf_z); yb = np.array(self.buf_y)[:, None]
        n = len(yb)
        steps = 6 if n >= 8 else 2
        for _ in range(steps):
            h = np.tanh(Zb @ self.W1 + self.b1)
            pred = h @ self.W2 + self.b2
            diff = (pred - yb) * (2.0 / n)
            gW2 = h.T @ diff + self.wd * self.W2
            gb2 = diff.sum(axis=0)
            dh = (diff @ self.W2.T) * (1.0 - h * h)
            gW1 = Zb.T @ dh + self.wd * self.W1
            gb1 = dh.sum(axis=0)
            self.t += 1
            grads = [gW1, gb1, gW2, gb2]
            params = self._params()
            b1_c = 1.0 - 0.9 ** self.t
            b2_c = 1.0 - 0.999 ** self.t
            for i in range(4):
                self.m[i] = 0.9 * self.m[i] + 0.1 * grads[i]
                self.v[i] = 0.999 * self.v[i] + 0.001 * (grads[i] * grads[i])
                mhat = self.m[i] / b1_c
                vhat = self.v[i] / b2_c
                params[i] -= self.lr * mhat / (np.sqrt(vhat) + 1e-8)

    def active_exprs(self): return (('bias',),)
    def has_temporal_node(self): return self.temporal

class DualHeadAgent:
    """Coupled displacement + energy-cost online dynamics predictor."""
    def __init__(self, disp_head, cost_head, eps=0.10):
        self.disp = disp_head
        self.cost = cost_head
        self.eps = eps

    def predict_both(self, X, dX, mX):
        return self.disp.predict(X, dX, mX), self.cost.predict(X, dX, mX)

    def choose(self, X, dX, mX, rng, lam_e=1.0):
        pd, pc = self.predict_both(X, dX, mX)
        util = pd - lam_e * pc
        greedy_idx = int(np.argmax(util))
        if rng.random() < self.eps:
            chosen = int(rng.integers(0, X.shape[0]))
        else:
            chosen = greedy_idx
        return chosen, greedy_idx

    def observe(self, x, dx, mx, y_disp, y_cost):
        self.disp.observe(x, dx, mx, y_disp)
        self.cost.observe(x, dx, mx, y_cost)
