"""多智能体实时性基准 v3 —— 跨平台（POSIX / Windows），可在高配 Windows 机上运行。

相对 v2 的改动：
  * RSS 改为 psutil 采样峰值（Windows 无 resource 模块），每 10 tick 采样一次，
    避免采样本身污染 tick 计时。
  * 所有路径写当前目录，不硬编码 /home/ubuntu。
  * 环境变量对两平台都安全设置（Windows 下 OPENBLAS 亦生效）。

保留 v2 的三处口径修复：
  1) ticks 对齐 TICKS=180，规则在 SWITCH=90 切换 -> 两模型学习预算相同(90 tick)
  2) 每个配置独立子进程 -> RSS 只反映本配置
  3) 行动策略统一 argmax(5 + 4*pred - dist)

用法：
  python bench_multiagent2x.py                     # 父进程：完整网格 + 消融
  python bench_multiagent2x.py worker <model> <D> <N> <ticks> <stagger> [jsonl_path]
"""
import json
import os
import subprocess
import sys
import time

import numpy as np

# Windows 控制台默认 cp1252，中文/特殊符号会抛 UnicodeEncodeError。
# 强制 stdout/stderr 为 UTF-8（PYTHONIOENCODING 或 reconfigure 双保险）。
try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

TICKS = 180
SWITCH = 90
EXPLORE = 0.15
NOISE = 0.035
RSS_SAMPLE_EVERY = 10


def peak_rss_mb():
    """返回 (peak_mb_so_far)。psutil 可用时用采样峰值，否则退回 ru_maxrss。"""
    proc = _PROC
    if proc is not None:
        try:
            return proc.memory_info().rss / 1048576.0
        except Exception:
            return 0.0
    try:
        import resource
        return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0
    except Exception:
        return 0.0


try:
    import psutil
    _PROC = psutil.Process(os.getpid())
except Exception:
    _PROC = None


def rule(t, X):
    """X: (n_agents, 4, D) -> (n_agents, 4)"""
    if t < SWITCH:
        return np.clip(X[:, :, 1] * X[:, :, 5] + 0.4 * np.tanh(3.0 * X[:, :, 9]), -1, 1)
    return np.clip(np.tanh(3.0 * X[:, :, 3] * X[:, :, 11] * X[:, :, 15]), -1, 1)


def has_deep3(exprs):
    s = str(exprs)
    return ("('in', 3)" in s) and ("('in', 11)" in s) and ("('in', 15)" in s)


def run_config(model, D, N, ticks=TICKS, stagger=True, seed_base=7000):
    from yuan_minimal_v2 import YuanMinimalV2, DictOnlineBaseline
    base_rss = peak_rss_mb()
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

    tick_ms, pred_ms, obs_ms, nets = [], [], [], []
    peak = base_rss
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
                pick = int(np.argmax(5.0 + 4.0 * p - dists[i]))
            obs = float(np.clip(truth[i][pick] + noises[i], -1, 1))
            nets.append(float(5.0 + 4.0 * obs - dists[i, pick]))
            a.observe(X_all[i][pick], obs)
        t2 = time.perf_counter()

        if t % RSS_SAMPLE_EVERY == 0:
            peak = max(peak, peak_rss_mb())

        pred_ms.append((t1 - t0) * 1000.0)
        obs_ms.append((t2 - t1) * 1000.0)
        tick_ms.append((t2 - t0) * 1000.0)

    peak = max(peak, peak_rss_mb())
    arr = np.array(tick_ms)
    uniq = len({str(a.brain.exprs) for a in agents}) if N else 0
    solved = sum(has_deep3(a.brain.exprs) for a in agents) if N else 0
    ev = sum(int(getattr(a, 'cand_evals', 0)) for a in agents) if N else 0
    return {
        'model': model, 'D': D, 'N': N, 'ticks': ticks, 'stagger': bool(stagger),
        'init_ms': init_ms, 'base_rss_mb': base_rss,
        'pred_ms_mean': float(np.mean(pred_ms)),
        'pred_ms_p95': float(np.percentile(pred_ms, 95)),
        'obs_ms_mean': float(np.mean(obs_ms)),
        'tick_ms_mean': float(arr.mean()),
        'tick_ms_p95': float(np.percentile(arr, 95)),
        'tick_ms_max': float(arr.max()),
        'uniq': uniq, 'solved': solved,
        'net': float(np.mean(nets)) if nets else float('nan'),
        'evals_total': ev, 'rss_peak_mb': peak,
        'rss_delta_mb': peak - base_rss,
        'rss_per_agent_mb': (peak - base_rss) / N if N else 0.0,
        'platform': sys.platform,
    }


HEADER = (f"{'Model':5s} | D  | N   | md  | {'Pre/t':>5s} | {'PrP95':>5s} | "
          f"{'Tick/t':>7s} | {'TkP95':>8s} | {'TkMax':>8s} | {'Uniq':>7s} | "
          f"{'D3':>7s} | {'Net':>5s} | {'Evals':>9s} | {'RSS':>6s} | {'ΔRSS':>6s} | {'/ag':>5s}")


