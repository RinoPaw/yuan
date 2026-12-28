"""Real coordinate recalculation from the upstream arrays and offline diagnostics."""
from pathlib import Path
import csv,sys,numpy as np
root=Path('original')
o=Path(sys.argv[1]);o.mkdir()
def read(path):
    with open(path) as f:return list(csv.DictReader(f))
def save(n,v):
    with open(o/n,'x',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(v[0]));w.writeheader();w.writerows(v)
def real(z):return np.stack([z.real,z.imag],axis=-1)
def col(x):return x[...,None]
def dot(x,y):return np.sum(x*y,axis=-1)
def turn(x):return np.stack([-x[:,1],x[:,0]],axis=-1)
def resp(x,H):return np.einsum('ni,nij->nj',x,H)
def close(x,y):
    gap=np.max(abs(x-y));assert gap<2e-10,gap
def take(c,j):return np.take_along_axis(c,j[...,None],axis=-1)[...,0]
def choose(c):return np.argmin(c,axis=2)
common=dict(np.load(root/'common.npz'))
ref=Path('../body-scope-20261226')
with np.load(ref/'original/inputs.npz') as d:A=d['A'];G=d['G']
with np.load(ref/'original/trials.npz') as d:
    def expand(n):
        a=d[n][common['ix'],:,1].transpose(1,0,2,3)
        return np.repeat(a.reshape(-1,2,2),8,axis=0)
    P=expand('prediction');T=expand('truth')
with np.load(ref/'second.npz') as d:
    eps=np.repeat(d['noise'][:,None],2,axis=1).reshape(-1,2)
groups=read(root/'index.csv')
data=np.load(root/'by_scene.npz')
cubes=data['metrics']
idx={(r['world'],float(r['fee']),r['policy']):int(r['i']) for r in groups}
worlds=list(dict.fromkeys(k[0] for k in idx))
if len(worlds)!=9:raise ValueError()
def costs(H):
    Y=A@H
    return ((Y*Y).sum(-1)[:,None,:]+1-2*np.einsum('di,nki->ndk',G,Y)+.05*np.r_[np.ones(8),0.])
ii=np.arange(4096)%8
u=A[choose(costs(P))[np.arange(4096),ii]]
close(u,real(common['u']))
v=turn(u);a=resp(u,P);b=resp(v,P)
def recover(ra,rb):
    return u[:,:,None]*ra[:,None,:]+v[:,:,None]*rb[:,None,:]
def project(x,q):
    return x[:,:,None]*q[:,None,:]
