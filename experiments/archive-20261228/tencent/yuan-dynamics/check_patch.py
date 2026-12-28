import sys, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from test_fixes import _run, SCHEDULE
from run_stage1 import run_one

def _s1(s):
    return run_one('Yuan-Atomic-Time', 'static_ctrl', s)

def _s1_shuf(s):
    return run_one('Yuan-Atomic-Time', 'shuffled_ctrl', s)

if __name__ == '__main__':
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=2) as ex:
        res = list(ex.map(_run, [(True, s) for s in range(8, 16)]))
    print(f"=== Patched csl=True (seeds 8..15, {time.time()-t0:.1f}s) ===")
    for i, ter in enumerate(SCHEDULE):
        a = np.array([r[i] for r in res]).mean(axis=0)
        print(f"P{i+1}:{ter:<10} Early25={a[0]:6.2f}%  Late40={a[1]:6.2f}%  R2d={a[2]:.4f}  R2c={a[3]:.4f}  Recalls={a[4]:.2f}")

    with ProcessPoolExecutor(max_workers=2) as ex:
        r_st = list(ex.map(_s1, range(16)))
        r_sh = list(ex.map(_s1_shuf, range(16)))
    for name, rr in [('static_ctrl', r_st), ('shuffled_ctrl', r_sh)]:
        tr = np.mean([r['sp_d']+r['sp_c'] for r in rr]) / 2.0 * 100.0
        print(f"{name:<14} (n=16): R2d={np.mean([r['r2_d'] for r in rr]):.4f} R2c={np.mean([r['r2_c'] for r in rr]):.4f} NormU={np.mean([r['norm_u'] for r in rr]):.2f}% Temp%={tr:.1f}%")
