"""C: independent recomputation of one prefix per bath, all five arms, through 2048 ticks."""
from pathlib import Path
import math,csv
base=Path(__file__).resolve().parent
def check(arm):
    seed=12623001
    rows=list(csv.DictReader((base/f'autonomy_C_{seed}_{arm}.csv').open()))
    kind=-1;B=0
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

    def simulate(tickmax):
        nonlocal energy,state,serial,budget,idx
        fwd=rev=0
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
    

            if m==3:
                fwd+=z<=4
                rev+=z>=5
        return fwd,rev
    simulate(400000)
    assert energy==partial(range(64))
    g0,t0,s0,e0=g[:],tag[:],serial,energy
    z=(seed<<34)|(arm<<30)|(400000<<6)|11
    def level(i):return min(i//8,i%8,7-i//8,7-i%8)
    def contact_set():
        return {(i,j) for i in range(64) for j in nbr[i] if j>i and touches(i,j)}
    def measure():
        mm=mr=0
        for i in range(64):
            if tag[i]:
                mm+=sum(bool(tag[j]) for j in nbr[i])
                mr+=sum(g[j]>=9 for j in nbr[i])
        links=contact_set()
        return mm,mr,len(links),sum(g[i]>=5 and g[j]>=5 for i,j in links)
    def scramble(variant):
        nonlocal state
        state=z+variant-1
        m0=measure();accepted=0
        for _ in range(8192):
            key=draw()
            i=key%64;j=(key>>6)%64
            x,y=g[i],g[j]
            if variant!=2 and level(i)!=level(j):continue
            if variant==2:
                if not (1<=x<=4 and 1<=y<=4 and x!=y):continue
                g[i],g[j]=y,x
            if variant==3:
                if not (1<=x<=4 and y==0):continue
                g[i],g[j]=y,x
                tag[i],tag[j]=tag[j],tag[i]
            if variant==4:
                if not (5<=x<=8 and 1<=y<=4):continue
                g[i],g[j]=x-4,y+4
            if measure()!=m0:
                if variant==3:tag[i],tag[j]=tag[j],tag[i]
                g[i],g[j]=x,y
            else:accepted+=1
        return accepted
    groups=[[j for j in range(64) if t0[j] and level(j)==q] for q in range(4)]
    def weighted(vals):
        num=den=0.
        for block in groups:
            hi=[vals[j] for j in block if g0[j]>=5];lo=[vals[j] for j in block if g0[j]<=4]
            if not hi or not lo:continue
            wt=len(hi)*len(lo)/len(block);den+=wt
            num+=wt*(sum(hi)/len(hi)-sum(lo)/len(lo))
        return num/den
    for k in range(5):
        g[:],tag[:],serial=g0,t0,s0
        if 1<=k<=3:g[:]=[x-4 if 5<=x<=8 else x for x in g]
        if k==3:scramble(2)
        before=g[:]
        dose=scramble(k) if k>=2 else 0
        switched=sum(x!=y for x,y in zip(before,g))
        state=z;energy=partial(range(64))
        fwd,rev=simulate(2048)
        aim=next(x for x in rows if int(x['t'])==400000 and int(x['u'])==2048 and int(x['kind'])==k)
        for col,val in dict(accepted=dose,changed=switched,E=energy,fwd=fwd,rev=rev,survivors=sum(0<x<=s0 for x in tag),Y=weighted([5<=x<=8 for x in g]),K=weighted([sum(touches(i,j) for j in nbr[i]) for i in range(64)])).items():
            assert abs(float(aim[col])-val)<1e-9,(col,aim[col],val)
    print('PASS C',arm,seed,400000,'5 branches through 2048')
for arm in [1,3]:check(arm)

