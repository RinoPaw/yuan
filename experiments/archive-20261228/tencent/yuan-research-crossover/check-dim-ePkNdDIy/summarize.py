import json,numpy as np
rs=[json.loads(line) for line in open('seeds.jsonl')]
assert len(rs)==len({(r['D'],r['seed'],r['model']) for r in rs})
def calc(q):
 if not q:return
 print(q[0]['model'],q[0]['D'],len(q),'phases',np.sum([r['hits'] for r in q],axis=0),'all3',sum(r['all3'] for r in q),'MSE,net,s,ev,p99mean,p99median,max',*[round(np.mean([r[k] for r in q]),6) for k in ('all','net','s','ev','update_ms_p99')],round(np.median([r['update_ms_p99'] for r in q]),4),round(max(r["update_ms_max"] for r in q),4))
print('Old')
calc([r for r in rs if r['seed']<10000])
print('New')
for d in [16,32,64]:
 curr=[r for r in rs if r['D']==d and r['seed']>=13000]
 dy=[r for r in curr if r['model']=='yuan'];other=[r for r in curr if r['model']=='d2']
 calc(dy)
 if other:
    pilots=[r for r in dy if r['seed'] in {v['seed'] for v in other}]
    calc(pilots);calc(other)
    for k in ('all','net','s'):
        a=np.array([r[k] for r in pilots]);b=np.array([r[k] for r in other])
        print('paired',k,'D2/Yuan',round(b.mean()/a.mean(),5),'D2 smaller',sum(b<a))
print('paired dimensions')
for d1,d2 in [(16,32),(32,64)]:
 base={r['seed']:r for r in rs if r['model']=='yuan' and r['D']==d1}
 for k in ('all3','all','net'):
    z=[r[k]-base[r['seed']][k] for r in rs if r['seed'] in base and r['D']==d2 and r['model']=='yuan']
    print(d1,d2,k,'up,eq,down',sum(t>0 for t in z),sum(t==0 for t in z),sum(t<0 for t in z))

