"""Independent Q checks using the archived P Python transition sampler."""
import sys,math
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from analyze import rows,modes
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'r0-pc-20261212'/'mobile'))
from mobile_check_p import world,energy,depth,NB,joined,forward_rate,DIR,MASK,BATHS
def dist(i,j):return abs(i//8-j//8)+abs(i%8-j%8)
def unpack(x):return [int(d,16) for d in x]
def inspect(r):
    seed,bath,win,tick,c,supp,f,z,old=map(int,[r[k] for k in 'seed bath win tick c supp f z serial'.split()])
    g,ids,step,info=world(bath,seed,([0]*64,[0]*64,0),0)
    for tick0 in range(1,tick+1):
        event=step(tick0)
        if tick0<=400000+32768*win or not event:continue
        k,i,j,prev,u,helpers=event
        if k==3 and prev<=4 and depth(i)>0 and len(helpers)==1 and u>=forward_rate(0):
            assert tick0==tick and (i,j,helpers[0])==(c,f,supp) and u==float(r['u'])
            break
    else:raise ValueError('missing event')
    assert g==unpack(r['post']) and ids==list(map(int,r['ids'].split())) and info()[0]==old
    region=[j for j in range(64) if dist(j,c)<=3]
    def op(a):
        return sum(sum(a[j]==9 for j in NB[i]) for i in region if 1<=a[i]<=4 and any(
         5<=a[j]<=8 and joined(a[i],a[j],d) for j,d in NB[i].items()))
    nbranch=0
    for m in 'KD':
        init=g.copy()
        if m=='D':init[c]-=4;init[f]=9
        x,y,step,info=world(bath,z,(init,ids,old))
        assert op(x)==int(r[m+'opp0'])
        ex1=ex2=0
        for t in range(1,262145):
            ev=step(t)
            if ev and ev[0]==4:
                if not ex1 and ids[c] not in y:ex1=t
                if not ex2 and ids[supp] not in y:ex2=t
            if t==2048:assert op(x)==int(r[m+'opp2048'])
        serial,e,work,h,rng,ct=info()
        assert x==unpack(r[m+'final']) and y==list(map(int,r[m+'ids'].split()))
        assert [e,h,rng,ex1,ex2,op(x),ct['fwd'],ct['rev'],ct['inF'],ct['outF']]==[
            int(r[m+k]) for k in 'E hash rng exit1 exit2 opp fwd rev add lost'.split()]
        if not (ex1 and ex2):continue
        pairs={'fw':[],'vac':[]};high=op(x);best=(-1,-1)
        for i in region:
            for j in region:
                if not (i<j and depth(i)==depth(j) and x[i]!=x[j] and {x[i],x[j]}<={0,9,10}):continue
                xp=x.copy();xp[i],xp[j]=xp[j],xp[i]
                if energy(xp,range(64))!=e:continue
                pairs['fw' if x[i] and x[j] else 'vac'].append((i,j))
                if op(xp)>high:high=op(xp);best=(i,j)
        assert [len(pairs[u]) for u in ('fw','vac')]==[int(r[m+n]) for n in ('nF','nV')]
        for l in range(1,5):
            for mode in modes:
                p=m+str(l)+mode
                I=lambda name:int(r[p+name])
                i,j=I('x'),I('y')
                if mode=='best':assert (i,j)==best
                elif mode=='base':assert (i,j)==(-1,-1)
                elif pairs[mode]:assert (i,j) in pairs[mode]
                else:assert i==j==-1
                a=x.copy()
                if i>=0:a[i],a[j]=a[j],a[i]
                assert energy(a,range(64))==e and op(a)==I('opp')
                grid,keys,propose,get=world(bath,z+l,(a,y,serial))
                hits=need=first=allwork=0
                for t in range(1,4097):
                    ev=propose(t)
                    if not ev:continue
                    k,site,_,prev,u,helpers=ev
                    if k!=3 or prev>4 or site not in region or not helpers:continue
                    allwork+=1
                    if keys[site]<=old or not any(keys[v]>old for v in helpers):continue
                    hits+=1;first=first or t;need+=u>=forward_rate(len(helpers)-1)
                _,_,_,h,rng,ct=get()
                assert [hits,need,first,allwork,h,rng,ct['fwd']-ct['rev'],ct['inF'],ct['outF']]==[I(k) for k in 'n need first all hash rng net in out'.split()]
                nbranch+=1
    return seed,bath,win,nbranch
if __name__=='__main__':
    assert __debug__
    plans={}
    for r in rows():
        # First eligible and first both-exited with a positive control for two seeds per bath.
        s=int(r['seed']);bath=int(r['bath'])
        if s>12645002:break
        plans.setdefault((s,bath,0),r)
        if r['KbestX'] not in ('','-1') and r['DbestX']!='':plans.setdefault((s,bath,1),r)
    unique={(r['seed'],r['bath'],r['win']):r for r in plans.values()}
    assert len(plans)==8
    with ProcessPoolExecutor(max_workers=8) as pool:
        for row in pool.map(inspect,unique.values()):print('PASS',*row,flush=True)
