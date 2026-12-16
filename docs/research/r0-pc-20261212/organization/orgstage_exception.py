"""Python replay E/F, based on earlier local Python reference."""
from orgstage_stats import read
from collections import Counter
import math
def check(arm):
    seed=12632006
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
        B=0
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
            if u>=mult*math.exp(min(0.,(w-delta)/20)):
                for h,v in old.items():g[h]=v
                continue
    
            idx+=1;energy+=delta;budget+=w
            if m==0:tag[j],tag[i]=tag[i],0
            if m==4:
                if B and tag[i]==B:counts['exit']=t
                if 1<=g[i]<=4:serial+=1;tag[i]=serial
                else:tag[i]=0
    

            return m,i,j,z
    for t in range(400000+5*262144):step(t)
    start=serial
    actors={tag[i] for i in range(64) if 5<=g[i]<=8}
    live=[actors.copy() for _ in range(3)]
    source={i:(-1,set()) for i in range(64) if g[i]==9}
    meta=[r for r in read('finale_'+str(seed)+'_'+str(arm)) if r['window']=='5' and int(r['model'])<3]
    tally=Counter()
    path=[(0,len(live[2]),0)]
    off=0
    for t in range(1,262145):
        e=step(t)
        if e:
            k,i,j,z=e
            if k==0 and i in source:source[j]=source.pop(i)
            if k==4:
                if g[i]==9:source[i]=(0,set())
                else:source.pop(i,None)
            if k in (2,3):
                if z>4:
                    if k==3:
                        tally['rev']+=1
                        source[j]=(tag[i],{m for m in [1,2] if tag[i] in live[m]})
                    for x in live:x.discard(tag[i])
                else:
                    donor,flags=source.pop(j) if k==3 else (-2,set())
                    if k==3:
                        tally['fwd']+=1
                        tally['stock' if donor==-1 else 'fresh' if donor==0 else 'self' if donor==tag[i] else 'other']+=1
                    nbids={tag[h] for h in nbr[i] if 5<=g[h]<=8 and touches(i,h)}
                    for m,x in enumerate(live):
                        if x&nbids or (m in flags and (m==2 or tag[i]!=donor)):x.add(tag[i])
        if e:
            a=len(live[2]);b=sum(2 in flags for owner,flags in source.values())
            if (a,b)!=path[-1][1:]:
                path.append((t,a,b))
                if t>=65000: print('tick, active, fuel, type, site, neighbor, previous state, actor:',t,a,b,k,i,j,z,tag[i])
            if not a+b and not off:off=t
        if t==65536:
            print('state', "".join("0123456789a"[v] for v in g),tag)
            print('marked positions / donor',[(loc,d,d in tag) for loc,(d,fs) in source.items() if 2 in fs])
            print('last changes',path[-4:])
        if t in (2048,8192,32768,65536,262144):
            assert energy==partial(range(64))
            for m in range(3):
                row=next(r for r in meta if int(r['lag'])==t and int(r['model'])==m)
                out=dict(tally,marked=len(live[m]),newactive=sum(v>start for v in live[m]),pending=sum(m in b for _,b in source.values()))
                for name,val in out.items():assert int(row[name])==val,(arm,t,m,name,val,row[name])


    print('first final extinction',off,'last time an active tag was present',max(path[i+1][0]-1 for i,x in enumerate(path[:-1]) if x[1]))
    print('PASS, drive 12632006 window index 5, 3 observed models, 5 checkpoints')
if __name__=='__main__':check(1)

