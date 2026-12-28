import sys, json
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from run_stage1 import run_one

def _worker(args): return run_one(*args)

def ci95(arr):
    a = np.array(arr, dtype=float)
    return float(np.mean(a)), float(1.96 * np.std(a, ddof=1) / np.sqrt(len(a)))

def main():
    ter = sys.argv[1]
    out_path = sys.argv[2]
    seeds = list(range(100, 132)) # 32 independent held-out seeds
    models = ['Yuan-Atomic-Time', 'SINDy-Poly2-Time', 'RLS-Linear-Time']
    out = {}
    with ProcessPoolExecutor(max_workers=2) as ex:
        print(f"=== HELD-OUT Confirmation: {ter} (seeds 100..131, n=32) ===")
        print(f"{'Model':<20} {'R2_disp (95%CI)':>18} {'R2_cost (95%CI)':>18} {'NormU% (95%CI)':>18} {'Temp%':>7}")
        for m in models:
            res = list(ex.map(_worker, [(m, ter, s) for s in seeds]))
            out[m] = res
            md, cd = ci95([r['r2_d'] for r in res])
            mc, cc = ci95([r['r2_c'] for r in res])
            mu, cu = ci95([r['norm_u'] for r in res])
            tr = np.mean([r['sp_d'] + r['sp_c'] for r in res]) / 2.0 * 100.0
            print(f"{m:<20} {md:7.4f} ±{cd:6.4f}   {mc:7.4f} ±{cc:6.4f}   {mu:6.2f}% ±{cu:5.2f}% {tr:6.1f}%", flush=True)
    # Paired diff: Yuan vs SINDy-Poly2
    du = np.array([a['norm_u'] - b['norm_u'] for a, b in zip(out['Yuan-Atomic-Time'], out['SINDy-Poly2-Time'])])
    dm, dc = ci95(du)
    wins = int(np.sum(du > 0))
    print(f"Paired NormU diff (Yuan - SINDy-Poly2): {dm:+.2f}% ±{dc:.2f}% (Yuan wins {wins}/32 seeds)")
    with open(out_path, 'w') as f:
        json.dump(out, f)

if __name__ == '__main__':
    main()