M=np.broadcast_to(np.eye(2),P.shape)
Iu=project(u,u);Iv=project(v,v)
k=common['theta'];h=np.stack([np.cos(k),np.sin(k)],axis=1)
J=np.array([[.5,np.sqrt(.75)],[-np.sqrt(.75),.5]])
plants=[T,(M-2*Iu)@T,-T,Iv@T,0*T,Iu@T-Iv@T,(M-2*project(h,h))@T,T@J,.5*T]
typed=[]
pairs=[]
logs={}
score_checks=0
oldruns={r['swap']:r for r in read(ref/'second.csv') if r['update']=='direction'}
for name,H in zip(worlds,plants):
    r=dict(np.load(root/(name+'.npz')))
    t=resp(u,H);s=resp(v,H);y=t+eps
    close(t,real(r['t']));close(s,real(r['b']));close(y,real(r['y']))
    z=(real(r['plus'])-real(r['minus']))/2
    close(real(r['plus']),s+real(common['noise'][:,0]))
    close(real(r['minus']),-s+real(common['noise'][:,1]))
    close(resp(v,H)+resp(-v,H),np.zeros_like(t))
    newb=(col(dot(y,a))*b+col(dot(y,turn(a)))*turn(b))/col(dot(a,a))
    close(newb,real(r['B']))
    true=costs(H)
    loc=costs(P+project(u,y-a));extend=costs(recover(y,newb))
    free=.5*(loc+extend)
    val=free.min(2)-.5*(loc.min(2)+extend.min(2))
    close(val,r['V'])
    ask=val>.1;assert np.array_equal(ask,r['ask_value'])
    obs=costs(recover(y,z))
    answers={'local':choose(loc),'global':choose(extend),'mix':choose(free),'always':choose(obs),
             'value':np.where(ask,choose(obs),choose(free)),
             'different':np.where(choose(loc)!=choose(extend),choose(obs),choose(free))}
    for n,ans in answers.items():
        assert np.array_equal(ans,r['cmd_'+n])
    first=dot(t-G[ii],t-G[ii])+.05
    close(first,r['first'])
    if name in ('stable','both_flip'):
        ctrl=oldruns[str(int(name=='both_flip'))]
        score=take(true,answers['local'])
        hit=score-true.min(2)<1e-10
        for label,x in [('first_cost',first.mean()),('second_cost',score.mean()),('hit2',hit.mean())]:
            close(x,float(ctrl[label]))
        print('upstream repeated',name,first.mean(),score.mean(),hit.mean())
    for n in [x[4:] for x in r if x.startswith('cmd_')]:
        cm=r['cmd_'+n];flag=r['ask_'+n]
        work=take(true,cm)
        fee=work+.1*flag
        direct=np.array([fee,fee+col(first),work,work-true.min(2)<1e-10,flag,cm==8]).reshape(6,256,-1).mean(-1).T
        close(cubes[idx[name,.1,n]][:,[0,1,3,4,5,6]],direct)
        score_checks+=fee.size
    # verify main alternative tariffs with the archived potential outcomes
    no=take(true,answers['mix']);yes=take(true,answers['always'])+.1
    for f in [.2,.5]:
        cost=np.where(val>f,yes+f-.1,no)
        close(cost.reshape(256,-1).mean(-1),cubes[idx[name,f,'value']][:,0])
    relies=abs(dot(A[answers['mix']],v[:,None,:]))>1e-8
    differs=((np.arange(8)[None,:]-ii[:,None])%4)!=0
    logs[name]=(no,yes,ask)
    for what,q in [('value',ask),('goal_axis',differs),('uses_v',relies),('union',relies|ask),('always',np.ones_like(ask)),('never',np.zeros_like(ask))]:
        net=np.where(q,yes,no);raw=net-.1*q
        typed.append(dict(world=name,policy=what,mean=net.mean(),probe=q.mean(),hit=np.mean(raw-true.min(2)<1e-10),
                    foregone=np.maximum(no-yes,0)[~q].sum()/no.size,waste=np.maximum(yes-no,0)[q].sum()/no.size))
    print('verified',name)
for left,right in [('stable','hidden_flip'),('one_flip','both_flip'),('one_lost','detach')]:
    a,b=logs[left],logs[right]
    assert np.array_equal(a[2],b[2])
    free,act,ask=.5*(a[0]+b[0]),.5*(a[1]+b[1]),a[2]
    paired=np.minimum(free,act)
    hold=np.where(ask,act,free)
    separate=.5*(np.minimum(a[0],a[1])+np.minimum(b[0],b[1]))
    pairs.append(dict(left=left,right=right,unprobed=free.mean(),always=act.mean(),value=hold.mean(),
                 oracle_pair=paired.mean(),oracle_separate=separate.mean(),under=(np.maximum(free-act,0)*(~ask)).mean(),
                 over=(np.maximum(act-free,0)*ask).mean(),would=(act<free).mean()))
save('post.csv',typed); save('paired.csv',pairs)
for a in pairs:print(a['left'],*[round(x,6) for x in list(a.values())[2:]])
for g,ws in [('main',worlds[:5]),('stress',worlds[5:]),('all',worlds),('hidden',worlds[5:6])]:
    for tag in ('value','goal_axis','uses_v','union','always','never'):
        rec=[x for x in typed if x['world'] in ws and x['policy']==tag]
        print(g,tag,*[round(float(np.mean([x[j] for x in rec])),6) for j in ('mean','probe','hit')])
print('PASS',score_checks,'main-fee decisions')
