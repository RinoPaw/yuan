from collections import Counter
from statistics import median
import json
s=json.load(open('summary.json'))
C=s['cells']
print('rows',s['rows'],'tapes',s['unique_tapes'],'hash',s['digest'])
for mode in ('count','wall'):
    rows=[r for r in C if r['mode']==mode]
    mx=max(r['support']['joint'] for r in rows)
    print(mode, 'joint max=',mx,'passing cells',sum(r['pass_gate'] for r in rows),
          'total pairs double win',sum(r['support']['joint'] for r in rows),
          'max count save+same MSE',max(r['support']['error_preserving_score'] for r in rows),
          'count save+same MSE cells >=15',sum(r['support']['error_preserving_score']>=15 for r in rows))
    for a in ('sparse_omp','poly2','truncdict'):
        z=[r for r in rows if r['support']['pairwise'][a]['pareto']>=15]
        print('pareto',a,len(z),'max',max(r['support']['pairwise'][a]['pareto'] for r in rows))
    for r in rows:
        if r['factors'][1:]==[3,72,0.0,'continuous']:
            print("ANCHOR",r['factors'],{a:r['arms'][a] for a in ('yuan','sparse_omp','poly2','truncdict')},'joint',r['support']['joint'])
    print('binary_nonzero_hits_yuan_cells',sum(r['arms']['yuan']['hits']>0 for r in rows if r['factors'][-1]=='binary-product'),
          'binary_yuan_hits_total',sum(r['arms']['yuan']['hits'] for r in rows if r['factors'][-1]=='binary-product'),
          'quiet_binary_yuan_hits_total',sum(r['arms']['yuan']['hits'] for r in rows if r['factors'][-1]=='binary-product' and r['factors'][3]==0.),
          'overruns', {a:sum(r['arms'][a]['overrun'] for r in rows) for a in ('yuan','sparse_omp','poly2','truncdict')})
print('crossover_brackets',len(s['crossover_brackets']),Counter((r['mode'],r['metric'],r['arm'],tuple(r['bracket'])) for r in s['crossover_brackets']))
