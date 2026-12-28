"""Yuan-Minimal v2 —— 只改「换季检测」这一处，其余机制完全不动。

v1 的问题（R5 上暴露）：
    e2 > 8.0 * ema_mse  ->  立刻清空整个历史缓存
    单个极端点（2.5*x1*x6*x12 的三项同时偏大）就会触发，
    R5 只有 5 次真实换季，实测却触发 8.9 次清空，缓存永远攒不够。

v2 的改法：
    1) 单次惊奇 -> 只按权重衰减旧样本（decay），不丢数据；
    2) 连续 streak_needed 次惊奇 -> 才判定为真实换季，做一次硬清空；
    3) 权重低于 floor 的样本被裁掉（保留至少 12 条，保证结构搜索有料）；
    4) NIG 边缘似然改为加权版本（有效样本量 n_eff = sum(w)）。

mode='hard' 时退化为 v1 的行为（8.0*ema、立即清空），用于消融对照。
"""
import numpy as np
from itertools import combinations
from models import eval_exprs, expr_depth, canon_mul
from yuan_minimal import AdaptiveKalmanBrain
from hsic_fast import hsic_rbf_fast


def nig_log_evidence_w(F, y, w, lam=0.05, a0=1.0, b0=0.005):
    """加权 Normal-Inverse-Gamma 边缘似然。w 全为 1 时与 v1 完全一致。"""
    sw = np.sqrt(np.asarray(w, dtype=float))
    Fw = F * sw[:, None]
    yw = y * sw
    p = Fw.shape[1]
    n_eff = float(np.sum(w))
    A = Fw.T @ Fw + lam * np.eye(p)
    Fy = Fw.T @ yw
    wv = np.linalg.solve(A, Fy)
    _, logdet = np.linalg.slogdet(A)
    an = a0 + 0.5 * n_eff
    bn = max(1e-9, b0 + 0.5 * float(yw @ yw - wv @ Fy))
    score = 0.5 * p * np.log(lam) - 0.5 * logdet - an * np.log(bn)
    P = (bn / an) * np.linalg.inv(A)
    return float(score), wv, P


