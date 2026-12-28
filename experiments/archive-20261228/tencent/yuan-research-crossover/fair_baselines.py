import numpy as np
from itertools import combinations
from models import B, W, SLOTS, RIDGE, ridge_fit
from models_v2 import cv2_ridge_loss

def build_d1_specs(D):
    specs = [('bias',)] + [('in', i) for i in range(D)] + [('tanh', i) for i in range(D)]
    for i in range(D):
        for j in range(i, D):
            specs.append(('mul2', i, j))
    return specs

def build_d2_specs(D):
    specs = build_d1_specs(D)
    for a, b, c in combinations(range(D), 3): specs.append(('mul3', a, b, c))
    for a in range(D):
        for b in range(D):
            if a != b: specs.append(('xsq', a, b))
    for a, b in combinations(range(D), 2):
        specs.append(('th_mul', a, b)); specs.append(('th_th', a, b))
    return specs

def eval_spec_list(specs, X):
    N = X.shape[0]; T = np.tanh(3.0 * X); X2 = X * X; cols = []
    for sp in specs:
        op = sp[0]
        if op == 'bias': cols.append(np.ones(N))
        elif op == 'in': cols.append(X[:, sp[1]])
        elif op == 'tanh': cols.append(T[:, sp[1]])
        elif op == 'mul2': cols.append(X[:, sp[1]] * X[:, sp[2]])
        elif op == 'mul3': cols.append(X[:, sp[1]] * X[:, sp[2]] * X[:, sp[3]])
        elif op == 'xsq': cols.append(X[:, sp[1]] * X2[:, sp[2]])
        elif op == 'th_mul': cols.append(np.tanh(3.0 * X[:, sp[1]] * X[:, sp[2]]))
        elif op == 'th_th': cols.append(T[:, sp[1]] * T[:, sp[2]])
    return np.column_stack(cols)

class SparseOMPFast:
    def __init__(self, D, depth=1, memory=True, fast_adapt=True, max_k=5, pen=0.008):
        self.D = D; self.depth = depth; self.memory = memory
        self.fast_adapt = fast_adapt; self.max_k = max_k; self.pen = pen
        self.specs = build_d1_specs(D) if depth == 1 else build_d2_specs(D)
        self.active = (0,); self.w = np.array([0.0])
        self.past = []; self.new = []; self.bank = []
        self.cand_evals = 0; self.fast_hits = 0
    def predict(self, X):
        return eval_spec_list([self.specs[i] for i in self.active], X) @ self.w
    def param_count(self): return len(self.active)
    def _omp_path(self, Fp, yp):
        sel = [0]; path = [(tuple(sel), ridge_fit(Fp[:, sel], yp))]
        n_feat = Fp.shape[1]; Fc = Fp - Fp.mean(axis=0, keepdims=True)
        fn = np.linalg.norm(Fc, axis=0) + 1e-12
        for _ in range(self.max_k):
            r = yp - Fp[:, sel] @ path[-1][1]
            rc = r - r.mean(); rn = np.linalg.norm(rc) + 1e-12
            corrs = np.abs((Fc.T @ rc) / (fn * rn))
            for idx in sel: corrs[idx] = -1.0
            best_j = int(np.argmax(corrs))
            if corrs[best_j] <= 0.05: break
            sel = sel + [best_j]
            path.append((tuple(sel), ridge_fit(Fp[:, sel], yp)))
            self.cand_evals += n_feat
        return path

    def observe(self, x, y):
        self.new.append((x.copy(), float(y)))
        if len(self.new) < B: return
        Xn = np.array([p[0] for p in self.new]); yn = np.array([p[1] for p in self.new])
        def sc(act, w):
            Fn = eval_spec_list([self.specs[i] for i in act], Xn)
            l = float(np.mean((Fn @ w - yn) ** 2))
            return l + self.pen * (len(act) - 1), l
        cur_c, cur_l = sc(self.active, self.w)
        cands = [('keep', self.active, self.w, cur_c, cur_l)]
        if self.past:
            Xp = np.array([p[0] for p in self.past]); yp = np.array([p[1] for p in self.past])
            Fp = eval_spec_list(self.specs, Xp)
            for act, w_omp in self._omp_path(Fp, yp):
                c, l = sc(act, w_omp); cands.append(('omp', act, w_omp, c, l))
        for ba, bw in self.bank:
            c, l = sc(ba, bw); cands.append(('recall', ba, bw, c, l))
        if self.fast_adapt:
            seen = set()
            for g in [self.active] + [ba for ba, _ in self.bank]:
                if len(g) <= 1 or g in seen: continue
                seen.add(g)
                Fn = eval_spec_list([self.specs[i] for i in g], Xn)
                cv_l, w_fast = cv2_ridge_loss(Fn, yn)
                if cv_l < 0.08:
                    cands.append(('fast_adapt', g, w_fast, cv_l + self.pen * (len(g) - 1), cv_l))
        best = min(cands, key=lambda it: it[3])
        if best[3] + 0.002 >= cur_c: best = cands[0]
        if self.memory and cur_l < 0.045:
            rls = [c[4] for c in cands if c[0] == 'recall']
            if all(rl > 1.25 * cur_l + 0.002 for rl in rls):
                self.bank = (self.bank + [(self.active, self.w.copy())])[-SLOTS:]
        op, ch_a, ch_w = best[0], best[1], best[2]
        if op == 'fast_adapt':
            self.fast_hits += 1; self.past = list(self.new); self.new = []
            self.active, self.w = ch_a, ch_w.copy()
        else:
            self.past = (self.past + self.new)[-W:]; self.new = []
            if op == 'recall': self.active, self.w = ch_a, ch_w.copy()
            else:
                Xp = np.array([p[0] for p in self.past]); yp = np.array([p[1] for p in self.past])
                self.active = ch_a
                self.w = ridge_fit(eval_spec_list([self.specs[i] for i in ch_a], Xp), yp)
