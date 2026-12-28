"""决定性检验：每个 agent 的预测函数到底是不是常数？

机制说明（用户的假设）：
  若某 agent 对所有果子给出常数 c，则
      argmax(5 + 4c - dist) = argmin(dist)
  与 c 的大小无关 -> 所有这样的 agent 都选"最近的果子" -> 行为分歧恒为 0。
  因此"预测分歧 100% + 行为分歧 0%"完全自洽，只要大家的预测都是常数。

本脚本直接测：
  pred_std_within  = 同一 agent 在大量随机果子上的预测标准差（≈0 即常数预测）
  pred_range       = 同上，max-min
  frac_constant    = pred_std_within < 1e-3 的个体比例
并对比：训练分布内果子 vs 独立新果子 vs 真实世界轨迹里的果子。
"""
import numpy as np

NOISE = 0.035
EXPLORE = 0.15


def train(D, N, ticks=180, switch=90, seed_base=7000, stop_at=None):
    from yuan_minimal_v2 import YuanMinimalV2
    rng = np.random.default_rng(seed_base + D * 1000 + N)
    agents = [YuanMinimalV2(D) for _ in range(N)]
    for i, a in enumerate(agents):
        a.steps_since_check = i % a.check_every
    traj = []
    T = ticks if stop_at is None else stop_at
    for t in range(T):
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
        if t >= T - 20:
            traj.append(X.copy())
    return agents, traj


def constness(agents, D, n=200, seed=777):
    """给每个 agent n 组随机果子，测其预测的标准差。"""
    prng = np.random.default_rng(seed)
    S = []
    for _ in range(n):
        X = prng.uniform(-1, 1, (4, D))
        S.append([np.clip(np.asarray(a.predict(X)).ravel(), -1, 1) for a in agents])
    S = np.array(S)           # (n, N, 4)
    per_agent = S.std(axis=(0, 2))      # 每个 agent 跨所有样本 & 果子的 std
    rng_agent = (S.max(axis=(0, 2)) - S.min(axis=(0, 2)))
    return per_agent, rng_agent


def choice_disagreement(agents, D, n=12, seed=1234):
    prng = np.random.default_rng(seed)
    C = []
    for _ in range(n):
        X = prng.uniform(-1, 1, (4, D))
        dist = prng.uniform(0.2, 1.4, 4)
        S = np.array([np.clip(np.asarray(a.predict(X)).ravel(), -1, 1) for a in agents])
        C.append([int(np.argmax(5 + 4 * s - dist)) for s in S])
    C = np.array(C)
    return (int(sum(1 for g in range(n) if len(set(C[g].tolist())) > 1)),
            float(np.mean([len(set(C[:, i].tolist())) for i in range(len(agents))])))


if __name__ == '__main__':
    print("=== 每个 agent 的预测是否为常数（200 组随机果子）===", flush=True)
    for D, N, tag, stop in [(64, 10, '训练满180tick', None),
                            (64, 10, '换季中期(t=100)', 100),
                            (64, 30, '训练满180tick', None),
                            (32, 30, '训练满180tick', None)]:
        ag, _ = train(D, N, stop_at=stop)
        std, rngv = constness(ag, D)
        frac_const = float(np.mean(std < 1e-3))
        dis_grp, dist_choice = choice_disagreement(ag, D)
        print(f"D={D:2d} N={N:2d} {tag:16s} | 预测std 中位={np.median(std):.4f} "
              f"最大={std.max():.4f} | 常数个体={frac_const*100:.0f}% "
              f"| 预测幅度中位={np.median(rngv):.3f} "
              f"| 行为分歧={dis_grp}/12 | 每人不同选择={dist_choice:.2f}", flush=True)
    print('DONE_C3', flush=True)
