import json, math, sys, numpy as np

def wilson_ci(k, n, z=1.95996):
    p = k / n
    den = 1 + z*z/n
    ctr = (p + z*z/(2*n)) / den
    hlf = z * math.sqrt((p*(1-p) + z*z/(4*n)) / n) / den
    return max(0.0, ctr - hlf)*100, min(1.0, ctr + hlf)*100

def boot_ci(x, n_boot=5000, seed=0):
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(x), size=(n_boot, len(x)))
    ms = x[idx].mean(axis=1)
    return float(np.percentile(ms, 2.5)), float(np.percentile(ms, 97.5))

d = json.load(open('/home/ubuntu/yuan-dynamics/s2_holdout32.json'))
print(f'Loaded {len(d)} configs\n')
for k, rows in d.items():
    a = np.array(rows); n = len(a); k_al = int(a[:,0].sum())
    lo, hi = wilson_ci(k_al, n)
    am = a[:,0] == 1
    r2ds = f'{a[am,4].mean():+.3f}' if am.any() else 'N/A'
    r2cs = f'{a[am,5].mean():+.3f}' if am.any() else 'N/A'
    r2dm = f'{np.median(a[:,4]):+.3f}'
    r2cm = f'{np.median(a[:,5]):+.3f}'
    nu_lo, nu_hi = boot_ci(a[:,2])
    cu_lo, cu_hi = boot_ci(a[:,3])
    print(f'{k:52s} Surv={k_al:2d}/{n} ({k_al/n*100:5.1f}%, [{lo:4.1f},{hi:4.1f}]) Stp={a[:,1].mean():5.1f} NU={a[:,2].mean():5.2f}%[{nu_lo:4.1f},{nu_hi:4.1f}] CU={a[:,3].mean():+6.1f}[{cu_lo:+5.1f},{cu_hi:+5.1f}] R2d=s:{r2ds}/m:{r2dm} R2c=s:{r2cs}/m:{r2cm} Haz={a[:,6].mean():4.1f} FB={a[:,7].mean():4.1f}')

print('\n--- PAIRED DIFFS (mean [95% boot CI], wins/ties/losses) ---')
def pair(k1, k2, label):
    if k1 not in d or k2 not in d: return
    a1, a2 = np.array(d[k1]), np.array(d[k2])
    ds = (a1[:,0]-a2[:,0])*100; dlo, dhi = boot_ci(ds)
    dst = a1[:,1]-a2[:,1]; stlo, sthi = boot_ci(dst)
    dnu = a1[:,2]-a2[:,2]; nulo, nuhi = boot_ci(dnu)
    dcu = a1[:,3]-a2[:,3]; culo, cuhi = boot_ci(dcu)
    b = int(((a1[:,0]==1)&(a2[:,0]==0)).sum()); c = int(((a1[:,0]==0)&(a2[:,0]==1)).sum())
    print(f'{label:46s} dSurv={ds.mean():+5.1f}pp[{dlo:+5.1f},{dhi:+5.1f}](+{b}/-{c}) dStp={dst.mean():+6.1f}[{stlo:+6.1f},{sthi:+6.1f}] dNU={dnu.mean():+5.2f}[{nulo:+5.2f},{nuhi:+5.2f}] dCU={dcu.mean():+5.1f}[{culo:+5.1f},{cuhi:+5.1f}]')

for sc in ['haz_mud','haz_river','switch','haz_switch']:
    for pol in ['LCB-SafeOnly','Safe-DispUCB']:
        pair(f'{sc}|g=0.95|Yuan-Atomic-Time|{pol}', f'{sc}|g=1.0|Yuan-Atomic-Time|{pol}', f'{sc} {pol}: Y(0.95)-Y(1.0)')
    for gm in [0.95, 1.0]:
        pair(f'{sc}|g={gm}|Yuan-Atomic-Time|LCB-SafeOnly', f'{sc}|g={gm}|SINDy-Poly2-Time|LCB-SafeOnly', f'{sc} g={gm} LCB: Yuan-SINDy')
        pair(f'{sc}|g={gm}|Yuan-Atomic-Time|LCB-SafeOnly', f'{sc}|g={gm}|RLS-Linear-Time|LCB-SafeOnly', f'{sc} g={gm} LCB: Yuan-RLS')
        pair(f'{sc}|g={gm}|Yuan-Atomic-Time|Safe-DispUCB', f'{sc}|g={gm}|Yuan-Atomic-Time|LCB-SafeOnly', f'{sc} g={gm} Yuan: DispUCB-LCB')
