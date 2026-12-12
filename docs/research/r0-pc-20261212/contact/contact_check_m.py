"""Python replay contact intervention, based on earlier local Python reference."""
from contact_stats import read
from collections import Counter
import math
def check(arm,study='j',seed0=12642001,N=64):
    seed=seed0
    g=[0]*64
    tag=[0]*64
    idx=serial=energy=budget=0
    mask=2**64-1
    state=seed
    def draw():
        nonlocal state
        state=(state+0x9e3779b97f4a7c15)&mask
        x=state
        for r,m in [(30,0xbf58476d1ce4e5b9),(27,0x94d049bb133111eb)]:
            x=((x^(x>>r))*m)&mask
        return x^(x>>31)
    nbr={}
    for i in range(64):
        r,c=divmod(i,8)
        nbr[i]={8*y+x:d for d,(y,x) in enumerate([(r,c+1),(r-1,c),(r,c-1),(r+1,c)]) if 0<=x<8 and 0<=y<8}
    dirs=[[next((j for j,d in nbr[i].items() if d==k),-1) for k in range(4)] for i in range(64)]
    def touches(i,j):
        return 1<=g[i]<=8 and 1<=g[j]<=8 and (g[i]-1)%4!=nbr[i][j] and (g[j]-1)%4!=nbr[j][i]
    def partial(nodes):
        e=sum(12 if 5<=g[z]<=8 else -4 if g[z]==10 else 0 for z in nodes)
        for i in nodes:
            for j in nbr[i]:
                if j in nodes and j<i:continue
                a,b=sorted((g[i],g[j]))
                if a==0 or a>8:continue
                if b>=9:e-=2
                else:
                    e-=3
                    if touches(i,j):e-=25 if a>=5 else 13
        return e


    def step(t):
        nonlocal idx,state,energy,budget,serial
        for _ in [1]:
            a=draw()
            b=draw()
            while b<2:b=draw()
            u=(draw()>>11)*2.**-53
            i,k,d=a%64,(a//64)%8,(a//512)%4
            j=dirs[i][d]
            z=g[i]
            if k==0 and j>=0 and z and not g[j]:m=0;change={i:0,j:z}
            elif k==1 and 1<=z<=8 and (z-1)%4!=d:m=1;change={i:1+d+4*(z>4)}
            elif k==2 and 1<=z<=8:m=2;change={i:1+(z+3)%8}
            elif k in (3,4,5,6) and j>=0 and ((1<=z<=4 and g[j]==9) or (5<=z<=8 and g[j]==10)):
                m=3
                change={i:1+(z+3)%8,j:19-g[j]}
            elif k==7 and len(nbr[i])<4 and z in (0,1,2,3,4,9,10):
                proposed=[0,1,2,3,4,9,10][b%7]
                if bool(proposed)==bool(z):continue
                m=4;change={i:proposed}
            else:continue
            mult=1.
            if m==3:
                upstream={tag[h] for h in nbr[i] if 5<=g[h]<=8 and touches(i,h)}
                mult=(len(upstream)+1)/4
            w=0 if m!=4 else (-1 if z else 1)*({9:24,10:-12} if arm==1 else {9:6,10:6}).get(z or change[i],-20)
            old={h:g[h] for h in change}
            pre=partial(change)
            for h,v in change.items():g[h]=v
            delta=partial(change)-pre
            accept=u<mult*math.exp(min(0.,(w-delta)/20))
            if t<=2048 and m==3 and (not (mode) and i==T and j==F):
                counts['eligible']+=1;counts['refused']+=accept;accept=False
            if not accept:
                for h,v in old.items():g[h]=v
                continue
    
            idx+=1;energy+=delta;budget+=w
            if m==0:tag[j],tag[i]=tag[i],0
            if m==4:
                if tag[i]==idI:counts['igone']=t
                if tag[i]==idT:counts['tgone']=t
                if 1<=g[i]<=4:serial+=1;tag[i]=serial
                else:tag[i]=0
    

            return m,i,j,z
    def active(v):return 5<=g[v]<=8
    def support(v):return sum(active(h) and touches(h,v) for h in nbr[v])
    def depth(v):return min(v//8,v%8,7-v//8,7-v%8)
    def candidates():
        for i in range(64):
            if not active(i) or not depth(i):continue
            poss=[v for v in nbr[i] if depth(v) and 1<=g[v]<=4 and touches(i,v)]
            fuels={v:[x for x in nbr[v] if g[x]==9] for v in poss}
            for t in poss:
                if len(fuels[t])!=1 or not depth(fuels[t][0]):continue
                for c in poss:
                    if not fuels[c] and depth(t)==depth(c) and support(t)==support(c):
                        yield i,t,c,fuels[t][0],nbr[i][t],nbr[i][c],support(t)
    def load(s):
        g[:]=map(lambda x:int(x,16),s['state']);tag[:]=map(int,s['ids'].split())
        assert all(bool(a)==(1<=b<=8) for a,b in zip(tag,g))
        assert len(set(tag)-{0})==sum(bool(x) for x in tag)
        assert partial(range(64))==int(s['E']) and g.count(9)==int(s['F'])
    total=0
    for seed in range(12643001,12643065):
        for d in read(f'm_starts_{seed}_{arm}'):
            load(d)
            cand=list(candidates())
            assert len(cand)==int(d['n']) and cand[(seed+int(d['frame']))%len(cand)]==tuple(int(d[n]) for n in 'i t c f dt dc support'.split())
            total+=1
    print("M all starts verified",arm,total)
    examples=list(read('m_examples'))
    options=[r for r in examples if r['bath']==str(arm)]
    ex=max(options,key=lambda r:(int(r['linked']),int(r['wide']),int(r['success'])))
    lab=ex['seed']+'_'+str(arm)
    snap=next(r for r in read('m_starts_'+lab) if r['frame']==ex['frame'])
    for m in ('0','3'):
        rec={int(r['u']):r for r in read('m_long_'+lab) if r['z']==ex['z'] and r['mode']==m}
        assert len(rec)==4
        load(snap)
        I,T,F,mode=map(int,(snap['i'],snap['t'],snap['f'],m))
        idI,idT=tag[I],tag[T];g[I]=5+nbr[I][T]
        serial=initial=int(snap['serial'])
        energy=partial(range(64));budget=0;state=int(ex['z']);counts=Counter()
        outside=set();lineage=set();events='adopt both afterT success linked wide newF adoptLinked bothLinked'.split()
        for t in range(1,262145):
            event=step(t)
            if event:
                k,i,j,z=event
                if k==0 and i in outside:outside.remove(i);outside.add(j)
                if k==4:
                    if g[i]==9:outside.add(i);counts['inF']+=1
                    if z==9:outside.discard(i);counts['outF']+=1
                if k in (0,1,4):
                    if t<=2048 and not counts['recover'] and tag[I]==idI and tag[T]==idT and touches(I,T):
                        counts['recover']=t;lineage={idI,idT}
                    if counts['recover'] and not counts['wideLost']:
                        edges=[{tag[v],tag[h]} for v in (I,T) for h in nbr[v] if touches(v,h)]
                        fresh=set()
                        for _ in range(4):
                            for pair in edges:
                                if pair & (lineage|fresh):fresh.update(pair)
                        lineage=fresh
                        if not edges:counts['wideLost']=t
                        if not lineage and not counts['chainLost']:counts['chainLost']=t
                if k==3:
                    up=z<=4;counts['fwd' if up else 'rev']+=1
                    if up and t>2048 and i==T and tag[T]>initial and active(I) and touches(I,T):
                        counts['adopt']+=1;counts['afterT']+=bool(counts['tgone'])
                        counts['adoptLinked']+=tag[T] in lineage
                        if tag[I]>initial:
                            counts['both']+=1;counts['bothLinked']+=tag[T] in lineage
                            if counts['igone'] and counts['tgone']:
                                counts['success']+=1;counts['linked']+=tag[T] in lineage
                                counts['wide']+=bool(counts['recover'] and not counts['wideLost']);counts['newF']+=j in outside
                    outside.discard(j)
            if t in rec:
                row=rec[t]
                for key in events+' recover chainLost wideLost igone tgone inF outF fwd rev'.split():
                    assert counts[key]==int(row[key]),(t,key,counts[key],row[key])
                assert int(row['E'])==energy==partial(range(64)) and state==int(row['rng']) and budget==int(row['bathwork'])
                for key in events:counts[key]=0
        print('M independent replay passed',arm,ex['z'],mode,counts['chainLost'],counts['wideLost'])
if __name__=='__main__':check(1);check(3)

