"""P: independent V2 replays by material identity and orientation.

Each bath uses its first qualifying main frame for the first seed. Recheck
the original natural history, all four outer trials at that frame, and all
8x4 branches of each passing trial. Include the first extra matched start
showing a difference in the binary support outcome as an implementation test.
Sample selection is deliberately diagnostic and not part of scoring.
"""
import csv
import math
from pathlib import Path
from collections import Counter, defaultdict
from functools import lru_cache

ROOT = Path(__file__).resolve().parent
MASK = (1 << 64) - 1
TIMES = (32768, 65536, 131072, 262144)
BATHS = {1: {9: 24, 10: -12}, 3: {9: 6, 10: 6}}


def read(filename):
    with (ROOT / filename).open(encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream)


def adjacent(i):
    y, x = divmod(i, 8)
    return tuple(r * 8 + c if 0 <= r < 8 and 0 <= c < 8 else -1
                 for r, c in ((y, x+1), (y-1, x), (y, x-1), (y+1, x)))


DIR = tuple(adjacent(i) for i in range(64))
NB = tuple({v: d for d, v in enumerate(row) if v >= 0} for row in DIR)
EDGES = tuple((i, j, d) for i in range(64) for j, d in NB[i].items() if i < j)


def joined(a, b, d):
    return (1 <= a <= 8 and 1 <= b <= 8 and (a-1) % 4 != d
            and (b-1) % 4 != (d+2) % 4)


@lru_cache(maxsize=None)
def pair(a, b, d):
    if not a or not b:
        return 0
    if max(a, b) >= 9:
        return -2 * (min(a, b) <= 8)
    if not joined(a, b, d):
        return -3
    return -3 - (25 if min(a, b) >= 5 else 13)


def energy(g, nodes):
    total = 0
    for i in nodes:
        a = g[i]
        total += 12 if 5 <= a <= 8 else -4 if a == 10 else 0
        for v, d in NB[i].items():
            if v > i or v not in nodes:
                total += pair(a, g[v], d)
    return total


def forward_rate(k):
    assert 0 <= k <= 3
    return (k + 1) / 4 * math.exp(min(0., (12*k - 8)/20))



def world(bath, rng, start, clock=400000):
    cells, materials, serial = start
    g, ids = list(cells), list(materials)
    E = energy(g, range(64))
    hist = work = 0
    ct = Counter()
    def inspect():
        return serial, E, work, hist, rng, ct
    def rand64():
        nonlocal rng
        rng = (rng + 0x9e3779b97f4a7c15) & MASK
        x = rng
        for r, m in [(30, 0xbf58476d1ce4e5b9), (27, 0x94d049bb133111eb)]:
            x = ((x ^ (x >> r)) * m) & MASK
        return x ^ (x >> 31)

    def propose(t):
        nonlocal E, work, hist, serial
        a = rand64()
        b = rand64()
        while b < 2:
            b = rand64()
        u = (rand64() >> 11) / (1 << 53)
        i, k, d = a % 64, a // 64 % 8, a // 512 % 4
        j = DIR[i][d] if k == 0 or 3 <= k <= 6 else -1
        z = g[i]
        rate = 1.
        w = 0
        callers = ()
        if k == 0 and j >= 0 and z and g[j] == 0:
            change = {i: 0, j: z}
        elif k == 1 and 1 <= z <= 8 and (z - 1) % 4 != d:
            change = {i: 1 + d + 4*(z > 4)}
        elif k == 2 and 1 <= z <= 8:
            change = {i: 1 + (z + 3) % 8}
        elif (3 <= k <= 6 and j >= 0 and
              ((1 <= z <= 4 and g[j] == 9) or (5 <= z <= 8 and g[j] == 10))):
            k = 3
            callers = tuple(v for v, direction in NB[i].items()
                            if 5 <= g[v] <= 8 and joined(z, g[v], direction))
            rate = (1 + len(callers)) / 4
            change = {i: 1 + (z + 3) % 8, j: 19 - g[j]}
        elif k == 7 and len(NB[i]) < 4 and z in (0, 1, 2, 3, 4, 9, 10):
            k = 4
            target = (0, 1, 2, 3, 4, 9, 10)[b % 7]
            if bool(target) == bool(z):
                return
            w = (-1 if z else 1) * BATHS[bath].get(z or target, -20)
            change = {i: target}
        else:
            return
        saved = {v: g[v] for v in change}
        before = energy(g, change)
        for v, val in change.items():
            g[v] = val
        delta = energy(g, change) - before
        if k == 3 and z <= 4:
            assert delta == 8 - 12*len(callers)
        if u >= rate * math.exp(min(0., (w-delta)/20)):
            for v, val in saved.items():
                g[v] = val
            return
        E += delta
        work += w
        if k == 0:
            ids[i], ids[j] = 0, ids[i]
        elif k == 4:
            if 1 <= g[i] <= 4:
                serial += 1
                ids[i] = serial
            else:
                ids[i] = 0
            ct['outF'] += z == 9
            ct['inF'] += g[i] == 9
        elif k == 3:
            ct['fwd' if z <= 4 else 'rev'] += 1
        hist = (hist*1000003 + ((clock+t) << 24) + (i << 18)
                + ((j+1) << 10) + (g[i] << 5) + (g[j] if j >= 0 else 0)) & MASK
        return k, i, j, z, u, callers


    return g, ids, propose, inspect


