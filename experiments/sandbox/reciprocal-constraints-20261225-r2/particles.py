"""Direct SSA. The separately seeded ID stream never drives the count process."""
import csv, hashlib, json, math, random, struct
from pathlib import Path
import numpy as np
from common import equilibrium, external_rates

OUT=Path('results')
if not __debug__ or not json.loads((OUT/'ode.json').read_text())['passed']:
    raise SystemExit(20)
EQ=equilibrium(4.)
EXT=external_rates(4.)
SEEDS=range(912251001,912251017)
ARMS=('full','sham','cut_A','cut_B','stock','loss_A','loss_B','loss_both',
      'external_loss_A','external_loss_B','founders_only')
PACK=struct.Struct('<dBII')
TR=Path('events')
TR.mkdir()

def run(seed,om,arm,T):
    rng=np.random.default_rng(seed).random
    pick=random.Random(seed+10**12).randrange
    ta,tb=[round(x*om) for x in EQ]
    a,b=round(ta*.25),tb
    if arm.endswith('loss_A'): a=0
    if arm.endswith('loss_B'): a,b=ta,0
    if arm=='loss_both': a,b=0,0
    a0,b0=a,b
    n0=a+b
    live=[list(range(1,a+1)),list(range(a+1,a+b+1))]
    initial=[p.copy() for p in live]
    ext=arm.startswith('external')
    unmarked=(arm!='founders_only')
    rateA=0. if arm in ('stock','cut_A') else 4.
    rateB=0. if arm in ('stock','cut_B') else .4032
    t=0.
    events=0
    nextid=n0
    raw=bytearray()
    while t<T:
        a,b=map(len,live)
        if ext:
            ba,bb=om*EXT[0],om*EXT[1]
        else:
            fa,fb=(a,b) if unmarked else map(len,initial)
            ba=rateA*fb/(.7+b/om)
            bb=rateB*fa/(1.2+a/om)
        total=ba+bb+.8*a+.6*b
        if total<=0: break
        t+=-math.log(float(rng()))/total
        if t>T: break
        v=float(rng())*total
        events+=1
        if v<ba+bb:
            j=int(v>=ba)
            nextid+=1
            ident=nextid
            if ext:
                actor=0
            else:
                src=(live if unmarked else initial)[1-j]
                actor=src[pick(len(src))]
            live[j].append(ident)
            code=j
        else:
            j=int(v>=ba+bb+.8*a)
            pool=live[j]
            k=pick(len(pool))
            ident=pool[k]
            pool[k]=pool[-1]
            pool.pop()
            if ident<=n0 and not unmarked: initial[j].remove(ident)
            actor=0
            code=j+2
        raw.extend(PACK.pack(t,code,ident,actor))
    name=f'{om}_{T}_{seed}_{arm}.bin'
    (TR/name).write_bytes(raw)
    return dict(seed=seed,omega=om,T=T,arm=arm,A0=a0,B0=b0,A=len(live[0]),B=len(live[1]),
                events=events,sha256=hashlib.sha256(raw).hexdigest(),file=name)

with (OUT/'worlds.csv').open('x',newline='') as f:
    w=None
    for om,T,variants in [(200,80,ARMS)]+[(o,5,('full',)) for o in (50,200,800)]:
        for seed in SEEDS:
            for arm in variants:
                row=run(seed,om,arm,T)
                if w is None:
                    w=csv.DictWriter(f,fieldnames=list(row))
                    w.writeheader()
                w.writerow(row)
            f.flush()
        print('SSA finished',om,T,len(variants)*16,flush=True)
