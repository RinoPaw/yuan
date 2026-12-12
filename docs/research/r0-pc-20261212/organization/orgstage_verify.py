"""Independent coordinate BFS, configuration and fresh resource checks for D."""
from orgstage_stats import read
import math,collections
def verify(arm):
    seed=12631001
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


    def flood(j):
        bag={j};todo=[j]
        assert not 1<=g[j]<=8
        for x in todo:
            for v in nbr[x]:
                if not 1<=g[v]<=8 and v not in bag:
                    bag.add(v);todo.append(v)
        return bag
    def isopen(nodes):
        return any(len(nbr[x])<4 for x in nodes)
    def swap(i,j):
        g[i],g[j]=g[j],g[i];tag[i],tag[j]=tag[j],tag[i]
    def switch(i,j):
        comp=flood(j);out=[]
        for x in nbr[i]:
            if g[x]:continue
            swap(i,x);other=flood(j);swap(i,x)
            if isopen(comp)!=isopen(other):
                t='H' if isopen(comp) else 'G'
                out.append((t,x,(other if t=='H' else comp)-{x,i}))
        return out
    def replay(row,snap):
        nonlocal state,serial,energy,idx,budget
        col=lambda x:int(row[x])
        I,J,V,B=map(col,['i','j','v','B'])
        arm2=col('arm')
        if arm2==3:swap(I,V)
        if arm2 in [1,2]:g[I]-=4
        if arm2==2:g[J]=9
        state=col('z');energy=partial(range(64));budget=0
        assert energy==col('dx')+col('E0')
        counts=collections.Counter()
        region={i for i in range(64) if (1<<i)&col('R')};fresh=set()
        for t in range(1,16385):
            # Before each next proposal score the preceding post-step state.
            if t>1:
                risk=isopen(flood(J)) if not 1<=g[J]<=8 else False
                for stop in [512,2048,16384]:
                    if t-1<=stop:counts['port'+str(stop)]+=risk
                if t-1<=2048:counts['at_i']+=tag[I]==B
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
    

            if m==0:
                if i in fresh:
                    fresh.remove(i);fresh.add(j)
                    if j in region and not counts['arrival']:counts['arrival']=t
                    if j==J and not counts['at_j']:counts['at_j']=t
                if i==I and j==V and tag[j]==B and not counts['moved']:counts['moved']=t
            elif m==4:
                if i in fresh:fresh.remove(i);counts['leave']+=1
                if g[i]==9:fresh.add(i);counts['inject']+=1
            elif m==3:
                counts['forward' if z<=4 else 'reverse']+=1
                if j in fresh:
                    counts['react']+=1;fresh.remove(j)
                    if j not in region:continue
                    counts['used']+=1
                    for key in ['used_at','other_use' if tag[i]!=B else 'same_use']:
                        counts[key]=counts[key] or t
                    if upstream and any(knd==row['type'] for knd,_,_ in switch(i,j)):
                        counts['num_repeat']+=1
                        counts['repeat_at']=counts['repeat_at'] or t
                        if tag[i]!=B:counts['replace_at']=counts['replace_at'] or t
        counts['port16384']+=isopen(flood(J)) if not 1<=g[J]<=8 else False
        counts['E']=energy;counts['work_bath']=budget;counts['heat']=energy-col('dx')-col('E0')-budget
        assert energy==partial(range(64))
        for name in 'port512 port2048 port16384 at_i moved exit inject leave react arrival at_j used_at used other_use same_use repeat_at replace_at num_repeat forward reverse E work_bath heat'.split():
            assert counts[name]==col(name),(name,counts[name],col(name),row)
    n=trials=0;seen=set()
    for sd in range(seed,seed+32):
        snaps=list(read(f'prefix_{sd}_{arm}'))
        for num,r in enumerate(read(f'case_{sd}_{arm}')):
            if num%64==0:
                snap=snaps[num//64];g[:]=map(lambda x:int(x,16),snap['state']);tag[:]=map(int,snap['ids'].split());serial=int(snap['serial'])
                i,j,v=(int(r[k]) for k in ['i','j','v'])
                assert partial(range(64))==int(r['E0']) and tag[i]==int(r['B'])
                assert g[j]==10 and 5<=g[i]<=8 and j in nbr[i]
                assert sum(touches(i,x) and 5<=g[x]<=8 for x in nbr[i])==int(r['n'])>0
                alts=switch(i,j)
                assert len(alts)==int(r['multi']) and alts[0][:2]==(r['type'],v) and sum(1<<x for x in alts[0][2])==int(r['R'])
                n+=1
            key=(r['type'],'repeat' if int(r['repeat_at']) else 'use' if int(r['used_at']) else 'other')
            if key not in seen and (key[1]!='other' or int(r['arm'])==0):
                seen.add(key);pick=(sd,r['t'],r['rep'])
            if (sd,r['t'],r['rep'])==pick:
                g[:]=map(lambda x:int(x,16),snap['state']);tag[:]=map(int,snap['ids'].split());serial=int(snap['serial'])
                replay(r,snap);trials+=1
    print('bath',arm,'BFS and energy verified',n,'individual continuations verified',trials,sorted(seen))
if __name__=='__main__':
    verify(1);verify(3)

