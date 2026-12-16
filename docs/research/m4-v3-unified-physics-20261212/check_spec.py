"""Static conformance checker of proposed V3 P1 revision 0.1. No dynamics."""
import itertools as it
import json, math
from pathlib import Path
from collections import Counter
D=((1,0),(0,-1),(-1,0),(0,1))
def neighbors(L):
    return tuple(tuple((y+dy)*L+x+dx if 0<=x+dx<L and 0<=y+dy<L else -1 for dx,dy in D) for y in range(L) for x in range(L))
def mat(s): return 1<=s<=8
def act(s): return 5<=s<=8
def res(s): return s in (9,10)
def exposed(s,d): return mat(s) and (s-1)%4!=d
def contact(a,b,d): return exposed(a,d) and exposed(b,(d+2)%4)
def site(s): return 12 if act(s) else -4 if s==10 else 0
def pair(a,b,d,selective=False):
    if mat(a) and mat(b): return -3-(13+12*(act(a) and act(b)) if contact(a,b,d) else 0)
    if (mat(a) and res(b)) or (mat(b) and res(a)):
        return -2+6*int(selective and ((act(a) and b==10 and exposed(a,d)) or (act(b) and a==10 and exposed(b,(d+2)%4))))
    return 0
def counts(x): return (sum(map(mat,x)),x.count(9),x.count(10),sum(map(act,x)))
def energy(x,edges,selective=False): return sum(map(site,x))+sum(pair(x[i],x[j],d,selective) for i,j,d in edges)
def local_delta(x,y,edges,selective=False):
    changed={i for i,(a,b) in enumerate(zip(x,y)) if a!=b}
    return sum(site(y[i])-site(x[i]) for i in changed)+sum(pair(y[i],y[j],d,selective)-pair(x[i],x[j],d,selective) for i,j,d in edges if i in changed or j in changed)
def channels(x,ns,L,mode):
    # (slot, anchor, option), target, inverse channel, integer proposal weight / (6*N*84)
    def change(*items):
        y=list(x)
        for i,s in items:y[i]=s
        return tuple(y)
    for i,s in enumerate(x):
        for d,j in enumerate(ns[i]):
            if j<0:continue
            if s and x[j]==0:yield (0,i,d),change((i,0),(j,s)),(0,j,(d+2)%4),21
            if mat(s) and ((not act(s) and x[j]==9) or (act(s) and x[j]==10)):
                yield (3,i,d),change((i,s-4 if act(s) else s+4),(j,9 if act(s) else 10)),(3,i,d),21
        if mat(s):
            for o in range(4):
                t=(5 if act(s) else 1)+o
                if t!=s:yield (1,i,o),change((i,t)),(1,i,(s-1)%4),21
            yield (2,i,0),change((i,s-4 if act(s) else s+4)),(2,i,0),84
        if -1 in ns[i]:
            for b,t in enumerate((1,2,3,4,9,10)):
                if s==0:yield (4,i,b),change((i,t)),(4,i,6),12
                elif s==t:yield (4,i,6),change((i,0)),(4,i,b),12
        if mode==0:continue
        for df,j in enumerate(ns[i]):
            for dv,k in enumerate(ns[i]):
                if df==dv or min(j,k)<0:continue
                key=(5,i,4*df+dv)
                if 1<=s<=4 and x[j]==9 and x[k]==0:
                    y=change((i,s+4),(j,10)) if mode==1 else change((i,10),(j,0),(k,s+4))
                elif mode==1 and act(s) and x[j]==10 and x[k]==0:y=change((i,s-4),(j,9))
                elif mode==2 and s==10 and x[j]==0 and act(x[k]):y=change((i,x[k]-4),(j,9),(k,0))
                else:continue
                yield key,y,key,7

