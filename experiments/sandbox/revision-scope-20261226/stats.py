"""Fixed-grid description and paired resampling. No new plant interaction."""
import numpy as np,csv,sys
from pathlib import Path
p=Path('original')
out=Path(sys.argv[1]);out.mkdir()
def table(path):
    with open(path) as f:return list(csv.DictReader(f))
def save(name,items):
    with open(out/name,'x',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(items[0]));w.writeheader();w.writerows(items)
data=np.load(p/'by_scene.npz')
labels=table(p/'index.csv')
indices={(r['world'],float(r['fee']),r['policy']):int(r['i']) for r in labels}
worlds=list(dict.fromkeys(k[0] for k in indices)); assert worlds[:5]==['stable','one_flip','both_flip','one_lost','detach']
pol=list(dict.fromkeys(k[2] for k in indices))
cols=list(data['cols']);m=data['metrics']
def arr(ws,fee,k):
    return m[[indices[w,fee,k] for w in ws]].mean(0)
def avg(ws,fee,k):
    v=arr(ws,fee,k).mean(0)
    return dict(zip(cols,v))
def resline(v):
    return ' '.join(f'{v[s]:.5f}' for s in ['paid','probe','hit','idle','drift'])
def boot(v):
    q=np.quantile(weights@v,[.025,.975])
    return dict(saving=v.mean(),lo=q[0],hi=q[1],win=sum(v>1e-10),tie=sum(abs(v)<=1e-10),lose=sum(v< -1e-10))
weights=np.random.default_rng([7715,2381,192]).multinomial(256,np.ones(256)/256,size=10000)/256
sums=[];tests=[];sub=[];cases=[]
print('ALL LINES paid probe hit idle v_mse')
for tag,ws in [('main',worlds[:5]),('stress',worlds[5:]),('all',worlds),('reversal',worlds[1:3]),('loss',worlds[3:5]),('stable_hidden',[worlds[0],worlds[5]])]:
    for fee in (.1,.2,.5):
        V=arr(ws,fee,'value')[:,0]
        for k in pol:
            desc=dict(group=tag,fee=fee,policy=k)
            a=avg(ws,fee,k)
            sums.append({**desc,**a})
            d=boot(arr(ws,fee,k)[:,0]-V)
            tests.append({**desc,**d})
            if (tag=='main' and fee==.1) or (tag in ('stress','all','main') and k in ('always','different','value','mix')):
                print(tag,fee,k,resline(a),'delta',*[round(d[x],6) for x in ('saving','lo','hi')])
save('aggregate.csv',sums);save('paired.csv',tests)
print('world value paired with simple, always, mix | arm paid rate hit idle v_mse')
for w in worlds:
    for k in ('value','different','always','mix','value_snap'):
        a=avg([w],.1,k)
        print(w,k,resline(a))
for need in ('axial','diagonal','orthogonal'):
    rows=[r for r in table(p/'direction.csv') if r['need']==need]
    for group,ws in [('main',worlds[:5]),('reversal',worlds[1:3]),('loss',worlds[3:5]),('blind',[worlds[5]])]:
        for k in pol:
            a=np.array([[float(r[j]) for j in cols] for r in rows if r['world'] in ws and r['policy']==k])
            assert a.shape==(len(ws),len(cols))
            s=dict(group=group,need=need,policy=k,**dict(zip(cols,a.mean(0))))
            sub.append(s)
            if k=='value': print('sub',group,need,resline(s))
save('direction.csv',sub)
base=np.load(p/'common.npz')
for w in worlds:
    d=dict(np.load(p/(w+'.npz')))
    z=(d['plus']-d['minus'])/2
    # A proxy score for range is meaningful only in designed local and global cases.
    if w in ('one_flip','both_flip','one_lost','detach'):
        choice=d['snap_global']
        truth=(w in ('both_flip','detach'))
        mask=d['ask_value']
        print('classification',w,mask.sum(),np.broadcast_to((choice==truth)[:,None],mask.shape)[mask].mean())
    if w=='detach':
        for k in ('value','different','mix','always','value_snap','local','global'):
            used=d['cmd_'+k]!=8;ask=d['ask_'+k]
            print('detached',k,'work action',used.mean(),'probe',ask.mean(),'motions',used.mean()+2*ask.mean())
    v=avg([w],.1,'value')
    s=avg([w],.1,'different')
    print('single',w,v['paid'],v['wrong'],v['retain'],s['paid']-v['paid'])
print('summary',avg(worlds[:5],.1,'value'))
