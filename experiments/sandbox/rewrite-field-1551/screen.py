"""16 preregistered development pairs; no third party packages or native imports."""
import collections
import json
import random
import statistics

L = 24
SIZE = L*L
REGION = [y*L+x for y in range(8,16) for x in range(8,16)]
def nid(x,y):
    return (y%L)*L+x%L
NEAR = [[nid(x+1,y),nid(x,y+1),nid(x-1,y),nid(x,y-1)] for y in range(L) for x in range(L)]
TILES = [(nid(x,y),nid(x+1,y),nid(x+1,y+1),nid(x,y+1)) for y in range(L) for x in range(L)]
CORE = [nid(x,y) for y in range(8,15) for x in range(8,15)]
DELTA = ((0,1,-1),(-1,0,1),(1,-1,0))
def counts(s):
    return [s.count(k) for k in range(3)]
def winding(s):
    out=[]
    for a,b,c,d in TILES:
        v=DELTA[s[a]][s[b]]+DELTA[s[b]][s[c]]+DELTA[s[c]][s[d]]+DELTA[s[d]][s[a]]
        assert v in (-3,0,3)
        out.append(v//3)
    assert sum(out)==0
    return out
def step(s,nb,arm,changed=None):
    amounts=[0,0,0]
    u=s.copy()
    for j,z in enumerate(s):
        nxt=(z+1)%3
        if arm=="R" or any(s[k]==nxt for k in nb[j]):
            u[j]=nxt
            amounts[z]+=1
            if changed is not None: changed[j]=True
    c,d=counts(s),counts(u)
    assert sum(d)==SIZE and all(d[k]-c[k]==amounts[(k-1)%3]-amounts[k] for k in range(3))
    return u, winding(u)
def run_arm(start,arm,nb,perm):
    s=start.copy()
    for _ in range(32): s,w0=step(s,nb,arm)
    k=s.copy()
    for i,j in zip(REGION,perm): k[i]=s[j]
    assert counts(s)==counts(k)
    wk=winding(k)
    pre=sum(w0[i]!=0 for i in CORE)
    post=sum(w0[i]!=0 and w0[i]==wk[i] for i in CORE)
    fc=[False]*SIZE; kc=fc.copy(); out=[]; masks=[]
    for t in range(33,49):
        s,w=step(s,nb,arm,fc)
        k,wk=step(k,nb,arm,kc)
        if t>=40:
            active={i for i in CORE if all(fc[v] and kc[v] for v in TILES[i])}
            out.append(sum(w[i]!=0 and w[i]==wk[i] for i in active))
            masks.append(len(active))
    return {"pre":pre,"post":post,"late_match":out,"late_turnover":masks,
            "Q":sum(out)/(len(CORE)*len(out)),"final_counts":[counts(s),counts(k)],
            "net_signed_winding":[sum(w),sum(wk)]}
def world(i):
    seed="LEO-20261220-1551:C:rewrite:"+str(i)
    ri=random.Random(seed+":init")
    start=[ri.randrange(3) for j in range(SIZE)]
    perm=list(range(SIZE))
    random.Random(seed+":graph").shuffle(perm)
    nb=[None]*SIZE
    for j,k in enumerate(perm): nb[k]=[perm[v] for v in NEAR[j]]
    kick=REGION[:]; random.Random(seed+":kick").shuffle(kick)
    assert sorted(kick)==REGION and sorted(perm)==list(range(SIZE))
    return {a:run_arm(start,a,nb if a=="N" else NEAR,kick) for a in ("S","N","R")}
def main():
    rows=[world(i) for i in range(16)]
    scores={a:statistics.mean(r[a]["Q"] for r in rows) for a in ("S","N","R")}
    paired={a:{"delta":statistics.mean(r["S"]["Q"]-r[a]["Q"] for r in rows),
               "strict_wins":sum(r["S"]["Q"]>r[a]["Q"] for r in rows)} for a in ("N","R")}
    prepost=[statistics.mean(r["S"][k]/len(CORE) for r in rows) for k in ("pre","post")]
    keep=(scores["S"]>=.05 and prepost[0]>prepost[1] and
          all(v["delta"]>=.03 and v["strict_wins"]>=13 for v in paired.values()))
    print(json.dumps({"worlds":16,"arms":["S","N","R"],"tick_count":48,"Q":scores,
                      "paired":paired,"S_pre_post":prepost,"keep":keep,"ledger":"PASS",
                      "rows":rows},sort_keys=True,indent=1))
if __name__=="__main__":
    main()
