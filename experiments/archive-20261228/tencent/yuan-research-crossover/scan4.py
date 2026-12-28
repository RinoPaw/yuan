import os
BASE = os.path.expanduser('~/yuan-research-crossover')

def show(p, label=None):
    print(f"\n{'='*24} {label or p} {'='*24}")
    if os.path.exists(p):
        t = open(p, errors='replace').read()
        print(t[:6000])
        if len(t) > 6000:
            print(f"...[truncated, total {len(t)} chars]")
    else:
        print("(missing)")

D1 = os.path.join(BASE, 'check-dim-ePkNdDIy')
D2 = os.path.join(BASE, 'check-long-6t2W9Cpz')
for f in ['README.md', 'summary.txt', 'window-summary.txt', 'original.sha']:
    show(os.path.join(D1, f), f'check-dim/{f}')
for f in ['README.md', 'summary.txt', 'sha.txt', 'probe-local.log']:
    show(os.path.join(D2, f), f'check-long/{f}')
