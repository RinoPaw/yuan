import json, time, numpy as np
from concurrent.futures import ProcessPoolExecutor
from test_ood_adapt import run_one

SCENS = ['haz_mud', 'haz_river', 'switch', 'haz_switch']
BBS = ['Yuan-Atomic-Time', 'SINDy-Poly2-Time', 'RLS-Linear-Time']
POLS = ['LCB-SafeOnly', 'Safe-DispUCB']
GAMMAS = [0.95, 1.0]
OUT = '/home/ubuntu/yuan-dynamics/s2_holdout32.json'

if __name__ == '__main__':
    seeds = list(range(100, 132))
    data = {}
    t0 = time.time()
    # Order: g=0.95 all 4 scenarios first, then g=1.0 all 4 scenarios
    with ProcessPoolExecutor(max_workers=2) as ex:
        for gm in GAMMAS:
            for sc in SCENS:
                for pol in POLS:
                    for bb in BBS:
                        ts = time.time()
                        key = f'{sc}|g={gm}|{bb}|{pol}'
                        rows = list(ex.map(run_one, [(bb, pol, sc, gm, 0.0, 0.25, s) for s in seeds]))
                        data[key] = rows
                        a = np.array(rows)
                        am = a[:,0] == 1
                        r2ds = f'{a[am,4].mean():+.3f}' if am.any() else 'N/A'
                        r2cs = f'{a[am,5].mean():+.3f}' if am.any() else 'N/A'
                        print(f'[{time.time()-ts:4.1f}s|{time.time()-t0:5.0f}s] {key:52s} Surv={a[:,0].mean()*100:5.1f}% Stp={a[:,1].mean():5.1f} NU={a[:,2].mean():5.2f}% CU={a[:,3].mean():+6.1f} R2d_s={r2ds} R2c_s={r2cs} Haz={a[:,6].mean():4.1f} FB={a[:,7].mean():4.1f}', flush=True)
                        with open(OUT, 'w') as f: json.dump(data, f)
    print(f'ALL_DONE in {time.time()-t0:.1f}s', flush=True)