def depth(i):
    y,x = divmod(i, 8)
    return min(y,x,7-y,7-x)


def contacts(g,i):
    return [j for j,d in NB[i].items() if joined(g[i],g[j],d)]


def motifs(g):
    def support(i):
        return sum(5<=g[v]<=8 for v in contacts(g,i))
    for i in range(64):
        if not (5<=g[i]<=8 and depth(i)):
            continue
        neighbors=[v for v in contacts(g,i) if 1<=g[v]<=4 and depth(v)]
        for t in neighbors:
            fuels=[x for x in NB[t] if g[x]==9]
            if len(fuels)!=1 or not depth(fuels[0]):continue
            for c in neighbors:
                if depth(t)==depth(c) and support(t)==support(c) and all(g[x]!=9 for x in NB[c]):
                    yield i,t,c,fuels[0],NB[i][t]


def integers(r):
    return {k:int(v) if k not in ('oldIds','ids','state','oldState') else v
            for k,v in r.items()}


def state_check(r, g, ids, before):
    st,key=('oldState','oldIds') if before else ('state','ids')
    assert [int(x,16) for x in r[st]]==g
    assert list(map(int,r[key].split()))==ids
    assert all(bool(v)==(1<=x<=8) for x,v in zip(g,ids))
    assert len(set(ids)-{0})==sum(bool(v) for v in ids)


def verify_natural(seed,bath,r):
    g,ids,step,inspect=world(bath,seed,([0]*64,[0]*64,0),clock=0)
    for t in range(1,400001+4096*r['frame']):
        step(t)
        if t>400000 and (t-400000)%4096==0:
            options=list(motifs(g))
            assert bool(options)==(t==400000+4096*r['frame'])
    serial,E,work,h,_,_=inspect()
    state_check(r,g,ids,True)
    assert (serial,E,h)==(r['oldSerial'],r['oldE'],r['oldHash'])
    assert E==energy(g,range(64))


def trial(r):
    g=[int(v,16) for v in r['oldState']]
    ids=list(map(int,r['oldIds'].split()))
    state_check(r,g,ids,True)
    assert r['oldE']==energy(g,range(64))
    valid=list(motifs(g))
    choice=valid[(r['seed']+r['frame'])%len(valid)]
    assert choice==tuple(r[k] for k in ('i','t','c','f','dt'))
    I,T=r['i'],r['t']
    idI,idT=ids[I],ids[T]
    g[I]=5+NB[I][T]
    assert energy(g,range(64))-r['oldE']==r['dx']
    rng=r['seed']<<32 | r['bath']<<28 | r['frame']<<8 | r['rep']
    assert rng==r['z']
    g,ids,step,inspect=world(r['bath'],rng,(g,ids,r['oldSerial']))
    marks=set()
    meet=n=at=ok=0
    selected=-1
    for t in range(1,65537):
        event=step(t)
        if not meet:
            if t>2048:break
            if ids[I]==idI and ids[T]==idT and T in contacts(g,I):
                meet=t
                marks.update((idI,idT))
            continue
        if not event:continue
        k,i,j,z,u,callers=event
        if k==4 and 1<=z<=4:
            marks.intersection_update(ids)
        if not marks:break
        if k==3 and z<=4 and ids[i] not in marks:
            upstream={ids[h] for h in callers}
            if marks.intersection(upstream) and u>=forward_rate(len(callers)-1):
                marks.add(ids[i]);n+=1
        if n:
            # Scan after every accepted event and use an exhaustive four-way
            # contact and energy comparison for the first isolated recipient.
            selected=next((v for v,person in enumerate(ids)
                           if person in marks and person not in (idI,idT)
                           and 1<=g[v]<=4 and not contacts(g,v)), -1)
            if selected>=0:
                at=t
                original=g[selected]
                options=set()
                for test in (1,2,3,4):
                    g[selected]=test
                    options.add((len(contacts(g,selected)),energy(g,range(64))))
                g[selected]=original
                ok=int(len(options)==1)
                break
    serial,E,work,h,_,_=inspect()
    state_check(r,g,ids,False)
    got=dict(meet=meet,carriers=n,at=at,site=selected,ok=ok,E=E,F=g.count(9),serial=serial,hash=h)
    for key,value in got.items():
        assert r[key]==value,(r['seed'],r['bath'],r['frame'],r['rep'],key,r[key],value)
    return g,ids,serial


