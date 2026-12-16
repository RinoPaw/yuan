"""Independent Python verification of the selected paired histories, including rare positive endpoints."""
import csv, math
from pathlib import Path
base=Path(__file__).resolve().parent
def load(name):
    with (base / ('yuan_direction_'+name+'.csv')).open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))
def check(arm):
    seed=12613001
    cases=[{k:int(v) for k,v in row.items()} for row in load('pair_12613001_'+str(arm))]
    select=next(r for r in cases if r['second_open'] and not r['second_closed'])
    batch=[r for r in cases if r['tick']==select['tick'] and r['repeat'] in (0,1,select['repeat'])]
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

    def simulate(tickmax,actor=0,prior=0):
        nonlocal state,idx,energy,budget,serial
        first=second=fwd=rev=0
        closed={actor,prior}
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
            if u>=mult*math.exp(min(0.,(w-delta)/20)):
                for h,v in old.items():g[h]=v
                continue
    
            idx+=1;energy+=delta;budget+=w
            if m==0:tag[j],tag[i]=tag[i],0
            if m==4:
                if 1<=g[i]<=4:serial+=1;tag[i]=serial
                else:tag[i]=0
    
            if m==3:
                fwd+=int(z<=4);rev+=int(z>=5)
                if actor and z<=4 and actor in upstream and tag[i] not in closed:
                    if not first:
                        first=t;actor=tag[i];closed.update(upstream);closed.add(actor)
                    else:
                        second=t;actor=0
            if m in (2,3) and z>4 and actor==tag[i]:actor=0
        return first,second,int(bool(actor)),fwd,fwd-rev
    simulate(select['tick'])
    i=select['site']
    assert tag[i]==select['B'] and 5<=g[i]<=8
    ref=partial(range(64));assert ref==energy
    choices={}
    for j,d in nbr[i].items():
        if 1<=g[j]<=4 and (g[j]-1)%4!=nbr[j][i]:
            choices[any(g[h]==9 for h in nbr[j])]=d
    assert len(choices)==2
    original=g[:],tag[:],serial
    for row in batch:
        for s in ['open','closed']:
            g[:],tag[:],serial=original
            g[i]=5+choices[s=='closed']
            assert partial(range(64))==ref
            assert [tag[k] for k in nbr[i] if 5<=g[k]<=8 and touches(i,k)]==[row['A']]
            state=row['rng']
            obs=simulate(8192,row['B'],row['A'])
            aim=tuple(row[x+'_'+s] for x in ('first','second','unfinished','fwd','net'))
            assert obs==aim,(obs,aim)
    print('PASS',arm,'start',select['tick'],'both orientations for repeats',[r['repeat'] for r in batch])
if __name__=='__main__':
    check(1);check(3)

