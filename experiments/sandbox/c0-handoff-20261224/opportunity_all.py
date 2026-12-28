"""Post hoc necessary conditions, all overlapping direct chains. Scans intervals
at which the local site ledger or the activated stock at any neighbour changes.
No intervention and no re-running the simulator."""
from collections import Counter,defaultdict
from bisect import bisect_left
from pathlib import Path
import sys,csv,json
from trace import Book,csvout
from check_inputs import validate,frozen
from inspect_candidates import perm,packed,fcode,result
from functools import lru_cache

@lru_cache(None)
def outcome(mode,r,p,choice):
    g,z=result(r,p or r,choice)
    if p==0:return g,r
    if mode=='S':return g,z
    A=perm(r);P=perm(p);Q=[A[P[A.index(i)]] for i in range(8)]
    return g,packed(Q)

def inspect(root,L,mode,selected):
    D,s=validate(root,L,mode,{})
    h=Book(D,*s['ticks'])
    log=defaultdict(list)
    stock=defaultdict(list)
    changes=defaultdict(list)
    for i in h.bt:
        site=h.loc[i]
        log[site].append((h.bt[i],i))
        log[site].append((h.dt[i],0))
    for v in log.values():v.sort()
    def update(t,j,k,delta):
        v=stock[(j,k)]
        new=(v[-1][1] if v else 0)+delta
        assert new>=0
        v.append((t,new))
        changes[j].append(t+1)
    for tick,op,i,j,k,*_ in D['events.bin'].tolist():
        if op in (1,2):update(tick,i,k,-1)
        if op in (0,1,3):update(tick,j,k,1 if op!=3 else -1)
    def read(v,t):
        j=bisect_left(v,(t,))-1
        return v[j][1] if j>=0 else 0
    def neighbour(i):
        x,y=divmod(h.loc[i],L)
        k=lambda dx,dy:((x+dx)%L)*L+(y+dy)%L
        return [(k(i,j),k(-i,-j)) for i,j in [(0,1),(0,-1),(-1,0),(1,0)]]
    # This lookup should accept every recorded assembly including the two loose extensions.
    for z in h.post:
        actor=h.ac[z];site=h.loc[z];tick=h.bt[z]
        opp=dict(neighbour(actor))[site]
        p=read(log[opp],tick)
        assert h.pa[z]==p and not read(log[site],tick) and read(stock[(site,h.g[z]//4)],tick)>0
        assert any(outcome(mode,h.R[actor],h.R.get(p,0),c)==(h.g[z],h.R[z]) for c in [0,1])
    def upper(i,old):
        start=h.bt[i]+1;end=min(h.dt[i],h.dt[old])
        times={start,end}
        pairs=neighbour(i)
        for target,_ in pairs:
            times.update(t+1 for t,_ in log[target] if start<t+1<end)
            times.update(t for t in changes[target] if start<t<end)
        times=sorted(times)
        total=Counter({k:0 for k in ['time','empty','occupied_opposite','F_possible','other_partner','active','not_copy','other_active','both_active_nocopy']})
        if end<=start:return dict(total)
        # F(target) differs from F(actor). An empty opposite site cannot work.
        assert h.F[i]!=h.F[old]
        for l,r in zip(times,times[1:]):
            flags={'time'}
            for target,opp in pairs:
                if read(log[target],l):continue
                flags.add('empty')
                p=read(log[opp],l)
                if not p:continue
                flags.add('occupied_opposite')
                for choice in (0,1):
                    g,z=outcome(mode,h.R[i],h.R[p],choice)
                    if fcode(z)!=h.F[old]:continue
                    flags.add('F_possible')
                    active=bool(read(stock[(target,g//4)],l))
                    if active:flags.add('active')
                    if p==old:continue
                    flags.add('other_partner')
                    if z not in (h.R[i],h.R[p]):flags.add('not_copy')
                    if active:
                        flags.add('other_active')
                        if z not in (h.R[i],h.R[p]):flags.add('both_active_nocopy')
            for k in flags:total[k]+=r-l
        return dict(total)
    rows=[]
    for e in selected:
        a,b,c,d=[int(e[v]) for v in ('A0','B0','A1','B1')]
        y=upper(d,c)
        assert y['time']>0
        rows.append(dict(world=s['world'],A0=a,B0=b,A1=c,B1=d,level=int(e['level']),**y))
    return rows,len(h.post)

def main(root,res):
    frozen(root)
    full=[r for r in csv.DictReader((res/'paths.csv').open()) if r['path']=='GGG' and r['branch']=='overlap']
    assert len(full)==84
    rows=[];events=0
    for world in sorted(set(r['world'] for r in full)):
        L,m=world.split('_')
        chunk,n=inspect(root,int(L),m,[r for r in full if r['world']==world])
        events+=n;rows+=chunk
    def cnt(items):return {k:sum(e[k]>0 for e in items) for k in list(rows[0])[6:]}
    assert len(rows)==84
    geo=json.loads((res/'geometry.json').read_text())
    # Relate the two scans by the same IDs rather than by file order.
    check=json.loads((res/'candidate_check.json').read_text())['candidates']
    strict=[r for r in rows if r['level']>=3];assert len(strict)==3
    for sample in strict:
        j=[x['ids'] for x in check].index([sample[k] for k in ('A0','B0','A1','B1')])
        for a,b in [('time','lifetime'),('empty','empty'),('occupied_opposite','with_partner'),('F_possible','match_F'),('other_partner','match_F_not_senior_partner')]:
            assert sample[a]==geo[j]['during'][b]
    rep=list(csv.DictReader((res/'repeats.csv').open()))
    for r in rep:
        i=next(e for e in rows if all(str(e[k])==r[k] for k in ('world','A0','B0','A1','B1')))
        assert i['active']>0
    csvout(res/'opportunities.csv',rows)
    print('All S/J post-onset births validated:',events)
    print('Summary all',cnt(rows))
    for w in sorted(set(e['world'] for e in rows)):print(w,cnt([r for r in rows if r['world']==w]))
    print('Strict',cnt(strict))
    print('Strict, compatible ticks vs with activation',[(s['F_possible'],s['active']) for s in strict])
if __name__=='__main__':main(Path(sys.argv[1]),Path(sys.argv[2]))