def branch_set(r,start,records,k):
    initial,materials,base=start
    site=r['site']
    target=materials[site]
    z=(r['seed']<<32)|(r['bath']<<28)|(r['frame']<<12)|(r['rep']<<8)|128|k
    worlds=[]
    track=[Counter() for _ in range(4)]
    for d in range(4):
        g=initial.copy()
        g[site]=1+(g[site]-1+d)%4
        assert not contacts(g,site) and energy(g,range(64))==r['E']
        worlds.append(world(r['bath'],z,(g,materials,base)))
    positions=[site]*4
    for t in range(1,8193):
        for d,(g,ids,step,inspect) in enumerate(worlds):
            event=step(t)
            a=track[d]
            if event:
                kind,i,j,old,u,callers=event
                if target not in ids:
                    positions[d]=-1
                    if not a['gone']:a['gone']=t
                else:
                    pos=positions[d]=ids.index(target)
                    if not a['back'] and contacts(g,pos):a['back']=t
                    if not a['active'] and 5<=g[pos]<=8:a['active']=t
                    if kind==3 and old<=4:
                        if i==pos:a['self']+=1
                        if pos in callers:
                            a['n']+=1
                            if not a['first']:a['first']=t
                            if u>=forward_rate(len(callers)-1):
                                a['need']+=1
                                if not a['firstNeed']:a['firstNeed']=t
                                a['fresh']+=ids[i]>base
        orig=worlds[0][0]
        for d,(g,ids,_,inspect) in enumerate(worlds):
            a=track[d]
            if d and not a['beyond'] and not a['equalFirst']:
                p=positions[d]
                if positions[0]!=p:
                    a['beyond']=t
                elif orig==g:
                    a['equalFirst']=t
                elif (p<0 or orig[:p]!=g[:p] or orig[p+1:]!=g[p+1:] or
                      (orig[p]>4)!=(g[p]>4)):
                    a['beyond']=t
            if t in (2048,8192):
                a[f'same{t}']=int(orig==g)
                assert not a['equalFirst'] or orig==g
                assert energy(g,range(64))==inspect()[1]
    for d,(g,ids,_,inspect) in enumerate(worlds):
        _,E,bw,h,rng,counters=inspect()
        a=track[d]
        a.update(dict(seed=r['seed'],bath=r['bath'],frame=r['frame'],rep=r['rep'],k=k,z=z,d=d,
                      site=site,layer=depth(site),fwd=counters['fwd'],rev=counters['rev'],E0=r['E'],E=E,
                      bathwork=bw,heat=E-r['E']-bw,F0=r['F'],F1=g.count(9),addF=counters['inF'],
                      lostF=counters['outF'],hash=h,rng=rng))
        assert a['F0']+a['addF']-a['lostF']-a['F1']==a['fwd']-a['rev']
        for metric,value in records[k,d].items():
            assert a[metric]==value,(r['seed'],r['bath'],r['frame'],r['rep'],k,d,metric,a[metric],value)
    return sum(bool(a['need']) for a in track),int(len({bool(a['need']) for a in track})>1)


def inspect_bath(bath):
    seed=12644001
    suffix=f'{seed}_{bath}.csv'
    source=[integers(r) for r in read('mobile_p_orig_'+suffix)]
    data=defaultdict(dict)
    for row in read('mobile_p_data_'+suffix):
        x=integers(row)
        data[x['frame'],x['rep']][x['k'],x['d']]=x
    assert set(data)=={(r['frame'],r['rep']) for r in source if r['ok']}
    assert all(len(samples)==32 for samples in data.values())
    verify_natural(seed,bath,source[0])
    chosen={0,1,2,3}
    for test in [lambda r:bool(r['ok']),lambda r:r['site']>=0 and not r['ok'],lambda r:not r['meet']]:
        chosen.add(next(i for i,r in enumerate(source) if test(r)))
    # Include an extra quartet with an outcome difference if one exists.
    def contrast(r):
        q=data.get((r['frame'],r['rep']))
        return q and any(len({bool(q[k,d]['need']) for d in range(4)})>1 for k in range(8))
    extra=next((i for i,r in enumerate(source) if contrast(r)),None)
    if extra is not None:chosen.add(extra)
    ids_checked=[]
    n_supported=hit=divergent=rejected=missing=0
    for ix in sorted(chosen):
        r=source[ix]
        start=trial(r)
        if not r['ok']:
            rejected+=r['site']!=-1
            missing+=r['site']==-1
            continue
        n_supported+=1
        ids_checked.append((r['frame'],r['rep'],r['site']))
        records=data[r['frame'],r['rep']]
        for k in range(8):
            hits,diff=branch_set(r,start,records,k)
            hit+=hits;divergent+=diff
    assert n_supported>=1
    return (f"PASS P seed={seed} bath={bath} first natural frame={source[0]['frame']}, "
            f"outer={len(chosen)}, ineligible={rejected}, no site={missing}, "
            f"matched (frame,rep,site)={ids_checked}, trajectories={32*n_supported}, "
            f"need>0={hit}, discordant quartets={divergent}")


if __name__=='__main__':
    if not __debug__:raise SystemExit("Use Python without -O.")
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(max_workers=2) as pool:
        for line in pool.map(inspect_bath,(1,3)):print(line)

