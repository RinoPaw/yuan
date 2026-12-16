"""Python replay E/F, based on earlier local Python reference."""
from orgstage_stats import read
from collections import Counter
import math
def check(arm):
    seed=12632001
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
    seed=12635001
    snaps={r['t']:r for r in read('g2_origin_'+str(seed)+'_'+str(arm))}
    rows=list(read('g2_share_'+str(seed)+'_'+str(arm)))
    positive=next((r for r in rows if int(r['freshDonor']) and int(r['success'])),rows[-1])
    pairs={rows[0]['z'],positive['z'],next(r['z'] for r in rows if int(r['joint'])>0 and int(r['deferred'])>0),rows[-1]['z']}
    for row in rows:
        if row['u']!='32768' or row['z'] not in pairs:continue
        snap=snaps[row['t']]
        g[:]=map(lambda x:int(x,16),snap['state']);tag[:]=map(int,snap['ids'].split());serial=int(snap['serial'])
        I,R,S,id0=map(int,(row['i'],row['r'],row['s'],row['id']))
        assert tag[I]==id0 and g[R]==9 and g[S]==10 and R in nbr[I] and S in nbr[I]
        if int(row['share'])==0:g[R],g[S]=g[S],g[R];p=S
        else:p=R
        energy=partial(range(64));assert energy==int(row['E0'])
        budget=0;state=int(row['z']);ct=Counter()
        excluded={R,S};fresh=set();waiting={};baseID=serial
        for t in range(1,32769):
            e=step(t)
            if not e:continue
            k,i,j,z=e
            if k==0 and z>=9:
                for group in (excluded,fresh):
                    if i in group:group.remove(i);group.add(j)
                if i in waiting:waiting[j]=waiting.pop(i)
            if k==4:
                waiting.pop(i,None);fresh.discard(i);excluded.discard(i)
                if g[i]>=9:fresh.add(i)
            if k==3 and j not in excluded:
                if z>4 and tag[i]!=id0 and abs(i//8-I//8)+abs(i%8-I%8)<=2:
                    if sum(1<=g[v]<=4 for v in nbr[j])>=2 and not any(5<=g[v]<=8 for v in nbr[j]):
                        waiting[j]=tag[i],(id0 not in tag),t>8192;ct['opps']+=1
                elif z<=4 and j in waiting:
                    donor,gone,deferred=waiting.pop(j)
                    if tag[i] not in [donor,id0]:
                        ct['success']+=1;ct['freshUse']+=j in fresh;ct['freshDonor']+=donor>baseID
                        ct['afterGone']+=gone;ct['deferred']+=deferred;ct['joint']+=(gone and donor>baseID and j in fresh);ct['fromBuyer']+=donor==ct['who']
            if k==0 and i==p:p=j
            if k==4 and i==p:p=-1;ct['exit']=t
            if k==3:
                ct['fwd' if z<=4 else 'rev']+=1
                if j==p:
                    if z<=4:
                        ct['nf']+=1
                        if not ct['who']:ct['who']=tag[i];ct['first']=t
                        if tag[i]==id0 and ct['who']!=id0 and not ct['back']:ct['back']=t
                    else:ct['nr']+=1
        ct['E']=energy;ct['bathwork']=budget
        for key in 'fwd rev nf nr who first back exit E bathwork opps success freshUse freshDonor afterGone fromBuyer deferred joint'.split():assert int(row[key])==ct[key],(arm,key,ct[key],row[key])
    print('PASS G2',arm,seed,len(pairs)*2,'branches 32768 ticks')
if __name__=='__main__':check(1);check(3)

