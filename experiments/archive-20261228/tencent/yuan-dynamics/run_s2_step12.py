import json, time, numpy as np
from concurrent.futures import ProcessPoolExecutor
from test_ood_adapt import run_one

JOBS = [
    ('haz_mud', 0.95, 'Yuan-Atomic-Time', ['LCB-SafeOnly','Safe-DispUCB','SafeInfo-0.5']),
    ('haz_river', 0.95, 'Yuan-Atomic-Time', ['LCB-SafeOnly','Safe-DispUCB','SafeInfo-0.5']),
    ('switch', 0.95, 'Yuan-Atomic-Time', ['LCB-SafeOnly','Safe-DispUCB','SafeInfo-0.5']),
    ('haz_mud', 1.0, 'Yuan-Atomic-Time', ['SafeInfo-0.5','Safe-DispUCB','LCB-SafeOnly']),
    ('switch', 1.0, 'Yuan-Atomic-Time', ['LCB-SafeOnly']),
    ('haz_switch', 0.95, 'Yuan-Atomic-Time', ['LCB-SafeOnly','Safe-DispUCB']),
    ('haz_switch', 0.95, 'SINDy-Poly2-Time', ['LCB-SafeOnly','Safe-DispUCB']),
    ('haz_switch', 0.95, 'RLS-Linear-Time', ['LCB-SafeOnly','Safe-DispUCB']),
    ('switch', 0.95, 'SINDy-Poly2-Time', ['LCB-SafeOnly','Safe-DispUCB']),
    ('switch', 0.95, 'RLS-Linear-Time', ['LCB-SafeOnly','Safe-DispUCB']),
    ('haz_mud', 0.95, 'SINDy-Poly2-Time', ['LCB-SafeOnly','Safe-DispUCB']),
    ('haz_mud', 0.95, 'RLS-Linear-Time', ['LCB-SafeOnly','Safe-DispUCB']),
    ('haz_river', 0.95, 'SINDy-Poly2-Time', ['LCB-SafeOnly','Safe-DispUCB']),
    ('haz_river', 0.95, 'RLS-Linear-Time', ['LCB-SafeOnly','Safe-DispUCB']),
]
OUT = '/home/ubuntu/yuan-dynamics/s2_step12.json'

if __name__ == '__main__':
    data = {}; seeds = list(range(8)); t0 = time.time()
    with ProcessPoolExecutor(max_workers=2) as ex:
        for sc, gm, bb, pols in JOBS:
            for pol in pols:
                ts = time.time()
                key = f'{sc}|g={gm}|{bb}|{pol}'
                rows = list(ex.map(run_one, [(bb, pol, sc, gm, 0.0, 0.25, s) for s in seeds]))
                data[key] = rows
                a = np.array(rows)
                am = a[:,0] == 1
                r2ds = f'{a[am,4].mean():+.3f}' if am.any() else 'N/A'
                r2cs = f'{a[am,5].mean():+.3f}' if am.any() else 'N/A'
                print(f'[{time.time()-ts:4.1f}s] {key:52s} Surv={a[:,0].mean()*100:5.1f}% Stp={a[:,1].mean():5.1f} NU={a[:,2].mean():5.2f}% CU={a[:,3].mean():+6.1f} R2d={a[:,4].mean():+.3f}(s:{r2ds}) R2c={a[:,5].mean():+.3f}(s:{r2cs}) Haz={a[:,6].mean():4.1f} FB={a[:,7].mean():4.1f}', flush=True)
                with open(OUT, 'w') as f: json.dump(data, f)
    print(f'DONE in {time.time()-t0:.1f}s', flush=True)
