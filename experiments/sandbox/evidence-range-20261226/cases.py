"""Descriptive audit of feedback opportunities and the first joint step affected by erasing one history."""
import csv
import numpy as np
from pathlib import Path
import sys
p=Path(sys.argv[1]);p.mkdir()
z=np.load('original/world.npz')
a=np.load('original/actions.npz')
diag=np.load('diagnostic/post.npz')
P=a['policies'].tolist()
def dump(name,fields,rows):
    with (p/name).open('x',newline='') as f:
        cw=csv.writer(f);cw.writerow(fields.split());cw.writerows(rows)
seen=z['state'];old=a['base'];actions=a['flags'];ac=z['ac'];go=z['go'];n=z['n']
order=z['order'];rot=z['rot']
def asks(m,sl):
    j=P.index(m)
    return ((actions[:,sl,:,j//8]>>(7-j%8))&1).astype(bool)
def projection(sl):
    ix=(order[:,sl]-rot[sl])%8
    return ac[ix],go[ix]
def matched():
    sl=slice(0,3072)
    move,g=projection(sl)
    stale=(4*np.abs(move*g)*(seen[:,sl]!=old[:,sl])).sum(-1)
    loc=asks('local',sl);blind=asks('one',sl)
    count=n[:,sl]
    assert np.all(loc[:,:,1]>=loc[:,:,0])
    assert np.array_equal(loc[:,:,0],blind[:,:,1])
    for l in [1,4]:
        m=count==l
        if l==1: assert np.all(loc[m,0]==loc[m,1])
        before=loc[:,:,0][m];after=loc[:,:,1][m]
        new=after&~before
        damage=stale[m]
        yield [l,m.sum(),before.mean(),after.mean(),new.sum(),(new&(damage>0)).sum(),
               ((l*damage-.10)*new).mean(),((damage-.10)*new).mean()]
dump('delay.csv','length orders early late extra_checks stale_cases saving_late saving_if_early',matched())
sl=slice(3072,3584)
m,g=projection(sl)
assert (z['kind'][sl]==6).all()
old_slow=z['h'][sl]==0
bad=(seen[:,sl]!=old[:,sl])&(m!=0)
flip_new=(bad&old_slow).any(-1)&~(bad&~old_slow).any(-1)
masks=np.unpackbits(diag['swap'],axis=-1).astype(bool)
L=masks[:,:,:,diag['policy'].tolist().index('local')]
R=masks[:,:,:,diag['policy'].tolist().index('erase_old_fast')]
sel=(m!=0).all(-1) & flip_new & L[:,:,1] & ~R[:,:,1] & (n[:,sl]==4)
# Ascending time, then scene. This is a failure example, not the mean.
t,j=(np.argwhere(sel[256:304])[0]).tolist()
t+=256
w=3072+j
used=m[:t,j]!=0
mistakes=bad[:t,j]
d=t+1-(used*np.arange(1,t+1)[:,None]).max(0)
def detail():
    for axis in range(2):
        e=int(mistakes[:,axis].sum())
        total=t+1-int(d[axis])
        price=4*abs(m[t,j,axis]*g[t,j,axis])
        yield [t+1,int(z['scene'][w]),int(z['speed'][w]),axis,z['h'][w,axis],z['h2'][w,axis],
               int(old[t,w,axis]),int(seen[t,w,axis]),int(d[axis]),e,total,4*price*min(.5,d[axis]*e/total),
               4*price*int(bad[t,j,axis])]
dump('example.csv','job scene speed_index axis pre_h post_h previous current gap errors span expected_penalty actual_penalty',detail())
print('joint steps where only newly risky axis would go wrong on four repeats and old check covers it:',
      sel[256:304].sum(),'of',48*512)
print('example row',w,'job',t+1,'n',n[t,w],'observed state',seen[t,w],'order',order[t,w],'rotation',rot[w])