def fmt(r):
    if 'error' in r:
        return (f"{r.get('model','?'):5s} | {r.get('D',0):2d} | {r.get('N',0):3d} | "
                f"SKIP({r['error']}) {str(r.get('stderr',''))[:90]}")
    tag = 'stg' if r['stagger'] else 'syn'
    return (f"{r['model']:5s} | {r['D']:2d} | {r['N']:3d} | {tag} | "
            f"{r['pred_ms_mean']:5.2f} | {r['pred_ms_p95']:5.2f} | "
            f"{r['tick_ms_mean']:7.1f} | {r['tick_ms_p95']:8.1f} | {r['tick_ms_max']:8.1f} | "
            f"{r['uniq']:2d}/{r['N']:<4d} | {r['solved']:2d}/{r['N']:<4d} | "
            f"{r['net']:5.3f} | {r['evals_total']:9.0f} | "
            f"{r['rss_peak_mb']:6.1f} | {r['rss_delta_mb']:6.1f} | {r['rss_per_agent_mb']:5.2f}")


def spawn(model, D, N, ticks=TICKS, stagger=True, timeout=1800):
    cmd = [sys.executable, '-B', os.path.abspath(__file__), 'worker',
           model, str(D), str(N), str(ticks), '1' if stagger else '0']
    env = dict(os.environ)
    env.update({'OPENBLAS_NUM_THREADS': '1', 'OMP_NUM_THREADS': '1',
                'MKL_NUM_THREADS': '1', 'PYTHONHASHSEED': '0'})
    t0 = time.perf_counter()
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, env=env)
        wall = time.perf_counter() - t0
        if p.returncode != 0:
            return {'error': f'rc={p.returncode}', 'stderr': (p.stderr or '')[-400:],
                    'model': model, 'D': D, 'N': N, 'stagger': stagger, 'wall_s': wall}
        d = json.loads(p.stdout.strip().splitlines()[-1])
        d['wall_s'] = wall
        return d
    except subprocess.TimeoutExpired:
        return {'error': 'timeout', 'model': model, 'D': D, 'N': N,
                'stagger': stagger, 'wall_s': time.perf_counter() - t0}


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'worker':
        a = sys.argv[2:]
        model, D, N = a[0], int(a[1]), int(a[2])
        ticks = int(a[3]) if len(a) > 3 else TICKS
        stagger = (a[4] == '1') if len(a) > 4 else True
        out = a[5] if len(a) > 5 else None
        rec = run_config(model, D, N, ticks, stagger)
        line = json.dumps(rec)
        print(line, flush=True)
        if out:
            with open(out, 'a', encoding='utf-8') as f:
                f.write(line + '\n')
        sys.exit(0)

    out_path = 'results_multiagent2x.jsonl'
    if os.path.exists(out_path):
        os.remove(out_path)

    print("=== Multi-Agent Real-Time Benchmark v3.1 (utf8-safe, RSS via psutil peak) ===", flush=True)
    print(f"platform={sys.platform}  python={sys.version.split()[0]}  numpy={np.__version__}", flush=True)
    print(f"每配置独立进程；TICKS={TICKS}，SWITCH={SWITCH} -> 两模型各 90 tick 学习深层规则。", flush=True)
    print("行动策略统一 argmax(5+4*pred-dist)；探索率 15%。\n", flush=True)

    # 父进程自身的基线 RSS
    base_parent = peak_rss_mb()
    print(f"父进程基线 RSS = {base_parent:.1f} MB（子进程另有自己的基线）\n", flush=True)

    grid = [(D, N, m) for D in (16, 32, 64) for N in (10, 30, 60) for m in ('yuan', 'd2')]
    # 预估最重的几格最后跑，先出主要对比
    grid.sort(key=lambda x: (x[0] * x[1] * (3 if x[2] == 'd2' else 1)))

    print(HEADER, flush=True)
    print('-' * len(HEADER), flush=True)
    rows = []
    for (D, N, m) in grid:
        r = spawn(m, D, N)
        rows.append(r)
        print(fmt(r), flush=True)
        with open(out_path, 'a', encoding='utf-8') as f:
            f.write(json.dumps(r) + '\n')

    print("\n--- 消融：stagger(错峰) vs sync(同帧检查) ---", flush=True)
    print(HEADER, flush=True)
    for D, N in [(32, 30), (64, 10)]:
        for m in ('yuan', 'd2'):
            for sg in (True, False):
                r = spawn(m, D, N, stagger=sg)
                rows.append(r)
                print(fmt(r), flush=True)
                with open(out_path, 'a', encoding='utf-8') as f:
                    f.write(json.dumps(r) + '\n')

    json.dump({'platform': sys.platform, 'rows': rows}, open('results_multiagent2x.json', 'w'),
              indent=1)
    print("\nDONE_MA2X", flush=True)
