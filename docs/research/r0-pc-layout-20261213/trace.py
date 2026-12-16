# The Python sampler is adapted from mobile_check_p.world with the predeclared pause.
from replay import energy, forward_rate, NB, joined, DIR, MASK, BATHS
from collections import Counter
import math

def world(bath, rng, start, origin, stop, clock=400000):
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
        if stop and t<=256 and k==3 and origin[j]==1:
            for v,val in saved.items():g[v]=val
            ct['refused']+=1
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


def confirm(x,r):
    a,c,cut,i,j,z=map(int,[x[k] for k in ('bath','c','serial','KbestX','KbestY','z')])
    g=[int(y,16) for y in x['Kfinal']]
    ids=list(map(int,x['Kids'].split()))
    origin=[(1 if p in (i,j) else 2) if v>=9 else 0 for p,v in enumerate(g)]
    if r['P']:
        g[i],g[j]=g[j],g[i]
        origin[i],origin[j]=origin[j],origin[i]
    y,k,step,info=world(a,z+1024+r['rep'],(g,ids,max(max(ids),cut)),origin,r['stop'])
    assert y.count(9)==r['F0']
    tr={};observed=Counter();events=[]
    for u in range(1,2049):
        ev=step(u)
        if not ev:continue
        channel,t,p,old,draw,helpers=ev
        if channel==0:origin[t],origin[p]=origin[p],origin[t]
        if channel==4:origin[t]=3 if y[t]>=9 else 0
        if channel in (2,3):tr.pop(k[t],None)
        if channel!=3:continue
        label=origin[p]
        assert label
        if label==1 and u<=256:observed['tagF' if old<=4 else 'tagW']+=1
        if old>4 or k[t]<=cut or abs(c//8-t//8)+abs(c%8-t%8)>3:continue
        if not any(k[v]>cut for v in helpers):continue
        phase=str(int(u>256)+int(u>1024))
        observed[['','tag','stock','input'][label]+phase]+=1
        if label==1:
            if u<=256:tr[k[t]]=u
        else:
            new=[k[v] for v in helpers if k[v] in tr]
            if new:
                observed['direct'+phase]+=1
                if draw>=forward_rate(len(helpers)-1):
                    observed['relay'+phase]+=1
                    if phase=='1':
                        events.append(dict(early=tr[new[0]],helper=new[0],use=u,user=k[t],category=label,degree=len(helpers),
                                           draw=draw,without=forward_rate(len(helpers)-1),with_one=forward_rate(len(helpers))))
    _,e,work,h,rng,ct=info()
    assert [e,h,rng,ct['fwd'],ct['rev'],ct['inF'],ct['outF'],ct['refused'],y.count(9)]==[r[t] for t in 'E hash rng fwd rev in out refused F1'.split()]
    for name in ('tag','stock','input','direct','relay'):
        for u in '012':assert observed[name+u]==r[name+u]
    for name in ('tagF','tagW'):assert observed[name]==r[name]
    return events
def check(args):
    x,group=args
    rows=[]
    for r in group:
        for ev in confirm(x,r):
            def other(i):return int(group[i]['stock1']+group[i]['input1']>0)
            rows.append(dict(seed=r['seed'],bath=r['bath'],win=r['win'],rep=r['rep'],P=r['P'],**ev,
                             B=other(0),Boff=other(1),changed=other(2),changedOff=other(3)))
    return rows
if __name__=='__main__':
    from resources import records,save
    from prepare import inputs
    from itertools import islice
    from concurrent.futures import ProcessPoolExecutor
    assert __debug__
    starts={(int(x['seed']),int(x['bath']),int(x['win'])):x for x in inputs()}
    stream=records();cases=[]
    while True:
        group=list(islice(stream,4))
        if not group:break
        r=group[0]
        if r['rep']==0 and r['seed']<=12645001 or any(y['relay1'] for y in group):
            cases.append((starts[r['seed'],r['bath'],r['win']],group))
    with ProcessPoolExecutor(12) as pool:
        events=[e for block in pool.map(check,cases) for e in block]
    save('witnesses',events)
    print('Verified',len(cases),'quartets including all necessary support hits and',len(events),'events')
