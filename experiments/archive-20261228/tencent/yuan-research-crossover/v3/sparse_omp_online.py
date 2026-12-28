"""把 SparseOMP-D2 升级到与 Yuan 同等「单步在线」的公平对照组。

原版 SparseOMP-D2+Fast 的劣势（Gemini 自己指出的"公道话"）：
    - 每 12 步批量重估权重（Yuan 是每步卡尔曼）
    - 记忆按批量块打分（Yuan 是逐步跟踪）

本实现只补齐这两点，其余完全保持原样：
    - 同样的全 D2 字典（比 Yuan 的 HSIC 提议大 1209 倍候选空间，更占便宜）
    - 同样的 OMP 结构选择（只是改为按样本权重加权）
    - 新增：每步卡尔曼更新 + 逐步 Fixed-Share 记忆后验

这构成真正对等的比较：字典更大 + 在线性相同。
"""
import numpy as np
from fair_baselines import build_d2_specs, eval_spec_list
from models import SLOTS, RIDGE


def _weighted_ridge(F, y, w, lam=RIDGE):
    sw = np.sqrt(np.asarray(w, dtype=float))
    Fw = F * sw[:, None]
    yw = y * sw
    p = Fw.shape[1]
    return np.linalg.solve(Fw.T @ Fw + lam * np.eye(p), Fw.T @ yw)


