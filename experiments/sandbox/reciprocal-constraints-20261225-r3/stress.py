"""Follow each history to 80, including all first-passage failures."""
import csv,math,json
from pathlib import Path
import numpy as np
dest=Path('results')
assert json.loads((dest/'passage.json').read_text())['width']<1e-10
def trial(root,arm,rep,a,b):
    rng=np.random.default_rng(np.random.SeedSequence(root,spawn_key=(3,arm,rep)))
    t=0.
    hit=-1.
    count=0
    first=-1
    # Fixed blocks avoid one RNG call per event. Unused pairs are discarded per world.
    while a+b:
        pairs=rng.random((2048,2)).tolist()
        for u,v in pairs:
            ra=4.*b/(.7+b/200.)
            rb=.4032*a/(1.2+a/200.)
            rate=ra+rb+.8*a+.6*b
            t+=-math.log(u)/rate
            if t>80.: return count,first,hit,-1.,a,b
            x=v*rate
            if x<ra: a+=1; k=0
            elif x<ra+rb: b+=1; k=1
            elif x<ra+rb+.8*a: a-=1; k=2
            else: b-=1; k=3
            count+=1
            if count==1: first=k
            if hit<0. and a+b==64: hit=t
            if a+b==0: return count,first,hit,t,a,b
    raise AssertionError
with (dest/'trials.csv').open('x',newline='') as f:
    write=csv.writer(f).writerow
    write('root arm rep start_A start_B events first hit64 extinct A B'.split())
    for root in range(912251001,912251017):
        for j,(u,v) in enumerate([(1,0),(0,1),(4,0),(5,0)]):
            for rep in range(32):
                write([root,j,rep,u,v,*trial(root,j,rep,u,v)])
        f.flush()
        print(root,'finished',flush=True)
