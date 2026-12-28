"""多智能体实时性基准 v2 —— 修复原版三处口径问题。

修复：
  1) ticks 对齐：两模型都给 TICKS=180，规则在 t=SWITCH=90 切换，
     故各有 90 个 tick 学习深层规则（原版 D2 只跑 120 tick -> 仅 30 tick 学习）。
  2) 内存独立：每个配置在独立子进程中运行，ru_maxrss 只反映该配置，
     不再把前序模型的峰值累加进来（原版按 yuan->D2 顺序复用同一进程）。
     同时报告 rss_delta = 本配置峰值 - 空进程基线，并折算每 agent 增量。
  3) 行动策略统一：一律 argmax(5 + 4*pred - dist)，与其它实验一致
     （原版多智能体用 argmax(pred)，未减路费）。

额外：stagger / sync 两种结构检查节奏对照。
  stagger: 各 agent 的 check 时机错开（更接近真实仿真）
  sync:    所有 agent 同帧检查（体现最坏情况 p95 / max）

用法：
  python3 bench_multiagent2.py                # 父进程：跑完整网格
  python3 bench_multiagent2.py worker <model> <D> <N> <ticks> <stagger>
"""
import json
import os
import resource
import subprocess
import sys
import time

import numpy as np

TICKS = 180
SWITCH = 90
EXPLORE = 0.15
NOISE = 0.035


def rule(t, X):
    """X: (n_agents, 4, D) -> (n_agents, 4)"""
    if t < SWITCH:
        return np.clip(X[:, :, 1] * X[:, :, 5] + 0.4 * np.tanh(3.0 * X[:, :, 9]), -1, 1)
    return np.clip(np.tanh(3.0 * X[:, :, 3] * X[:, :, 11] * X[:, :, 15]), -1, 1)


def rss_mb():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0


def has_deep3(exprs):
    s = str(exprs)
    return ("('in', 3)" in s) and ("('in', 11)" in s) and ("('in', 15)" in s)


def run_config(model, D, N, ticks=TICKS, stagger=True, seed_base=7000):
    from yuan_minimal_v2 import YuanMinimalV2, DictOnlineBaseline
    rng = np.random.default_rng(seed_base + D * 1000 + N)
    t_init0 = time.perf_counter()
    if model == 'yuan':
        agents = [YuanMinimalV2(D) for _ in range(N)]
    elif model == 'd2':
        agents = [DictOnlineBaseline(D, depth=2) for _ in range(N)]
    else:
        raise ValueError(model)
    init_ms = (time.perf_counter() - t_init0) * 1000.0

    if stagger:
        for i, a in enumerate(agents):
            a.steps_since_check = i % max(1, a.check_every)

    tick_ms, pred_ms, obs_ms = [], [], []
    nets = []
    for t in range(ticks):
        X_all = rng.uniform(-1.0, 1.0, (N, 4, D))
        noises = rng.normal(0.0, NOISE, N)
        dists = rng.uniform(0.2, 1.4, (N, 4))
        truth = rule(t, X_all)

        t0 = time.perf_counter()
        preds = [np.clip(a.predict(X_all[i]), -1, 1) for i, a in enumerate(agents)]
        t1 = time.perf_counter()

        for i, a in enumerate(agents):
            p = preds[i]
            if rng.random() < EXPLORE:
                pick = int(rng.integers(0, 4))
            else:
                pick = int(np.argmax(5.0 + 4.0 * p - dists[i]))   # 统一策略
            obs = float(np.clip(truth[i][pick] + noises[i], -1, 1))
            nets.append(float(5.0 + 4.0 * obs - dists[i, pick]))
            a.observe(X_all[i][pick], obs)
        t2 = time.perf_counter()

        pred_ms.append((t1 - t0) * 1000.0)
        obs_ms.append((t2 - t1) * 1000.0)
        tick_ms.append((t2 - t0) * 1000.0)

    arr = np.array(tick_ms)
    uniq = len({str(a.brain.exprs) for a in agents}) if N else 0
    solved = sum(has_deep3(a.brain.exprs) for a in agents) if N else 0
    ev = sum(int(getattr(a, 'cand_evals', 0)) for a in agents) if N else 0
    return {
        'model': model, 'D': D, 'N': N, 'ticks': ticks, 'stagger': bool(stagger),
        'init_ms': init_ms,
        'pred_ms_mean': float(np.mean(pred_ms)),
        'pred_ms_p95': float(np.percentile(pred_ms, 95)),
        'obs_ms_mean': float(np.mean(obs_ms)),
        'tick_ms_mean': float(arr.mean()),
        'tick_ms_p95': float(np.percentile(arr, 95)),
        'tick_ms_max': float(arr.max()),
        'uniq': uniq, 'solved': solved,
        'net': float(np.mean(nets)) if nets else float('nan'),
        'evals_total': ev, 'rss_peak_mb': rss_mb(),
    }


