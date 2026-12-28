import os, subprocess
BASE = os.path.expanduser('~/yuan-research-crossover')

for f in ['run.log', 'run_v2.log', 'run_v2_fair.log', 'bench_seconds.log',
          'run_minimal_v2.log', 'run_stress.log']:
    p = os.path.join(BASE, f)
    print(f"\n{'#'*28} {f} {'#'*28}")
    print(open(p).read() if os.path.exists(p) else '(missing)')

print(f"\n{'#'*28} check dirs {'#'*28}")
for d in ['check-dim-ePkNdDIy', 'check-long-6t2W9Cpz']:
    p = os.path.join(BASE, d)
    print(f"\n--- {d} ---")
    for root, dirs, files in os.walk(p):
        for fn in files:
            fp = os.path.join(root, fn)
            sz = os.path.getsize(fp)
            print(f"  {os.path.relpath(fp, p)}  ({sz}B)")
