"""C0 context only. Strict checks against the archived event schema and summaries.
Derived field conventions match RinoPaw/yuan, experiments/r0/c0_context.
No calls to the simulator. Inputs are opened for reading only.
"""
import numpy as np
import json, hashlib, csv
from pathlib import Path

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def read(d,name,w):
    y=np.fromfile(d/name,dtype='<u8').reshape(-1,w).astype(np.int64)
    assert (np.diff(y[:,0])>=0).all()
    return y

def comp(x,y):
    a=np.zeros_like(x)
    for i in range(8):
        a |= ((x >> (3*((y >> (3*i))&7))) & 7) << (3*i)
    return a

def inv(x):
    a=np.zeros_like(x)
    for i in range(8): a |= i << (3*((x >> (3*i))&7))
    return a

def role(x):
    p=4*((x>>3)&3)+((x>>6)&3)
    q=4*((x>>9)&3)+((x>>12)&3)
    return 256*(x&3)+16*np.minimum(p,q)+np.maximum(p,q)

def validate(root,L,arm,prefix):
    d=root/'runs'/f'{L}_{arm}'
    man=json.loads((d/'manifest.json').read_text())
    D={}
    H=2048*L*L
    T=H//2
    for name,w in [('lineage.bin',8),('events.bin',8),('flux.bin',10)]:
        assert sha(d/name)==man[name]
        X=read(d,name,w)
        assert X[0,0]>=0 and X[-1,0]<H
        pre=X[X[:,0]<T]
        assert np.array_equal(prefix.setdefault(name,pre),pre)
        D[name]=X
    h,v,u=D.values()
    assert set(h[:,1])=={0,1,2}
    alive=h[h[:,1]!=2]
    b=h[h[:,1]==1]
    dead=h[h[:,1]==2]
    n=len(alive)+1
    assert np.array_equal(alive[:,2],np.arange(1,n))
    assert len(np.unique(dead[:,2]))==len(dead)
    I=np.zeros((n,8),dtype=np.int64)
    I[1:]=alive
    for k in (3,6,7): assert (I[dead[:,2],k]==dead[:,k]).all()
    born=I[:,0]
    gone=np.full(n,H)
    gone[dead[:,2]]=dead[:,0]
    assert (gone>=born).all()
    _,_,_,site,actor,partner,kind,rule=I.T
    assert np.all((kind[1:]>=0)&(kind[1:]<16))
    assert np.array_equal(comp(rule[1:],inv(rule[1:])),np.full(n-1,sum(k<<(3*k) for k in range(8))))
    t=b[:,0]; c=b[:,2]; a=b[:,4]; p=b[:,5]; z=b[:,6]
    assert (np.diff(t)>0).all() and (a>0).all() and (a<c).all()
    assert ((born[a]<=t)&(gone[a]>t)).all()
    m=p>0
    assert (p<c).all() and np.all(born[p[m]]<=t[m]) and np.all(gone[p[m]]>t[m])
    x,y=divmod(site[a],L); i,j=divmod(site[c],L)
    assert np.all(np.minimum((x-i)%L,(i-x)%L)+np.minimum((y-j)%L,(j-y)%L)==1)
    opp=((2*x-i)%L)*L+((2*y-j)%L)
    assert np.all(site[p[m]]==opp[m])
    # Verify empty as well as nonempty partners by a separate site ledger.
    occ=[0]*(L*L)
    offs=0
    for ev in h.tolist():
        tick,op,id_,loc,aa,pp,kk,rr=ev
        if op==2:
            assert occ[loc]==id_
            occ[loc]=0
        else:
            assert not occ[loc]
            if op==1:
                assert occ[opp[offs]]==pp and occ[site[aa]]==aa
                offs+=1
            occ[loc]=id_
    assert offs==len(b)
    R=rule[a]; Q=rule[p]
    k1=4*((R>>3)&3)+((R>>6)&3)
    k0=4*((R>>9)&3)+((R>>12)&3)
    assert np.all((z==k0)|(z==k1))
    mode=np.where(t<T,2,dict(S=2,C=1,J=3)[arm])
    direct=(~m)|(mode==1)
    assert np.all(np.where(direct,rule[c]==R,np.where(mode==2,
        ((z==k0)&(rule[c]==comp(Q,R)))|((z==k1)&(rule[c]==comp(R,Q))),
        rule[c]==comp(R,comp(Q,inv(R))))))
    # Independent event-to-lineage and consumed activation joins.
    g=v[v[:,1]==3]
    assert np.array_equal(g[:,[0,3,5,6,7]],b[:,[0,3,2,6,7]])
    assert np.array_equal(g[:,2],site[a]) and (g[:,4]==(z//4)).all()
    act=v[v[:,1]==0]; ai=act[:,5]; at=act[:,0]
    assert (np.diff(at)>0).all() and (ai>0).all()
    assert ((born[ai]<=at)&(at<gone[ai])).all()
    assert np.array_equal(act[:,[2,6,7]],I[ai][:,[3,6,7]])
    assert np.array_equal(act[:,4],rule[ai]&3)
    assert np.array_equal(u[:,[0,6,7,8,9]],b[:,[0,2,6,7,3]])
    assert len(np.unique(u[:,1]))==len(b) and np.all(u[:,1]<t)
    rows=np.searchsorted(at,u[:,1])
    assert (rows<len(act)).all()
    assert np.array_equal(act[rows][:,[0,5,6,7,2]],u[:,1:6])
    assert (act[rows,4]==z//4).all()
    # Independent trace of the LIFO tags in context.cpp. No regeneration of world state.
    stacks=[[ ] for _ in range(L*L*4)]
    uses=0
    for tick,op,i,j,k,num,typ,ru in v.tolist():
        if op==0: stacks[4*j+k].append(tick)
        elif op==1: stacks[4*j+k].append(stacks[4*i+k].pop())
        elif op==2: stacks[4*i+k].pop()
        else:
            assert op==3 and stacks[4*j+k].pop()==u[uses,1]
            uses+=1
    assert uses==len(b)
    f=role(rule)
    old=set(f[alive[alive[:,0]<T,2]].tolist())
    new=~np.isin(f,list(old));new[0]=False
    old_summary=next(e for e in json.loads((root/'context_results.json').read_text()) if e['arm']==arm and e['size']==L)
    assert old_summary['all_births']==len(b) and old_summary['all_activations']==len(act)
    post=t>=T
    ids=c[post & new[c]]
    def count(y): return int(np.isin(ids,y).sum())
    summary=dict(n=len(ids),acted=count(ai[at>=T]),assembled=count(a[post]),material_used=count(u[post,2]))
    s=old_summary['full']
    assert summary==s['new_F_carriers'] and s['birth']==int(post.sum())
    assert s['death']==int((dead[:,0]>=T).sum()) and s['activation']==int((at>=T).sum())
    extra=dict(world=f'{L}_{arm}',ticks=[T,H],all_births=len(b),all_activations=len(act),all_deaths=len(dead),
               post_births=int(post.sum()),post_activations=int((at>=T).sum()),new_F_counts=summary,
               raw_sha256={name:man[name] for name in D})
    return D,extra

def frozen(root):
    assert __debug__,'Assertions required. Do not use python -O.'
    for name,key in [('context.cpp','c839a8116bbbac432b0a38ff9166d892243c1a2bb02f20cd7dce6858dd80344c'),
                     ('context_results.json','9d0a6b7c62f319975eb95bca3c9cc7afc0a8389101bee43ff0a30a304f103bbd')]:
        assert sha(root/name)==key,(name,'archived digest mismatch')