def worker_main(argv):
    model, D, N, ticks, stagger = argv[0], int(argv[1]), int(argv[2]), int(argv[3]), argv[4] == '1'
    r = run_config(model, D, N, ticks, stagger)
    print(json.dumps(r), flush=True)


def spawn(model, D, N, ticks=TICKS, stagger=True, timeout=480, env_extra=None):
    cmd = [sys.executable, '-B', os.path.abspath(__file__), 'worker',
           model, str(D), str(N), str(ticks), '1' if stagger else '0']
    env = dict(os.environ)
    env.update({'OPENBLAS_NUM_THREADS': '1', 'OMP_NUM_THREADS': '1'})
    if env_extra:
        env.update(env_extra)
    t0 = time.perf_counter()
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, env=env)
        wall = time.perf_counter() - t0
        if p.returncode != 0:
            return {'error': f'rc={p.returncode}', 'stderr': p.stderr[-800:],
                    'model': model, 'D': D, 'N': N, 'stagger': stagger}
        d = json.loads(p.stdout.strip().splitlines()[-1])
        d['wall_s'] = wall
        return d
    except subprocess.TimeoutExpired:
        return {'error': 'timeout', 'model': model, 'D': D, 'N': N,
                'stagger': stagger, 'wall_s': time.perf_counter() - t0}


def fmt(r, base_rss):
    if 'error' in r:
        return f"{r.get('model','?'):5s} | {r.get('D',0):2d} | {r.get('N',0):3d} | SKIP({r['error']})"
    delta = r['rss_peak_mb'] - base_rss
    per = delta / r['N'] if r['N'] else 0.0
    tag = 'stg' if r['stagger'] else 'syn'
    return (f"{r['model']:5s} | {r['D']:2d} | {r['N']:3d} | {tag} | "
            f"{r['pred_ms_mean']:5.2f} | {r['pred_ms_p95']:5.2f} | "
            f"{r['tick_ms_mean']:6.1f} | {r['tick_ms_p95']:7.1f} | {r['tick_ms_max']:7.1f} | "
            f"{r['uniq']:2d}/{r['N']:<3d} | {r['solved']:2d}/{r['N']:<3d} | "
            f"{r['net']:5.3f} | {r['evals_total']:9.0f} | "
            f"{r['rss_peak_mb']:5.1f} | {delta:5.1f} | {per:5.2f}")


HEADER = (f"{'Model':5s} | D  | N   | md  | {'Pre/t':>5s} | {'PrP95':>5s} | "
          f"{'Tick/t':>6s} | {'TkP95':>7s} | {'TkMax':>7s} | {'Uniq':>6s} | "
          f"{'D3':>6s} | {'Net':>5s} | {'Evals':>9s} | {'RSS':>5s} | {'ΔRSS':>5s} | {'/ag':>5s}")


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'worker':
        worker_main(sys.argv[2:])
        sys.exit(0)

    print("=== Multi-Agent Real-Time Benchmark v2 (ticks ALIGNED, RSS per-process) ===", flush=True)
    print("规则：t<90 一层规则，t>=90 深层三层规则 tanh(x3*x11*x15)。两模型学习预算相同(90 tick)。", flush=True)
    print("ΔRSS = 本配置峰值 - 空进程基线；/ag = 每 agent 增量 MB。", flush=True)

    base = spawn('yuan', 16, 0, ticks=1, timeout=120)
    base_rss = base.get('rss_peak_mb', 0.0)
    print(f"\n空进程基线 RSS = {base_rss:.1f} MB\n", flush=True)
    print(HEADER, flush=True)
    print('-' * len(HEADER), flush=True)

    results = []
    # 主表：完整网格，两模型同 ticks
    for D in [16, 32, 64]:
        for N in [10, 30, 60]:
            for model in ['yuan', 'd2']:
                r = spawn(model, D, N)
                results.append(r)
                print(fmt(r, base_rss), flush=True)

    # 消融：stagger vs sync（结构检查是否错峰）
    print("\n--- 消融：stagger(错峰) vs sync(同帧检查) ---", flush=True)
    print(HEADER, flush=True)
    for D, N in [(32, 30), (64, 10)]:
        for model in ['yuan', 'd2']:
            for sg in [True, False]:
                r = spawn(model, D, N, stagger=sg)
                results.append(r)
                print(fmt(r, base_rss), flush=True)

    json.dump({'base_rss_mb': base_rss, 'rows': results},
              open('results_multiagent2.json', 'w'), indent=1)
    print("\nDONE_MA2", flush=True)
