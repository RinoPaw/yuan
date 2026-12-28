import itertools, json, math, os, platform, sys, time
from collections import Counter

L=2
N=L*L
QW={0:189,1:189,2:756,3:189,4:108,5:63,6:21}
D=8*N*84*9
MU={"EQ":(6,6),"DRIVE":(24,-12)}
LN2=math.log(2.0)

def nb(i,d,L):
    x,y=i%L,i//L
    x+=(1,0,-1,0)[d]; y+=(0,-1,0,1)[d]
    return y*L+x if 0<=x<L and 0<=y<L else -1

edges=[]; eid={}
for i in range(N):
    for d in (0,3):
        j=nb(i,d,L)
        if j>=0:
            e=len(edges); edges.append((i,j,d))
            eid[(i,d)]=(e,0); eid[(j,(d+2)%4)]=(e,1)
inc=[[] for _ in range(N)]; edir=[{} for _ in range(N)]
for e,(i,j,d) in enumerate(edges):
    inc[i].append(e); inc[j].append(e)
    edir[i][e]=d; edir[j][e]=(d+2)%4

def mat(s): return 1<=s<=8
def act(s): return 5<=s<=8
def cap(s,model):
    if model=="A": return 2+int(act(s))
    if model=="A2": return 2
    if model=="A3": return 3
    raise ValueError(model)
def contact(a,b,d):
    return mat(a) and mat(b) and (a-1)%4!=d and (b-1)%4!=(d+2)%4
def energy(g):
    e=sum(12 if act(s) else (-4 if s==10 else 0) for s in g)
    k=0
    for i,j,d in edges:
        a,b=g[i],g[j]
        if mat(a) and mat(b):
            c=contact(a,b,d)
            e += -3-(13+12*int(act(a) and act(b)) if c else 0)
            k += int(c)
        elif (mat(a) and b in (9,10)) or (a in (9,10) and mat(b)):
            e -= 2
    return e,k
def species(g):
    return (sum(mat(s) for s in g),sum(s==9 for s in g),sum(s==10 for s in g))
def occupancy(pairs):
    out=[set() for _ in range(N)]
    for e,p in enumerate(pairs):
        if p is None: continue
        i,j,d=edges[e]
        out[i].add(p[0]); out[j].add(p[1])
    return out
def decode(n):
    g=[0]*N
    for i in range(N-1,-1,-1): g[i]=n%11; n//=11
    return tuple(g)
def falling(v,d):
    z=1
    for k in range(d): z*=v-k
    return z

