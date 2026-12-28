"""C 项诊断：为什么我测到行为分歧 67~92%，而用户报告 0~25%。

检查点：
  1) 个体是否真的"对所有果子打固定分"（分数在 4 个果子间的离散度）
  2) 个体是否"对谁都一样"（不同个体间分数的离散度）
  3) 换季中期 vs 末期、是否含随机探索，分别什么结果
  4) 若把预测器替换成常数 0（下界对照），行为分歧率是多少
"""
import numpy as np

NOISE = 0.035
EXPLORE = 0.15


def build(D, N, tick_rule='mix', seed_base=7000, ticks=180, switch=90):
    from yuan_minimal_v2 import YuanMinimalV2
    rng = np.random.default_rng(seed_base + D * 1000 + N)
    agents = [YuanMinimalV2(D) for _ in range(N)]
    for i, a in enumerate(agents):
        a.steps_since_check = i % a.check_every

    for t in range(ticks):
        X = rng.uniform(-1.0, 1.0, (N, 4, D))
        nois = rng.normal(0.0, NOISE, N)
        dist = rng.uniform(0.2, 1.4, (N, 4))
        if t < switch:
            y = np.clip(X[:, :, 1] * X[:, :, 5] + 0.4 * np.tanh(3.0 * X[:, :, 9]), -1, 1)
        else:
            y = np.clip(np.tanh(3.0 * X[:, :, 3] * X[:, :, 11] * X[:, :, 15]), -1, 1)
        for i, a in enumerate(agents):
            p = np.clip(np.asarray(a.predict(X[i])).ravel(), -1, 1)
            pick = int(rng.integers(0, 4)) if rng.random() < EXPLORE else int(np.argmax(5 + 4 * p - dist[i]))
            a.observe(X[i][pick], float(np.clip(y[i][pick] + nois[i], -1, 1)))
    return agents


def probe(agents, D, n=12, seed=1234):
    prng = np.random.default_rng(seed)
    within = []      # 每个个体：跨 4 个果子的分数标准差（越大 = 越能区分果子）
    across = []      # 每组：跨个体的分数标准差（越大 = 个体间认知不同）
    choices = []
    for g in range(n):
        X = prng.uniform(-1, 1, (4, D))
        dist = prng.uniform(0.2, 1.4, 4)
        S = np.array([np.clip(np.asarray(a.predict(X)).ravel(), -1, 1) for a in agents])  # (N,4)
        within.extend(S.std(axis=1).tolist())
        across.append(float(S.std(axis=0).mean()))
        choices.append([int(np.argmax(5 + 4 * s - dist)) for s in S])
    C = np.array(choices)
    return {
        'n_probe': n,
        'within_agent_score_std': float(np.mean(within)),
        'across_agent_score_std': float(np.mean(across)),
        'distinct_choices_per_agent': float(np.mean([len(set(C[:, i].tolist())) for i in range(len(agents))])),
        'choice_disagree_groups': int(sum(1 for g in range(n) if len(set(C[g].tolist())) > 1)),
        'always_same_pick': int(sum(1 for i in range(len(agents)) if len(set(C[:, i].tolist())) == 1)),
    }


class ConstAgent:
    """下界对照：永远预测 0 -> 只能靠路程选。"""
    def __init__(self):
        self.check_every = 6
        self.steps_since_check = 0

    def predict(self, X):
        return np.zeros(X.shape[0])

    def observe(self, x, y):
        pass


if __name__ == '__main__':
    import sys
    for D, N in [(64, 10), (64, 30), (32, 30)]:
        ag = build(D, N)
        r = probe(ag, D)
        print(f"D={D:2d} N={N:2d} | 个体内分数std={r['within_agent_score_std']:.3f} "
              f"个体间分数std={r['across_agent_score_std']:.3f} "
              f"| 每人不同选择={r['distinct_choices_per_agent']:.2f}/4 "
              f"| 行为分歧组={r['choice_disagree_groups']}/{r['n_probe']} "
              f"| 恒定选择个体={r['always_same_pick']}/{N}", flush=True)

    print("\n--- 下界对照：永远预测 0（只能靠路程）---", flush=True)
    for D, N in [(64, 10)]:
        ag = [ConstAgent() for _ in range(N)]
        r = probe(ag, D)
        print(f"D={D:2d} N={N:2d} | 个体内std={r['within_agent_score_std']:.3f} "
              f"| 每人不同选择={r['distinct_choices_per_agent']:.2f}/4 "
              f"| 行为分歧组={r['choice_disagree_groups']}/{r['n_probe']} "
              f"| 恒定选择个体={r['always_same_pick']}/{N}", flush=True)
    print('DONE_C2', flush=True)