def audit():
    L=2;ns=neighbors(L);edges=[(i,j,d) for i in range(L*L) for d,j in enumerate(ns[i]) if j>=0 and d in (0,3)]
    states=list(it.product(range(11),repeat=L*L)); en={x:energy(x,edges) for x in states}; sel={x:energy(x,edges,True) for x in states}; co={x:counts(x) for x in states}; den=6*L*L*84
    summary={}
    for mode in range(3):
        ch={x:dict((key,(y,rev,w)) for key,y,rev,w in channels(x,ns,L,mode)) for x in states}; hist=Counter(); maxmass=0; maxratio=0.; maxeq=0.; checked=0
        for x,items in ch.items():
            mass=sum(w for y,rev,w in items.values());assert mass<=den;maxmass=max(maxmass,mass)
            for key,(y,rev,q) in items.items():
                assert x!=y and ch[y][rev]==(x,key,q)
                slot=key[0];dm,df,dw,da=(b-a for a,b in zip(co[x],co[y]));hist[slot]+=1
                if slot==4:assert abs(dm)+abs(df)+abs(dw)==1 and da==0
                elif slot in (3,5):assert dm==0 and df==-da and dw==da and abs(da)==1
                elif slot==2:assert (dm,df,dw)==(0,0,0) and abs(da)==1
                else:assert (dm,df,dw,da)==(0,0,0,0)
                if slot==5 and mode==2:assert sum(mat(a)!=mat(b) for a,b in zip(x,y))==2 and sum(a!=b for a,b in zip(x,y))==3
                variants=((False,False),(False,True),(True,False)) if mode==2 else ((False,False),)
                for barrier,selective in variants:
                    E=sel if selective else en;de=E[y]-E[x];assert de==local_delta(x,y,edges,selective);assert -de==local_delta(y,x,edges,selective)
                    K=sum(contact(x[i],x[j],d)!=contact(y[i],y[j],d) for i,j,d in edges) if barrier else 0
                    B=.3*K
                    for mf,mw in ((6,6),(24,-12)):
                        work=(-20*dm+mf*df+mw*dw) if slot==4 else 0
                        z=(de-work)/20
                        a=-B+min(0.,-z);b=-B+min(0.,z);assert math.exp(a)>0 and math.exp(b)>0
                        maxratio=max(maxratio,abs(a-b+z));assert abs(a-b+z)<=1e-12
                        if mf==mw:
                            # compare log grand-canonical unnormalized edge flows; no underflow.
                            gx=(E[x]+20*co[x][0]-6*(co[x][1]+co[x][2]))/20
                            gy=(E[y]+20*co[y][0]-6*(co[y][1]+co[y][2]))/20
                            eq=abs((-gx+a)-(-gy+b));maxeq=max(maxeq,eq);assert eq<=1e-12
                        checked+=1
        summary[f'C{mode}']={'states':len(states),'directed_channels':sum(hist.values()),'channels_by_slot':dict(sorted(hist.items())),'max_proposal_mass':maxmass/den,'rate_ratio_checks':checked,'max_log_ratio_residual':maxratio,'max_eq_log_flow_residual':maxeq}
    # 3x3 full local geometry templates, all orientations, both event directions.
    ns=neighbors(3);hist=Counter()
    for i in range(9):
        for df,j in enumerate(ns[i]):
            for dv,k in enumerate(ns[i]):
                if df==dv or min(j,k)<0:continue
                typ='straight' if (df-dv)%4==2 else 'bent'
                for o in range(4):
                    x=[0]*9;x[i]=1+o;x[j]=9;x=tuple(x)
                    key=(5,i,4*df+dv);f={a:(b,c,d) for a,b,c,d in channels(x,ns,3,2)}[key];y,rev,w=f
                    assert {a:(b,c,d) for a,b,c,d in channels(y,ns,3,2)}[rev]==(x,key,w)
                    hist[typ]+=1
    summary['3x3_templates']={'forward_reverse_pairs':sum(hist.values()),'by_geometry':dict(hist)}
    return summary
if __name__=='__main__':
    r=audit();print(json.dumps(r,indent=2));Path(__file__).with_name('results.json').write_text(json.dumps(r,indent=2)+'\n')
