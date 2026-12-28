from summary import *
from collections import defaultdict
a=table(sys.argv[1])
S=Study(len(set(r['seed'] for r in a)))
D={}
for key in sorted({(r['mode'],r['scene']) for r in a}):
    h=[r for r in a if (r['mode'],r['scene'])==key]
    if key[1] not in ('patch','diag'):
        for r in h:r['changed']=r['unchanged']=float('nan')
    D[key]=S.vector(h,'-'.join(key),'net early late survival loss changed unchanged cpu'.split())
for mode in set(r['mode'] for r in a):
    D[mode,'mix']={k:np.mean([D[mode,s][k] for s in ['A','C','patch','diag']],axis=0) for k in D[mode,'A']}
    S.desc.append(dict(group=mode+'-mix',**{k:v.mean() for k,v in D[mode,'mix'].items()}))
for x,y in [tuple(x.split('/')) for x in sys.argv[2:]]:
    for s in ['mix','patch','diag','A','C','prefix']:
        for metric in ['net','early','late','survival','loss','cpu']+(['changed','unchanged'] if s in ['patch','diag'] else []):
            S.compare(x+'-'+y+'_'+s,D[x,s][metric],D[y,s][metric],metric)
S.save()
