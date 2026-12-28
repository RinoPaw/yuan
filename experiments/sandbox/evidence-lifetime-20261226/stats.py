"""Paired costs by task, timeline and observation regime. No model fitting."""
from pathlib import Path
import numpy as np,csv,sys
p=Path(sys.argv[1]);p.mkdir()
z=np.load('original/world.npz')
a=np.load('original/decisions.npz')
d=np.load('original/diagnosis.npz')
pol=a['pol'].tolist(); worlds=a['world'].tolist()
flags=a['flags']; miss=a['wrong_reason']; loss=a['loss']
base=float(a['base']); n=z['n'][:,:,None]; tau=z['tau']
T,W,_=flags.shape; S=256
iv={'whole':(-1,T),'primary':(0,128),'early12':(0,12),'early24':(0,24),'early48':(0,48),
    'late':(96,32),'return48':(144,48)}
cols=['paid','extra','probe','error_order','steps','over','under','wrong_reason','saved_error']
def ask(k): return (flags&(1<<pol.index(k)))!=0
oracle=ask('rate')
def write(file,fields,rows):
    with (p/(file+'.csv')).open('x',newline='') as f:
        w=csv.writer(f);w.writerow(fields.split());w.writerows(rows)
periods=list(iv)
x=np.zeros((len(pol),len(iv),W,2,len(cols)))
def cut(arr,key):
    start,width=iv[key]
    if start<0:return arr
    return arr[tau+start+np.arange(width)[:,None],np.arange(W)]
for j,k in enumerate(pol):
    probe=ask(k)
    wrong=((miss>>j)&1).astype(bool)
    fee=np.where(probe,.1,loss)
    over=(probe&~oracle)*(.1-loss)
    under=(~probe&oracle)*(loss-.1)
    assert np.allclose(over+under,fee-np.where(oracle,.1,loss))
    terms=[fee+n*base,fee,probe,~probe&(loss>0),n+2*probe,over,under,wrong,probe&(loss>0)]
    for q,term in enumerate(terms):
        for b,key in enumerate(iv):x[j,b,:,:,q]=cut(term,key).mean(0)
x=x.reshape(len(pol),len(iv),6,S,2,len(cols))
np.savez(p/'score.npz',x=x,cols=cols,periods=periods)
groups={'main':slice(0,4),'unchanged':slice(0,2),'switched':slice(2,4)}
groups.update({k:slice(i,i+1) for i,k in enumerate(worlds)})
def get(group,period):
    return x[:,periods.index(period),groups[group]].mean(1)
def means():
    for g in groups:
        for period in periods:
            v=get(g,period)
            for context,selected in [('mixed',v),('normal',v[:,:128]),('separate',v[:,128:])]:
                for when,obs in [('mixed',selected),('instant',selected[:,:,0:1]),('batch',selected[:,:,1:2])]:
                    for name,values in zip(pol,obs.mean((1,2))):
                        yield [g,period,context,when,name,*values]
write('means','group period schedule receipt policy '+' '.join(cols),means())
rng=np.random.default_rng(5122626122603)
boot=np.column_stack([rng.multinomial(128,np.ones(128)/128,4000) for _ in range(2)])/256
contenders=[i for i,k in enumerate(pol) if k.startswith(('win','exp')) or k in {'never','always','freq','local'}]
def pairs():
    for g in groups:
        for period in periods:
            v=get(g,period)[:,:,:,0].mean(2)
            mu=v.mean(1)
            b=boot@v.T
            cur=pol.index('mix')
            for j,name in enumerate(pol+['best']):
                if name=='best':
                    other=contenders[mu[contenders].argmin()]
                    bs=b[:,contenders].min(1)
                else:
                    other=j; bs=b[:,j]
                delta=mu[other]-mu[cur]
                lo,hi=np.quantile(bs-b[:,cur],[.025,.975])
                yield [g,period,name,pol[other],delta,lo,hi]
pair=list(pairs())
write('paired','group period comparator selected saved_by_mix lo hi',pair)
def ability():
    old=d['old']; span=d['span']; slow=z['slow']
    v=old[np.arange(T)[:,None],np.arange(W),slow]
    u=old[np.arange(T)[:,None],np.arange(W),1-slow]
    for gi,name in enumerate(worlds):
        sl=slice(gi*S,(gi+1)*S)
        for after in [0,1,12,24,48,96,128]:
            ix=(tau[sl]+after,np.arange(W)[sl])
            yield [name,after,v[ix].mean(),u[ix].mean(),*np.quantile(v[ix],[.25,.5,.75]),span[ix].mean()]
write('old_share','world n_orders initially_slow initially_fast slow25 slow50 slow75 mean_suffix',ability())
for row in pair:
    g,b,k,w,*values=row
    if (g=='main' and b=='primary' and k in ('freq','local','best','blind','rate','smooth','full','reset','always')) or (g!='main' and b=='primary' and k in ('best','freq')):
        print(g,k,w,np.round(values,6).tolist())
for g in groups:
    z1=get(g,'primary').mean((1,2))
    print(g,'extras',*(k+' %.5f'%z1[pol.index(k),1] for k in ['freq','mix','blind','rate','reset']))
