import sys, json
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from run_stage1 import run_one

def _worker(args):
    return run_one(*args)

def main():
    terrains = sys.argv[1:-1]
    out_path = sys.argv[-1]
    seeds = list(range(16))
    models = ['Yuan-Atomic-Time', 'Yuan-Atomic-NoTime', 'SINDy-Poly2-Time', 'RLS-Linear-Time', 'Online-MLP-Time']
    out = {}
    with ProcessPoolExecutor(max_workers=2) as ex:
        for ter in terrains:
            out[ter] = {}
            print(f"\n--- Terrain: {ter} (DEV seeds 0..15) ---")
            print(f"{'Model':<20} {'R2_disp':>8} {'R2_cost':>8} {'NormU%':>8} {'ms':>7} {'Evals':>8} {'Temp%':>7}")
            for m in models:
                res = list(ex.map(_worker, [(m, ter, s) for s in seeds]))
                out[ter][m] = res
                print(f"{m:<20} {np.mean([r['r2_d'] for r in res]):8.4f} {np.mean([r['r2_c'] for r in res]):8.4f} "
                      f"{np.mean([r['norm_u'] for r in res]):7.2f}% {np.mean([r['ms'] for r in res]):7.1f} "
                      f"{np.mean([r['evals'] for r in res]):8.0f} {np.mean([r['sp_d']+r['sp_c'] for r in res])/2*100:6.1f}%", flush=True)
                if m in ('Yuan-Atomic-Time', 'SINDy-Poly2-Time'):
                    print(f"  [{m} s0 disp] {res[0]['f_d']}")
                    print(f"  [{m} s0 cost] {res[0]['f_c']}")
    with open(out_path, 'w') as f:
        json.dump(out, f)

if __name__ == '__main__':
    main()