def propose(g,pairs,occ,model,key):
    a,i,o,u=key
    if not 0<=i<N: return None
    ng=list(g); np=list(pairs); rev=None
    if a==0:
        j=nb(i,o,L)
        if j<0 or g[i]==0 or g[j]!=0: return None
        if mat(g[i]) and occ[i]: return None
        ng[j]=g[i]; ng[i]=0
        rev=(0,j,(o+2)%4,0)
    elif a==1:
        s=g[i]
        if not mat(s): return None
        base=5 if act(s) else 1; ns=base+o
        if ns==s: return None
        for e in inc[i]:
            if pairs[e] is not None:
                x,y,d=edges[e]; other=y if x==i else x
                if not contact(ns,g[other],edir[i][e]): return None
        ng[i]=ns; rev=(1,i,s-base,0)
    elif a==2:
        s=g[i]
        if not mat(s): return None
        if act(s) and model=="A" and 2 in occ[i]: return None
        ng[i]=s-4 if act(s) else s+4
        rev=(2,i,0,0)
    elif a==3:
        j=nb(i,o,L)
        if j<0: return None
        s=g[i]
        if 1<=s<=4 and g[j]==9:
            ng[i]=s+4; ng[j]=10
        elif 5<=s<=8 and g[j]==10:
            if model=="A" and 2 in occ[i]: return None
            ng[i]=s-4; ng[j]=9
        else: return None
        rev=(3,i,o,0)
    elif a==4:
        s=g[i]
        if s==0 and 0<=o<6:
            ng[i]=o+1 if o<4 else (9 if o==4 else 10)
            rev=(4,i,6,0)
        elif o==6 and (1<=s<=4 or s in (9,10)):
            if mat(s) and occ[i]: return None
            ng[i]=0
            ro=s-1 if 1<=s<=4 else (4 if s==9 else 5)
            rev=(4,i,ro,0)
        else: return None
    elif a==5:
        if not 0<=o<16: return None
        df,dv=divmod(o,4)
        if df==dv: return None
        j,k=nb(i,df,L),nb(i,dv,L)
        if j<0 or k<0: return None
        s=g[i]
        if 1<=s<=4 and g[j]==9 and g[k]==0:
            if occ[i]: return None
            ng[i]=10; ng[j]=0; ng[k]=s+4
        elif s==10 and g[j]==0 and 5<=g[k]<=8:
            if occ[k]: return None
            ng[i]=g[k]-4; ng[j]=9; ng[k]=0
        else: return None
        rev=(5,i,o,0)
    elif a==6:
        d=o
        if not (0<=d<4 and 0<=u<9): return None
        z=eid.get((i,d))
        if z is None: return None
        e,flip=z; x,y,ed=edges[e]
        if not contact(g[x],g[y],ed): return None
        p=pairs[e]; aa,bb=divmod(u,3)
        other=y if flip==0 else x
        if p is None:
            if aa>=cap(g[i],model) or bb>=cap(g[other],model): return None
            if aa in occ[i] or bb in occ[other]: return None
            np[e]=(aa,bb) if flip==0 else (bb,aa)
        else:
            actual=(p[0],p[1]) if flip==0 else (p[1],p[0])
            if actual!=(aa,bb): return None
            np[e]=None
        rev=(6,i,d,u)
    else: return None
    return (tuple(ng),tuple(np),rev,QW[a])

def candidates(g):
    for i,s in enumerate(g):
        if s:
            for d in range(4):
                j=nb(i,d,L)
                if j>=0 and g[j]==0: yield (0,i,d,0)
        if mat(s):
            for o in range(4): yield (1,i,o,0)
            yield (2,i,0,0)
            for d in range(4): yield (3,i,d,0)
        if s==0:
            for o in range(6): yield (4,i,o,0)
        elif 1<=s<=4 or s in (9,10):
            yield (4,i,6,0)
        for df in range(4):
            for dv in range(4):
                if df!=dv: yield (5,i,df*4+dv,0)
    for e,(i,j,d) in enumerate(edges):
        if contact(g[i],g[j],d):
            for anchor,dd in ((i,d),(j,(d+2)%4)):
                for u in range(9): yield (6,anchor,dd,u)

def check_cycle(model,bath):
    g=(0,0,0,0); pairs=(None,)*len(edges)
    path=[(4,0,0,0),(4,1,4,0),(3,0,0,0),(2,0,0,0),(4,0,6,0),(4,1,6,0)]
    worksum=0
    for key in path:
        z=propose(g,pairs,occupancy(pairs),model,key)
        if z is None: return {"pass":False,"failed_key":key}
        ng,np,rev,q=z
        m0,f0,w0=species(g); m1,f1,w1=species(ng)
        muF,muW=MU[bath]
        work=(-20*(m1-m0)+muF*(f1-f0)+muW*(w1-w0)) if key[0]==4 else 0
        worksum+=work; g,pairs=ng,np
    expected=0.0 if bath=="EQ" else 1.8
    return {"pass":g==(0,0,0,0) and all(p is None for p in pairs) and abs(worksum/20-expected)<1e-14,
            "work_integer":worksum,"affinity":worksum/20.0,"expected":expected}

