import subprocess, os
BASE = os.path.expanduser('~/yuan-research-crossover')

for f in ['bench_dim_scale.py', 'bench_dim_scale.log', 'bench_multiagent.py', 'bench_multiagent.log']:
    p = os.path.join(BASE, f)
    print(f"\n{'#'*30} {f} {'#'*30}")
    if os.path.exists(p):
        print(open(p).read())
    else:
        print("(missing)")
