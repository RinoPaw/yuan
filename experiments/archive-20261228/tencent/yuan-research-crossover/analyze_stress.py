"""S 系列配对检验（符号已修正）。

约定：d = Yuan - Opponent。d<0 表示阿原误差更小 = 阿原更好。
       Δ = mean(d)，CI 用 t(11)=2.201。胜率 = count(d<0)/12。
"""
import json
import numpy as np

raw = json.load(open('results_stress_raw.json'))
T_CRIT = 2.201
OPPS = ['Dict-D1-Online', 'Dict-D2-Online', 'OnlineMLP+Mem']


def ci(dd):
    n = len(dd); m = float(np.mean(dd))
    se = float(np.std(dd, ddof=1) / np.sqrt(n))
    return m, m - T_CRIT * se, m + T_CRIT * se


summary = {}
for test, arms in raw.items():
    if not arms or 'Yuan-Minimal-v2' not in arms:
        continue
    y = arms['Yuan-Minimal-v2']
    print(f"\n{'='*90}\n{test}\n{'='*90}")
    print(f"{'arm':17s} | {'AllMSE':8s} | {'LateMSE':8s} | {'Net':6s} | {'Nodes':5s} | {'Evals':8s} | {'ms':5s}")
    for a in ['Dict-D1-Online', 'Dict-D2-Online', 'OnlineMLP+Mem', 'Yuan-Minimal-v2']:
        if a not in arms or not arms[a]:
            continue
        r = arms[a]
        print(f"{a:17s} | {np.mean([x['all'] for x in r]):8.4f} | {np.mean([x['late'] for x in r]):8.4f} "
              f"| {np.mean([x['net'] for x in r]):6.3f} | {np.mean([x['par'] for x in r]):5.2f} "
              f"| {np.mean([x['ev'] for x in r]):8.0f} | {np.mean([x['ms'] for x in r]):5.0f}")

    summary[test] = {}
    for opp in OPPS:
        if opp not in arms or not arms[opp]:
            continue
        o = arms[opp]
        # 逐种子对齐
        oy = {x['seed']: x for x in o}
        d_all = np.array([x['all'] - oy[x['seed']]['all'] for x in y if x['seed'] in oy])
        d_late = np.array([x['late'] - oy[x['seed']]['late'] for x in y if x['seed'] in oy])
        m, lo, hi = ci(d_all)
        ml, lol, hil = ci(d_late)
        sig = (lo > 0 or hi < 0)
        win = int(np.sum(d_all < 0)); n = len(d_all)
        verdict = '阿原更好' if (sig and m < 0) else ('阿原更差' if (sig and m > 0) else '无显著差异')
        summary[test][opp] = dict(d=m, lo=lo, hi=hi, sig=sig, win=win, n=n, verdict=verdict,
                                  d_late=ml, lo_late=lol, hi_late=hil)
        print(f"  vs {opp:16s}: Δall={m:+.4f} [{lo:+.4f},{hi:+.4f}] "
              f"{'★显著' if sig else '  ns  '} 胜{win:2d}/{n}  -> {verdict}")
        print(f"  {'':19s} Δlate={ml:+.4f} [{lol:+.4f},{hil:+.4f}]")

print(f"\n\n{'='*90}\n汇总：阿原 v2 相对各基线的真实定位\n{'='*90}")
print(f"{'测试':26s} | {'vs D1':>22s} | {'vs D2':>22s} | {'vs MLP':>22s}")
for test, s in summary.items():
    row = f"{test:26s}"
    for opp in OPPS:
        if opp in s:
            v = s[opp]
            row += f" | {v['verdict']}({v['win']}/{v['n']})".rjust(22)
        else:
            row += f" | {'—':>22s}"
    print(row)

print(f"\n\n{'='*90}\n计算成本（S6, 32维）\n{'='*90}")
s6 = raw.get('S6_Scale_D32_Depth3', {})
if s6:
    for a in ['Dict-D1-Online', 'Dict-D2-Online', 'Yuan-Minimal-v2']:
        if a in s6:
            ev = np.mean([x['ev'] for x in s6[a]]); ms = np.mean([x['ms'] for x in s6[a]])
            print(f"{a:17s}: evals={ev:9.0f}  ms={ms:6.0f}")
    if 'Dict-D2-Online' in s6 and 'Yuan-Minimal-v2' in s6:
        e2 = np.mean([x['ev'] for x in s6['Dict-D2-Online']])
        ey = np.mean([x['ev'] for x in s6['Yuan-Minimal-v2']])
        m2 = np.mean([x['ms'] for x in s6['Dict-D2-Online']])
        my = np.mean([x['ms'] for x in s6['Yuan-Minimal-v2']])
        print(f"\n评估量比: {e2/ey:.1f}x   实际耗时比: {m2/my:.2f}x")
        print("=> 评估量与实际耗时不匹配，说明 evals 不是真实计算量的好代理")