def run_model(model):
    t0=time.time(); macro=0; micro=0; expected_micro=0
    event_counts=Counter(); max_q=0; max_state=None
    max_res={b:0.0 for b in MU}; failures=Counter(); checks=Counter()
    for code in range(11**N):
        g=decode(code)
        elig=[e for e,(i,j,d) in enumerate(edges) if contact(g[i],g[j],d)]
        for sub in range(1<<len(elig)):
            bmask=0; deg=[0]*N
            for h,e in enumerate(elig):
                if (sub>>h)&1:
                    bmask|=1<<e; i,j,d=edges[e]; deg[i]+=1; deg[j]+=1
            v=[cap(s,model) if mat(s) else 0 for s in g]
            if any(deg[i]>v[i] for i in range(N)): continue
            macro+=1
            expected_g=math.prod(falling(v[i],deg[i]) for i in range(N))
            expected_micro+=expected_g
            options=[list(itertools.permutations(range(v[i]),deg[i])) if deg[i] else [()] for i in range(N)]
            selected_inc=[[e for e in inc[i] if bmask>>e&1] for i in range(N)]
            pos=[{e:k for k,e in enumerate(selected_inc[i])} for i in range(N)]
            actual_for_macro=0
            for local in itertools.product(*options):
                pairs=[None]*len(edges)
                for e,(i,j,d) in enumerate(edges):
                    if bmask>>e&1: pairs[e]=(local[i][pos[i][e]],local[j][pos[j][e]])
                pairs=tuple(pairs); micro+=1; actual_for_macro+=1
                occ=occupancy(pairs); qsum=0
                for key in candidates(g):
                    z=propose(g,pairs,occ,model,key)
                    if z is None: continue
                    tg,tp,rev,q=z; qsum+=q
                    a,i,o,u=key; event_counts[a]+=1
                    tocc=occupancy(tp); zr=propose(tg,tp,tocc,model,rev)
                    if zr is None:
                        failures["missing_reverse"]+=1; continue
                    bg,bp,rev2,qr=zr
                    if (bg,bp)!=(g,pairs) or rev2!=key or qr!=q:
                        failures["reverse_mismatch"]+=1; continue
                    e0,k0=energy(g); e1,k1=energy(tg); de=e1-e0; dk=k1-k0
                    m0,f0,w0=species(g); m1,f1,w1=species(tg)
                    for bath,(muF,muW) in MU.items():
                        work=(-20*(m1-m0)+muF*(f1-f0)+muW*(w1-w0)) if a==4 else 0
                        der=energy(bg)[0]-energy(tg)[0]; dkr=energy(bg)[1]-energy(tg)[1]
                        mr,fr,wr=species(bg)
                        workr=(-20*(mr-m1)+muF*(fr-f1)+muW*(wr-w1)) if a==4 else 0
                        zz=(de-work)/20.0+dk*LN2
                        zzr=(der-workr)/20.0+dkr*LN2
                        resid=abs(zz+zzr); max_res[bath]=max(max_res[bath],resid); checks[bath]+=1
                        if resid>1e-12: failures["ldb_residual"]+=1
                        aa=1.0 if zz<=0 else math.exp(-zz)
                        aar=1.0 if zzr<=0 else math.exp(-zzr)
                        if abs((math.log(q*aa)-math.log(qr*aar))+zz)>1e-12:
                            failures["acceptance_ratio"]+=1
                if qsum>max_q: max_q=qsum; max_state=(g,pairs)
            if actual_for_macro!=expected_g: failures["degeneracy_formula"]+=1
    return {"model":model,"macro_states":macro,"microstates":micro,"sum_g_formula":expected_micro,
            "directed_micro_channels_by_slot":{str(k):event_counts[k] for k in range(7)},
            "max_proposal_weight":max_q,"D":D,"max_proposal_mass":max_q/D,
            "max_LDB_residual_by_bath":max_res,"LDB_channel_checks_by_bath":checks,
            "failures":dict(failures),"cycle_checks":{b:check_cycle(model,b) for b in MU},
            "elapsed_seconds":round(time.time()-t0,3),
            "max_state_g":max_state[0] if max_state else None,
            "max_state_pairs":max_state[1] if max_state else None}

if __name__=="__main__":
    out={"environment":{"python":sys.version,"platform":platform.platform()},
         "source_commit":"2c0da2fc4d309bcab8a09eac4966ed4b4fea5b69",
         "grid":"L2 open 2x2","directed_edges":[list(x) for x in edges],
         "models":[run_model(m) for m in ("A","A2","A3")]}
    path=os.path.join(os.path.dirname(__file__),"l2_audit.json")
    with open(path,"w",encoding="utf-8") as f: json.dump(out,f,indent=2)
    print(json.dumps(out,indent=2))
