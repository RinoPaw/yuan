import os
BASE = os.path.expanduser('~/yuan-research-crossover')
D2 = os.path.join(BASE, 'check-long-6t2W9Cpz')
D1 = os.path.join(BASE, 'check-dim-ePkNdDIy')
for p, lab in [(os.path.join(D2,'matched.py'),'check-long/matched.py'),
               (os.path.join(D2,'probe.py'),'check-long/probe.py'),
               (os.path.join(D2,'summary.py'),'check-long/summary.py'),
               (os.path.join(D2,'paired.py'),'check-long/paired.py'),
               (os.path.join(D1,'summarize.py'),'check-dim/summarize.py')]:
    print(f"\n{'='*24} {lab} {'='*24}")
    print(open(p, errors='replace').read() if os.path.exists(p) else '(missing)')
