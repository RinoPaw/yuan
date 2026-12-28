import sys, numpy as np
from concurrent.futures import ProcessPoolExecutor
from run_stage1 import run_one
def _run_st(s): return run_one('Yuan-Atomic-Time', 'static_ctrl', s)
def _run_sh(s): return run_one('Yuan-Atomic-Time', 'shuffled_ctrl', s)
if __name__ == '__main__':
    mode = sys.argv[1]
    fn = _run_st if mode == 'static_ctrl' else _run_sh
    with ProcessPoolExecutor(max_workers=2) as ex:
        rr = list(ex.map(fn, range(16)))
    tr = np.mean([r['sp_d'] + r['sp_c'] for r in rr]) / 2.0 * 100.0
    print(f"{mode:<14} (patched, n=16): R2d={np.mean([r['r2_d'] for r in rr]):.4f} R2c={np.mean([r['r2_c'] for r in rr]):.4f} NormU={np.mean([r['norm_u'] for r in rr]):.2f}% Temp%={tr:.1f}%")
