from pathlib import Path
import numpy as np
import csv, sys, time
p=Path(sys.argv[1]);p.mkdir()
z=dict(np.load('original/world.npz'))
a=dict(np.load('original/actions.npz'))
s=dict(np.load('original/summary.npz'))
pol=a['policies'].tolist()
world=a['worlds'].tolist()
def table(name,header,rows):
    with (p/(name+'.csv')).open('x',newline='') as f:
        w=csv.writer(f); w.writerow(header.split()); w.writerows(rows)
def flag(name,sl):
    j=pol.index(name)
    return (a['flags'][:,sl,:,j//8]&(128>>(j%8)))!=0
def simulate(idx,n,read,fast):
    # Only measured signs on active axes are nonzero here.
    T,W=n.shape
    E=np.zeros((W,2),int)
    cost=np.zeros(W)
    N=E.copy()
    end=E.copy()
    prev=np.ones_like(E)
    resets={'erase_old_stable':~fast,'erase_old_fast':fast,'erase_both':np.ones_like(fast)}
    stats={k:[E.copy(),E.copy()] for k in resets}
    out={k:np.zeros((T,W,2),bool) for k in ['local','pool','freq','flat','bill',*resets]}
    loss=np.zeros((T,W,2))
    for t in range(T):
        d=t+1-end
        A=z['ac'][idx[t]]
        G=z['go'][idx[t]]
        active=A!=0
        times=np.stack((np.ones(W),n[t]),-1)
        weights=4*np.abs(A*G)
        def test(prob):
            return ((np.minimum(.5,prob)*weights).sum(1)[:,None]*times)>.1
        out['local'][t]=test(d*(E/np.maximum(end,1)))
        out['pool'][t]=test(d*(E.sum(1)/np.maximum(end.sum(1),1))[:,None])
        out['freq'][t]=test(E/np.maximum(N,1))
        out['flat'][t]=test((E.sum(1)/np.maximum(N.sum(1),1))[:,None])
        out['bill'][t]=cost[:,None]/max(t,1)*times>.1
        for name,reset in resets.items():
            if t==256:
                stats[name]=[E*reset,end*reset]
            oe,ot=stats[name]
            out[name][t]=test(d*((E-oe)/np.maximum(end-ot,1)))
        changed=active&(read[t]!=prev)
        charge=(weights*changed).sum(1)
        loss[t]=charge[:,None]*times
        cost+=charge
        prev[active]=read[t,active]
        end[active]=t+1
        N+=active;E+=changed
    return out,loss
def impact(mask,penalty):
    return np.where(mask,.10,penalty)
cuts={'entire':slice(None),'before48':slice(208,256),'after48':slice(256,304),'tail128':slice(384,512),'second':slice(256,512)}
r=[]
v=[]
cf=[]
archive={}
begin=time.process_time()
for b,g in enumerate(world):
    sl=slice(512*b,512*(b+1))
    n=z['n'][:,sl]
    idx=(z['order'][:,sl]-z['rot'][sl])%8
    active=z['ac'][idx]!=0
    fast=z['h'][sl]>.04
    physical=z['ac'][idx]*a['base'][:,sl]
    seen=(physical*z['state'][:,sl]+z['eps'][:,sl,0])*np.sign(physical)
    read=np.sign(seen).astype(int)
    out,penalty=simulate(idx,n,read,fast)
    partial,paid=simulate(idx[:317],n[:317],read[:317],fast)
    for k in out:
        assert np.array_equal(partial[k],out[k][:317])
        if k in pol:
            assert np.array_equal(out[k],flag(k,sl))
            assert np.allclose(impact(out[k],penalty).mean(0),s['values'][0,pol.index(k),sl,:,1],atol=1e-12,rtol=0)
    assert np.array_equal(paid,penalty[:317])
    oracle=flag('oracle',sl)
    for k in ['local','pool','freq','flat','bill']:
        v.append(impact(out[k],penalty).mean(0).reshape(2,256,2).mean((0,2)))
    archive[g]=np.packbits(np.stack(list(out.values()),-1),axis=-1)
    if g not in ['swap','split']:continue
    # The oracle does not borrow any sign in these two worlds.
    actual=impact(oracle,penalty)
    assert abs(actual.mean()-s['values'][0,pol.index('oracle'),sl,:,1].mean())<1e-10
    use_fast=(active&fast).any(-1)[:,:,None]
    use_stable=(active&~fast).any(-1)[:,:,None]
    classes={'all':np.ones_like(use_fast),'oldstable':~use_fast,'oldfast':~use_stable,'both':use_stable&use_fast}
    for k in ['local','erase_old_stable','erase_old_fast','erase_both']:
        ask=out[k]
        extra=impact(ask,penalty)
        over=(ask&~oracle)*(.10-penalty)
        under=(~ask&oracle)*(penalty-.10)
        assert np.allclose(extra-actual,over+under)
        for key,iv in cuts.items():
            for c,used in classes.items():
                w=used[iv]
                m=w.mean()
                vals=[np.mean(w*x[iv]) for x in [ask,extra,over,under,ask&~oracle,~ask&oracle]]
                r.append([g,key,k,c,m,vals[0]/m,vals[1]/m,*vals[2:],vals[2]+vals[3]])
                if c=='all' and key in ['after48','tail128','second']:
                    print(g,key,k,'extra %.6f over %.6f under %.6f'%(vals[1],vals[2],vals[3]))
    for key,iv in cuts.items():
        for k in ['erase_old_stable','erase_old_fast','erase_both']:
            saved=impact(out['local'],penalty)-impact(out[k],penalty)
            cf.append([g,key,k,*saved[iv].reshape(-1,2,256,2).mean((0,1,3))])
table('decompose','world period method action share conditional_probe conditional_extra over_cost miss_cost over_rate miss_rate net',r)
pnames=['local','pool','freq','flat','bill']
v=np.array(v).reshape(len(world),5,256)
bs=np.random.default_rng(262612260410).multinomial(256,np.ones(256)/256,4000)/256
def report(x):
    return [x.mean(),*np.quantile(bs@x,[.025,.975])]
def rows():
    for k,m in [('main',v[:6].mean(0)),*zip(world,v)]:
        if k in ['main','swap','split','joint']:print(k,dict(zip(pnames,m.mean(1).round(6).tolist())))
        for i,q in enumerate(pnames):
            yield [k,q,m[i].mean(),*report(m[i]-m[0]),*report(m[i]-m[2])]
table('lean','world method extra minus_local lo hi minus_freq lo2 hi2',rows())
table('erase','world period method savings_vs_local lo hi',([*t[:3],*report(np.array(t[3:]))] for t in cf))
np.savez(p/'post.npz',means=v,policy=np.array(list(out)),**archive)
print('All first 317 prefixes identical. CPU',time.process_time()-begin)