class SparseOMPOnline:
    def __init__(self, D, depth=2, memory=True, slots=SLOTS, check_every=6,
                 max_k=5, R=0.01, lam=RIDGE):
        self.D = D
        self.specs = build_d2_specs(D) if depth == 2 else None
        self.memory = memory; self.slots = slots
        self.check_every = check_every; self.max_k = max_k
        self.R = R; self.lam = lam
        self.active = (0,)
        self.w = np.zeros(1); self.P = np.eye(1)
        self.bank = []          # [(active, w, P)]
        self.probs = np.array([1.0])
        self.slot_streak = {}
        self.buf_x = []; self.buf_y = []; self.buf_w = []
        self.steps_since_check = 0
        self.cand_evals = 0

    # ---------- 特征 ----------
    def _F(self, X, active=None):
        act = self.active if active is None else active
        return eval_spec_list([self.specs[i] for i in act], X)

    def predict(self, X):
        return self._F(X) @ self.w

    def param_count(self):
        return len(self.active)

    # ---------- 单步卡尔曼 ----------
    def _kalman_step(self, x, y):
        f = self._F(x[None, :])[0]
        yhat = float(f @ self.w)
        err = float(y) - yhat
        s = float(f @ self.P @ f) + self.R
        nll = 0.5 * (np.log(s) + (err * err) / s)
        excess = err * err - s
        if excess > 0.0:
            self.P = self.P + (excess / (float(f @ f) + 1.0)) * np.eye(len(self.w))
            s = float(f @ self.P @ f) + self.R
        K = (self.P @ f) / s
        self.w = self.w + K * err
        self.P = self.P - np.outer(K, f @ self.P)
        return err, nll

    def _reset_active(self, active, w, P):
        self.active = tuple(active)
        self.w = np.asarray(w, dtype=float).copy()
        self.P = np.asarray(P, dtype=float).copy()

    # ---------- 记忆 ----------
    def _maybe_save_bank(self):
        if len(self.active) <= 1 or len(self.buf_y) < 18:
            return
        Xb = np.array(self.buf_x); yb = np.array(self.buf_y); wb = np.array(self.buf_w)
        m = wb >= 0.5
        if int(np.sum(m)) < 12:
            return
        Xm, ym = Xb[m], yb[m]
        var_y = float(np.var(ym))
        if var_y < 1e-4:
            return
        mse = float(np.mean((self._F(Xm) @ self.w - ym) ** 2))
        if 1.0 - mse / var_y < 0.78:
            return
        for act, bw, _ in self.bank:
            bmse = float(np.mean((self._F(Xm, act) @ bw - ym) ** 2))
            if bmse <= 1.25 * mse + 0.002:
                return
        if len(self.bank) >= self.slots:
            self.bank.pop(0)
            self.probs = np.delete(self.probs, 1)
        self.bank.append((self.active, self.w.copy(), self.P.copy()))
        self.probs = np.append(self.probs, 0.02)
        self.probs /= self.probs.sum()

    # ---------- OMP 结构选择（加权） ----------
    def _omp_select(self):
        Xb = np.array(self.buf_x); yb = np.array(self.buf_y); wb = np.array(self.buf_w)
        m = wb >= 0.5
        if int(np.sum(m)) < 12:
            return
        Xm, ym, wm = Xb[m], yb[m], wb[m]
        F = self._F(Xm, tuple(range(len(self.specs))))
        self.cand_evals += F.shape[1]
        sw = np.sqrt(wm)
        Fw = F * sw[:, None]; yw = ym * sw
        Fc = Fw - Fw.mean(axis=0, keepdims=True)
        fn = np.linalg.norm(Fc, axis=0) + 1e-12
        sel = [0]
        best_sel = tuple(sel)
        best_loss = np.inf
        for _ in range(self.max_k + 1):
            if sel:
                wv = _weighted_ridge(Fw[:, sel], yw, np.ones(len(yw)), self.lam)
                loss = float(np.mean((Fw[:, sel] @ wv - yw) ** 2))
                pen = 0.008 * (len(sel) - 1)
                if loss + pen < best_loss:
                    best_loss = loss + pen
                    best_sel = tuple(sel)
            r = yw - Fw[:, sel] @ _weighted_ridge(Fw[:, sel], yw, np.ones(len(yw)), self.lam)
            rc = r - r.mean(); rn = np.linalg.norm(rc) + 1e-12
            corrs = np.abs((Fc.T @ rc) / (fn * rn))
            for i in sel: corrs[i] = -1.0
            j = int(np.argmax(corrs))
            if corrs[j] <= 0.05: break
            sel = sel + [j]
            self.cand_evals += F.shape[1]
        if best_sel != self.active:
            Fb = self._F(np.array(self.buf_x), best_sel)
            wv = _weighted_ridge(Fb, np.array(self.buf_y), np.array(self.buf_w), self.lam)
            P = np.eye(len(best_sel)) * 0.05
            self._reset_active(best_sel, wv, P)

    # ---------- 主循环 ----------
    def observe(self, x, y):
        y = float(y)
        err0, nll0 = self._kalman_step(x, y)
        slot_nlls = []
        for act, bw, bP in self.bank:
            fm = self._F(x[None, :], act)[0]
            em = y - float(fm @ bw)
            sm = float(fm @ bP @ fm) + self.R
            slot_nlls.append(0.5 * (np.log(sm) + (em * em) / sm))
        K = len(self.probs)
        prior = 0.95 * self.probs + (0.05 / K)
        nlls = np.array([nll0] + slot_nlls)
        log_p = np.log(np.maximum(prior, 1e-12)) - nlls
        log_p -= log_p.max()
        p_new = np.exp(log_p)
        self.probs = p_new / p_new.sum()
        top = int(np.argmax(self.probs))
        if top > 0 and self.probs[top] > 0.8:
            self.slot_streak = {top: self.slot_streak.get(top, 0) + 1}
            if self.slot_streak[top] >= 2:
                act, bw, bP = self.bank[top - 1]
                self._reset_active(act, bw, bP)
                self.probs = np.full(1 + len(self.bank), 0.05 / max(1, len(self.bank)))
                self.probs[0] = 0.95; self.probs /= self.probs.sum()
                self.slot_streak = {}
                self.buf_x = [x.copy()]; self.buf_y = [y]; self.buf_w = [1.0]
                self.steps_since_check = 0
                return
        else:
            self.slot_streak = {}
        self.buf_x.append(x.copy()); self.buf_y.append(y); self.buf_w.append(1.0)
        if len(self.buf_x) > 48:
            self.buf_x.pop(0); self.buf_y.pop(0); self.buf_w.pop(0)
        self.steps_since_check += 1
        if len(self.buf_y) >= 12 and self.steps_since_check >= self.check_every:
            self.steps_since_check = 0
            self._maybe_save_bank()
            self._omp_select()
