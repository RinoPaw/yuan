import os
BASE = os.path.expanduser('~/yuan-research-crossover')
for f in ['run_minimal.log', 'run_minimal_v2.log', 'bench_seconds.log']:
    print(f"\n{'='*26} {f} {'='*26}")
    print(open(os.path.join(BASE, f), errors='replace').read())

print(f"\n{'='*26} check-dim/check.py {'='*26}")
print(open(os.path.join(BASE,'check-dim-ePkNdDIy','check.py'), errors='replace').read())
print(f"\n{'='*26} check-dim/window.py {'='*26}")
print(open(os.path.join(BASE,'check-dim-ePkNdDIy','window.py'), errors='replace').read())
print(f"\n{'='*26} check-dim/compare.py {'='*26}")
print(open(os.path.join(BASE,'check-dim-ePkNdDIy','compare.py'), errors='replace').read())