class YuanMinimalV2:
    """单步惊奇卡尔曼 + Fixed-Share 记忆 + HSIC 提议 + 加权 NIG 证据 + 衰减式换季检测。"""

    def __init__(self, D, max_nodes=6, max_depth=3, slots=6, check_every=6, R=0.01,
                 mode='decay', streak_needed=3, decay=0.55, floor=0.12,
                 surprise_mult=6.0, hard_mult=8.0):
        self.D = D; self.max_nodes = max_nodes; self.max_depth = max_depth
        self.slots = slots; self.check_every = check_every; self.R = R
        self.mode = mode; self.streak_needed = streak_needed
        self.decay = decay; self.floor = floor
        self.surprise_mult = surprise_mult; self.hard_mult = hard_mult
        self.brain = AdaptiveKalmanBrain((('bias',),), R=R)
        self.bank = []
        self.probs = np.array([1.0])
        self.slot_streak = {}
        self.buf_x = []; self.buf_y = []; self.buf_w = []
        self.steps_since_check = 0
        self.surp_streak = 0
        self.cand_evals = 0
        self.stats = {'grow': 0, 'prune': 0, 'replace': 0, 'recall': 0,
                      'resets': 0, 'saves': 0, 'decays': 0}

    # ---------- 预测 / 参数 ----------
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

    # ---------- 记忆库 ----------
    def _maybe_save_bank(self, Xb, yb, wb):
        # 与 v1 一致：样本量阈值必须用 len(yb) < 18，不能用加权计数（否则归档时机提前）
        if len(self.brain.exprs) <= 1 or len(yb) < 18:
            return
        m = wb >= 0.5
        if int(np.sum(m)) < 18:
            return
        Xm, ym = Xb[m], yb[m]
        var_y = float(np.var(ym))
        if var_y < 1e-4:
            return
        pred = self.brain.predict(Xm)
        mse = float(np.mean((pred - ym) ** 2))
        if 1.0 - mse / var_y < 0.78:
            return
        for be, bw, _ in self.bank:
            bmse = float(np.mean((eval_exprs(be, Xm) @ bw - ym) ** 2))
            if bmse <= 1.25 * mse + 0.002:
                return
        if len(self.bank) >= self.slots:
            self.bank.pop(0)
            self.probs = np.delete(self.probs, 1)
        self.bank.append((self.brain.exprs, self.brain.w.copy(), self.brain.P.copy()))
        self.probs = np.append(self.probs, 0.02)
        self.probs = self.probs / self.probs.sum()
        self.stats['saves'] += 1

    # ---------- 候选提议（HSIC；子类可覆盖） ----------
    def _propose_hsic(self, Xb, resid):
        cur = set(self.brain.exprs)
        sc = hsic_rbf_fast(Xb, resid)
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
        seen = set(); uniq = []
        for e in pool:
            if e not in seen:
                seen.add(e); uniq.append(e)
        return uniq

    # ---------- 结构搜索（加权 NIG） ----------
    def _structure_step(self):
        Xb = np.array(self.buf_x); yb = np.array(self.buf_y); wb = np.array(self.buf_w)
        g = self.brain.exprs
        Fg = eval_exprs(g, Xb)
        ev_cur, w_cur, P_cur = nig_log_evidence_w(Fg, yb, wb)
        resid = yb - Fg @ w_cur
        best = ('keep', g, w_cur, P_cur, ev_cur)
        for idx in range(1, len(g)):
            gp = g[:idx] + g[idx + 1:]
            ev, w, P = nig_log_evidence_w(eval_exprs(gp, Xb), yb, wb)
            self.cand_evals += 1
            if ev > best[4]: best = ('prune', gp, w, P, ev)
        cands = self._propose_hsic(Xb, resid)
        for ne in cands:
            if len(g) < self.max_nodes:
                gg = g + (ne,)
                ev, w, P = nig_log_evidence_w(eval_exprs(gg, Xb), yb, wb)
                self.cand_evals += 1
                if ev > best[4]: best = ('grow', gg, w, P, ev)
            if len(g) > 1:
                gr = (('bias',), ne)
                ev, w, P = nig_log_evidence_w(eval_exprs(gr, Xb), yb, wb)
                self.cand_evals += 1
                if ev > best[4]: best = ('replace', gr, w, P, ev)
        if best[0] != 'keep' and best[4] > ev_cur + 3.0:
            self.stats[best[0]] += 1
            self.brain = AdaptiveKalmanBrain(best[1], best[2], best[3], R=self.R)
            self.probs = np.full(1 + len(self.bank), 0.05 / max(1, len(self.bank)))
            self.probs[0] = 0.95
            self.probs /= self.probs.sum()

    # ---------- 主循环 ----------
    def observe(self, x, y):
        y = float(y)
        if not hasattr(self, 'ema_mse'):
            self.ema_mse = 0.25
        # 1. 先给当前 brain 与所有记忆槽打分（更新前）
        err0, nll0, _ = self.brain.step_update(x, y)
        slot_nlls = []
        for be, bw, bP in self.bank:
            fm = eval_exprs(be, x[None, :])[0]
            em = y - float(fm @ bw)
            sm = float(fm @ bP @ fm) + self.R
            slot_nlls.append(0.5 * (np.log(sm) + (em * em) / sm))
        # 2. Fixed-Share 后验
        K = len(self.probs)
        prior = 0.95 * self.probs + (0.05 / K)
        nlls = np.array([nll0] + slot_nlls)
        log_p = np.log(np.maximum(prior, 1e-12)) - nlls
        log_p -= log_p.max()
        p_new = np.exp(log_p)
        self.probs = p_new / p_new.sum()
        # 3. 两步确认后召回记忆槽
        top = int(np.argmax(self.probs))
        if top > 0 and self.probs[top] > 0.8:
            self.slot_streak = {top: self.slot_streak.get(top, 0) + 1}
            if self.slot_streak[top] >= 2:
                be, bw, bP = self.bank[top - 1]
                self.brain = AdaptiveKalmanBrain(be, bw, bP, R=self.R)
                self.probs = np.full(1 + len(self.bank), 0.05 / max(1, len(self.bank)))
                self.probs[0] = 0.95; self.probs /= self.probs.sum()
                self.slot_streak = {}
                self.buf_x = [x.copy()]; self.buf_y = [y]; self.buf_w = [1.0]
                self.ema_mse = self.R; self.steps_since_check = 0; self.surp_streak = 0
                self.stats['recall'] += 1
                return
        else:
            self.slot_streak = {}
        # 4. 换季检测 —— 唯一改动的部分
        e2 = err0 * err0
        if self.mode == 'hard':
            thr = self.hard_mult * max(self.ema_mse, self.R)
            if len(self.brain.exprs) > 1 and len(self.buf_y) >= 12 and e2 > thr:
                self.buf_x = [x.copy()]; self.buf_y = [y]; self.buf_w = [1.0]
                self.ema_mse = 0.25; self.steps_since_check = 0
                self.surp_streak = 0
                self.stats['resets'] += 1
                return
            self.ema_mse = 0.85 * self.ema_mse + 0.15 * e2
        else:
            thr = self.surprise_mult * max(self.ema_mse, self.R)
            if len(self.brain.exprs) > 1 and len(self.buf_y) >= 12 and e2 > thr:
                self.surp_streak += 1
                if self.surp_streak >= self.streak_needed:
                    # 连续惊奇 -> 判定真实换季，硬清空一次
                    self.buf_x = [x.copy()]; self.buf_y = [y]; self.buf_w = [1.0]
                    self.ema_mse = 0.25; self.steps_since_check = 0
                    self.surp_streak = 0
                    self.stats['resets'] += 1
                    return
                # 单次惊奇 -> 只衰减权重，不丢数据
                self.buf_w = [w * self.decay for w in self.buf_w]
                self.stats['decays'] += 1
            else:
                self.surp_streak = 0
            self.ema_mse = 0.85 * self.ema_mse + 0.15 * min(e2, 4.0 * thr)
        self.buf_x.append(x.copy()); self.buf_y.append(y); self.buf_w.append(1.0)
        if len(self.buf_x) > 48:
            self.buf_x.pop(0); self.buf_y.pop(0); self.buf_w.pop(0)
        # 裁掉权重过低的陈旧样本（保留 >=12 条）
        if len(self.buf_w) > 12 and min(self.buf_w) < self.floor:
            keep = [i for i, w in enumerate(self.buf_w) if w >= self.floor]
            if len(keep) >= 12:
                self.buf_x = [self.buf_x[i] for i in keep]
                self.buf_y = [self.buf_y[i] for i in keep]
                self.buf_w = [self.buf_w[i] for i in keep]
        # 5. 周期性结构搜索 + 稳态归档
        self.steps_since_check += 1
        if len(self.buf_y) >= 12 and self.steps_since_check >= self.check_every:
            self.steps_since_check = 0
            Xb = np.array(self.buf_x); yb = np.array(self.buf_y); wb = np.array(self.buf_w)
            self._maybe_save_bank(Xb, yb, wb)
            m = wb >= 0.5
            if int(np.sum(m)) >= 12:
                var_y = float(np.var(yb[m]))
                cur_mse = float(np.mean((self.brain.predict(Xb[m]) - yb[m]) ** 2))
                if var_y > 1e-4 and (1.0 - cur_mse / var_y < 0.92 or len(self.brain.exprs) > 2):
                    self._structure_step()
