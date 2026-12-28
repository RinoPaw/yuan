"""Paired analysis; one independent unit is the complete scene index."""
import csv, sys
from pathlib import Path
import numpy as np
path=Path(sys.argv[1]);path.mkdir()
d=np.load('original/summary.npz')
a=np.load('original/actions.npz')
pol=a['policies'].tolist(); worlds=a['worlds'].tolist()
ints=d['intervals'].tolist(); cols=d['stats'].tolist()
x=d['values'].reshape(len(ints),len(pol),8,2,256,2,len(cols))
groups={'main':slice(0,6),'all8':slice(None),**{w:slice(i,i+1) for i,w in enumerate(worlds)}}
def per(group='main',period='entire',feedback=0,speed=0):
    v=x[ints.index(period),:,groups[group]]
    if speed: v=v[:,:,speed-1:speed]
    if feedback: v=v[:,:,:,:,feedback-1:feedback]
    return v.mean((1,2,4))
def write(name,head,rows):
    with (path/(name+'.csv')).open('x',newline='') as f:
        w=csv.writer(f);w.writerow(head);w.writerows(rows)
sw=['mix','p20','p65']
delay=['mix','instant','batch']
def rows():
    for g in groups:
        for period in ints:
            for f in range(3):
                for s in range(3) if period=='entire' else (0,):
                    m=per(g,period,f,s).mean(1)
                    for k,p in enumerate(pol):
                        yield [g,period,delay[f],sw[s],p,*m[k]]
write('means',['group','period','feedback','turn_prob','method',*cols],rows())
rng=np.random.default_rng(262612260409)
b=rng.multinomial(256,np.ones(256)/256,4000)/256
nf=pol.index('pool')
def pairs():
    for g in groups:
        for period in (ints if g in ['main','swap','joint'] else ['entire']):
            for f in range(3):
                v=per(g,period,f)[:,:,0]; mu=v.mean(1); bs=b@v.T
                for k,p in enumerate(pol+['best_fixed']):
                    if k==len(pol):
                        ref=mu[:nf].min(); refbs=bs[:,:nf].min(1);label=pol[mu[:nf].argmin()]
                    else:
                        ref=mu[k];refbs=bs[:,k];label=p
                    local=pol.index('local')
                    delta=ref-mu[local]; lo,hi=np.quantile(refbs-bs[:,local],[.025,.975])
                    yield [g,period,delay[f],p,label,delta,lo,hi,int(delta>=.005 and lo>0)]
rr=list(pairs())
write('paired',['group','period','feedback','reference','selected','saved','lo','hi','passes'],rr)
for row in rr:
    if row[:3]==['main','entire','mix'] and row[3] in ['best_fixed','shuffle','pool','freq','contest','oracle','gap2','turn','one','all']:
        print('main',row[3],*(round(x,6) for x in row[5:]))
    if row[0:2]==['main','entire'] and (row[2],row[3]) in [('instant','all'),('batch','one')]:
        print(row[2],row[3],*(round(x,6) for x in row[5:]))
for g in ['main',*worlds]:
    m=per(g).mean(1)
    print(g, ' '.join('%s=%.5f'%(p,m[pol.index(p),1]) for p in ['pool','freq','local','contest','oracle']),
          'P=%.3f wrong=%.4f steps=%.3f'%tuple(m[pol.index('local'),[2,5,4]]))
for g in ['main','swap','joint']:
    for t in ints[1:]:
        m=per(g,t).mean(1)
        print(g,t,' '.join('%s=%.5f'%(p,m[pol.index(p),1]) for p in ['local','contest','oracle']))
