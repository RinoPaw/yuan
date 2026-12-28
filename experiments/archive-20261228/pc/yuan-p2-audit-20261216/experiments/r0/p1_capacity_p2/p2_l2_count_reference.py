import itertools, json, math, os, platform, sys, time
L=2; N=4
def nb(i,d):
    x,y=i%L,i//L; x+=(1,0,-1,0)[d]; y+=(0,-1,0,1)[d]
    return y*L+x if 0<=x<L and 0<=y<L else -1
edges=[]; inc=[[] for _ in range(N)]
for i in range(N):
    for d in (0,3):
        j=nb(i,d)
        if j>=0:
            e=len(edges); edges.append((i,j,d)); inc[i].append(e); inc[j].append(e)
def mat(s): return 1<=s<=8
def act(s): return 5<=s<=8
def contact(a,b,d): return mat(a) and mat(b) and (a-1)%4!=d and (b-1)%4!=(d+2)%4
def cap(s,m): return 2+int(act(s)) if m=="A" else (2 if m=="A2" else 3)
def fall(v,d): return math.prod(v-k for k in range(d))
def decode(n):
    g=[0]*N
    for i in range(N-1,-1,-1): g[i]=n%11; n//=11
    return tuple(g)
def run(model):
    macro=micro=formula=0; site2occ=site2free=0
    t=time.time()
    for code in range(11**N):
        g=decode(code)
        eligible=[e for e,(i,j,d) in enumerate(edges) if contact(g[i],g[j],d)]
        for sub in range(1<<len(eligible)):
            selected=[eligible[h] for h in range(len(eligible)) if sub>>h&1]
            deg=[0]*N
            for e in selected:
                i,j,d=edges[e]; deg[i]+=1; deg[j]+=1
            v=[cap(s,model) if mat(s) else 0 for s in g]
            if any(deg[i]>v[i] for i in range(N)): continue
            macro+=1
            expected=math.prod(fall(v[i],deg[i]) for i in range(N))
            options=[]
            for i in range(N):
                incident=[e for e in inc[i] if e in selected]
                options.append(list(itertools.permutations(range(v[i]),len(incident))) if incident else [()])
            actual=0
            for assignment in itertools.product(*options):
                actual+=1; micro+=1
                if model=="A":
                    for i,s in enumerate(g):
                        if 5<=s<=8:
                            used=set()
                            for e in selected:
                                x,y,d=edges[e]
                                if x==i: used.add(assignment[i][[z for z in inc[i] if z in selected].index(e)][0])
                                elif y==i: used.add(assignment[i][[z for z in inc[i] if z in selected].index(e)][0])
                            if 2 in used: site2occ+=1
                            else: site2free+=1
            if actual!=expected: raise RuntimeError((model,g,selected,actual,expected))
            formula+=expected
    return {"model":model,"macro_states":macro,"microstates":micro,"sum_g":formula,
            "site2_occupied_A_microstates":site2occ,"site2_free_A_microstates":site2free,
            "elapsed_seconds":round(time.time()-t,3)}
if __name__=="__main__":
    out={"environment":{"python":sys.version,"platform":platform.platform()},
         "source_commit":"2c0da2fc4d309bcab8a09eac4966ed4b4fea5b69",
         "models":[run(m) for m in ("A","A2","A3")]}
    p=os.path.join(os.path.dirname(__file__),"p2_l2_count_reference.json")
    with open(p,"w") as f: json.dump(out,f,indent=2)
    print(json.dumps(out,indent=2))
