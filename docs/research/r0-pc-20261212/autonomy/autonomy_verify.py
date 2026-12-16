"""Independent ID-set validation. Python 3.10+, standard library."""
import csv, math
from pathlib import Path
base=Path(__file__).resolve().parent
def load(name):
    with (base/('autonomy_'+name+'.csv')).open() as f:
        return [{k:int(v) for k,v in r.items()} for r in csv.DictReader(f)]
def check(test,arm):
    isA=test=='A'
    seed=12621001 if isA else 12622001
    rows=load(f'{test}_{seed}_{arm}')
    point=rows[0]['t'] if isA else next(r['t'] for r in rows if r['tagged'])
    sample=[r for r in rows if r['t']==point]
    if not isA:
        rr=next(r['rep'] for r in sample if r['tagged'])
        sample=[r for r in sample if r['rep'] in {0,rr}]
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

    def simulate(tickmax,kind=-1,B=0,A=0,center=-1):
        nonlocal state,idx,energy,budget,serial
        fwd=rev=0
        broad={tag[i] for i in range(64) if 5<=g[i]<=8} if isA else {B}
        narrow=broad.copy();orig=broad.copy();seen=set();serial0=serial
        off=gone=direct=op=exact=done=fresh=after=marked=fmark=late=count=0
        extinct=thin=orgtime=-1 if broad else 0
        def ready(v):
            return 1<=g[v]<=4 and any(g[j]==9 for j in nbr[v])
        def central(v):
            return 2<=v//8<=5 and 2<=v%8<=5
        for t in range(1,tickmax+1):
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
            elif k==7 and kind!=3 and len(nbr[i])<4 and z in (0,1,2,3,4,9,10):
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
            if u>=mult*math.exp(min(0.,(w-delta)/20)):
                for h,v in old.items():g[h]=v
                continue
    
            idx+=1;energy+=delta;budget+=w
            if m==0:tag[j],tag[i]=tag[i],0
            if m==4:
                if B and tag[i]==B:gone=t
                if 1<=g[i]<=4:serial+=1;tag[i]=serial
                else:tag[i]=0
    
            if kind<0:continue
            if m in (2,3):
                ident=tag[i]
                if m==3:
                    fwd+=int(z<=4);rev+=int(z>4)
                if z>4:
                    if B and ident==B and not off:off=t
                    for group in (orig,broad,narrow,seen):group.discard(ident)
                    if not broad and extinct<0:extinct=t
                    if not narrow and thin<0:thin=t
                    if not orig and orgtime<0:orgtime=t
                else:
                    neigh=[v for v in nbr[i] if touches(i,v)]
                    sup={tag[v] for v in neigh if 5<=g[v]<=8}
                    if sup & broad:broad.add(ident)
                    if m==3 and sup & narrow:narrow.add(ident)
                    if not isA and m==3 and sup:
                        if B in sup and not off and ident!=A and not direct:direct=t
                        if seen & sup:done=1
                        if ident in [A,B] or abs(i//8-center//8)+abs(i%8-center%8)>2 or not any(ready(v) for v in neigh):continue
                        if t>8192:late=1
                        if off:
                            op=1;count+=1;seen.add(ident)
                            if ident>serial0:fresh=1
                            if gone:after=1
                            if ident in broad:marked=1
                            if ident in narrow:fmark=1
                            if len(nbr[i])==4 and len(sup)==1:
                                passive=[v for v in nbr[i] if 1<=g[v]<=4 and (g[v]-1)%4!=nbr[v][i]]
                                if len(passive)==2 and len(neigh)==2 and sum(ready(v) for v in passive)==1:exact=1
        assert partial(range(64))==energy
        out=dict(E=energy,fwd=fwd,rev=rev)
        if isA:
            active=[v for v in range(64) if 5<=g[v]<=8]
            out.update(A=len(active),M=sum(x!=0 for x in tag),F=g.count(9),W=g.count(10),central=sum(central(v) for v in active),tagged=len(broad),fuel_tag=len(narrow),new_tagged=sum(h>serial0 for h in broad),extinct=extinct,fuel_extinct=thin,original_spells_gone=orgtime,newM=sum(x>serial0 for x in tag),AA=sum(touches(i,j) and j in active for i in active for j in nbr[i])//2,opps=sum(touches(i,j) and ready(j) for i in active for j in nbr[i]))
        else:
            out.update(direct=direct,off=off,exit=gone,op=op,exact=exact,done=done,fresh=fresh,after_exit=after,tagged=marked,fuel_tag=fmark,late=late,op_count=count,extinct=max(extinct,0))
        return out
    simulate(point)
    original=g[:],tag[:],serial
    runs=0
    for r in sample:
        if isA and r['u']!=65536:continue
        g[:],tag[:],serial=original
        if isA:
            state=(seed<<34)|(arm<<30)|(point<<6)|57
            k=r['kind']
            for i in range(64):
                if 5<=g[i]<=8 and (k>1 or (k==1 and 2<=i//8<=5 and 2<=i%8<=5)):g[i]-=4
            energy=partial(range(64));assert energy==r['E0']+r['external']
            vals=simulate(65536,k)
        else:
            i=r['i'];state=r['rng'];assert tag[i]==r['B']
            p={any(g[h]==9 for h in nbr[j]):d for j,d in nbr[i].items() if 1<=g[j]<=4 and (g[j]-1)%4!=nbr[j][i]}
            assert len(p)==2
            g[i]=5+p[not r['side']]
            energy=partial(range(64))
            vals=simulate(32768,0,r['B'],r['A'],i)
        for name,v in vals.items():assert v==r[name],(test,arm,point,name,v,r[name])
        runs+=1
    print('PASS',test,arm,seed,point,runs,'branches')
if __name__=='__main__':
    for arm in [1,3]:
        for test in 'AB':check(test,arm)

