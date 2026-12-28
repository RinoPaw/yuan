with open('/home/ubuntu/yuan-dynamics/yuan_dyn.py') as f:
    src = f.read()

old_init = "def __init__(self, D, temporal=True, max_nodes=8, max_depth=3, slots=6, check_every=6):"
new_init = "def __init__(self, D, temporal=True, max_nodes=8, max_depth=3, slots=6, check_every=6, cold_start_linear=False):"
assert old_init in src
src = src.replace(old_init, new_init, 1)

old_stats = "self.stats = {'grow':0,'prune':0,'refine':0,'replace':0,'recall':0,'resets':0,'saves':0}"
new_stats = """self.cold_start_linear = cold_start_linear
        self.stats = {'grow':0,'prune':0,'refine':0,'replace':0,'recall':0,'resets':0,'saves':0}
        if cold_start_linear:
            p_lin = 1 + (3 * D if temporal else D)
            self._lin_w = np.zeros(p_lin, dtype=float)
            self._lin_P = np.eye(p_lin, dtype=float)
            self._lin_s2 = 0.20
            self._lin_n = 0"""
assert old_stats in src
src = src.replace(old_stats, new_stats, 1)

old_pred = """    def predict(self, X, dX, mX):
        idx = self._map_idx()
        if idx == 0: return self.brain.predict(X, dX, mX)
        be, bw, _, _ = self.bank[idx - 1]
        return eval_exprs(be, X, dX, mX) @ bw"""
new_pred = """    def _lin_phi(self, X, dX, mX):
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
        return mu"""
assert old_pred in src
src = src.replace(old_pred, new_pred, 1)

old_obs = "        y = float(y)\n        err0, nll0, z0 = self.brain.step_update(x, dx, mx, y)"
new_obs = """        y = float(y)
        if self.cold_start_linear and len(self.brain.exprs) <= 1 and len(self.bank) == 0:
            self._lin_update(x, dx, mx, y)
        err0, nll0, z0 = self.brain.step_update(x, dx, mx, y)"""
assert old_obs in src
src = src.replace(old_obs, new_obs, 1)

with open('/home/ubuntu/yuan-dynamics/yuan_dyn.py', 'w') as f:
    f.write(src)
print('PATCH2_OK')
