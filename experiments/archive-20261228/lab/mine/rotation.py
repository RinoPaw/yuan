"""Switch only the exogenous schedule. The decision core never receives the region."""
import networks as nn
import batch as bh
import yuan as y
import numpy as np
import csv, json
from multiprocessing import Pool
from pathlib import Path
SCHED='A'*120+'B'*120+'AB'[0]*60+'B'*60+'A'*60+'B'*60
N=192
START=83261001
def rotate_tape(start,n):
    X,d,t,dice,rand=nn.tape(start,n)
    if not t.flags.writeable:return X,d,t,dice,rand
    for i in range(n):
        r=np.random.default_rng(start+i)
        for k in range(480):
            x=r.uniform(-1,1,(4,2)); r.uniform(.2,1.4,4)
            noise=r.normal(0,.035,4);r.random(2);r.random();r.integers(4)
            if k==0: assert np.array_equal(x,X[k,i])
            t[k,i]=y.world(SCHED[k],x,noise)
    t.flags.writeable=False
    return X,d,t,dice,rand
bh.tape=rotate_tape
def retro(start,n,base,rec):
    original=nn.tape
    buffer=rotate_tape(start,n)
    nn.tape=lambda s,c:buffer
    try:return nn.play(start,n,base,rec)
    finally:nn.tape=original
def calc(task):
    h,settings=task
    p0=np.load('p7.npy')
    if h=='now' or h=='frozen':
        res=retro(START,N,p0,settings)
    else:res=bh.delayed(START,N,p0,settings)
    return [(START+j,h,r.sum(),r[:120].sum(),r[120:240].sum(),r[240:].sum(),*r[240:].reshape(4,60).sum(1)) for j,r in enumerate(res)]
def run(seed):
    out=[]
    old=y.world
    original=y.edits
    for kind in ['yuan','full','nomem','no_prune','oracle5']:
        y.edits=(lambda g:((op,b) for op,b in original(g) if op!='prune')) if kind=='no_prune' else original
        e=y.Experiment(seed)
        e.brain=y.Learner(rich=kind=='full',memory=kind!='nomem',grow=kind!='oracle5')
        if kind=='oracle5':e.brain.model=y.Model(tuple(range(5)),(0.,)*5)
        y.world=lambda label,X,noise:old(SCHED[e.t],X,noise)
        rr=[];edits=[];states=[];nkeep=[]
        for i in range(480):
            q=e.step()['row']; ev=q['update']
            rr.append(q['net'])
            b=e.brain
            nkeep.append(len(b.model.weights)+sum(len(m.weights) for _,m in b.bank))
            if kind=='yuan':
                if ev and ev['event'] in ('grow','prune','recall'):edits.append([i+1,ev['event'],ev['slot'],q['graph'],ev['graph']])
                states.append((i+1,list(b.model.graph),list(b.model.weights),ev))
        r=np.array(rr)
        out.append([seed,kind,r.sum(),r[:120].sum(),r[120:240].sum(),r[240:].sum(),*r[240:].reshape(4,60).sum(1),json.dumps(edits,separators=(',',':')),np.mean(nkeep),max(nkeep)])
        if kind=='yuan' and seed<START+16:Path(f'demo-{seed}.json').write_text(json.dumps(states))
    y.edits=original;y.world=old
    return out
if __name__=='__main__':
    with Pool(6) as pp:
        ds=pp.map(bh.grid,[(7,('adam',lr,w,s)) for lr in [.01,.03,.08] for w in [12,36] for s in [4,12,48,96]],chunksize=1)
        with open('rotationdev.csv','w') as f:
            w=csv.writer(f);w.writerow(['h','optimizer','lr','buffer','steps','net']);w.writerows(ds)
        win=max(ds,key=lambda a:a[-1])
        print('selected',win,flush=True)
        trials=[('batch',win[1:-1]),('now',json.load(open('selected.json'))['7']),('frozen',('freeze',0,1,0))]
        handlers=[pp.apply_async(calc,(t,)) for t in trials]
        rows=sum(pp.map(run,range(START,START+N)),[])
        for handle in handlers:
            rows.extend([list(r)+['',29,29] for r in handle.get()])
    with open('rotation.csv','w') as f:
        w=csv.writer(f);w.writerow('seed,method,total,A,B,returns,A2,B2,A3,B3,events,avg_keep,max_keep'.split(','));w.writerows(rows)
    for label in dict.fromkeys(r[1] for r in rows):
        a=np.array([r[2:10] for r in rows if r[1]==label])
        if label=='yuan':ref=a
        d=ref-a; ix=np.random.default_rng(900956).integers(N,size=(20000,N))
        print(label,a.mean(0).round(2),d.mean(0).round(2),np.sum(d>1e-7,axis=0),np.quantile(d[:,0][ix].mean(1),[.025,.975]).round(2),flush=True)
