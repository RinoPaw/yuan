"""Additional readout of matched histories and direct check of the strongest fixed comparator."""
import numpy as np
import csv,sys
from pathlib import Path
p=Path(sys.argv[1]);p.mkdir()
def write(name,header,rows):
    with (p/name).open('x',newline='') as o:
        w=csv.writer(o);w.writerow(header.split());w.writerows(rows)
def matched():
    for bn in ('original','second'):
        z=np.load(bn+'/world.npz')
        d=np.load(bn+'/diagnosis.npz')
        a=np.load(bn+'/decisions.npz')
        S=256
        old=d['old']; q=d['mixq']
        wrong=a['wrong_reason'];flags=a['flags']
        names=a['pol'].tolist()
        tau=z['tau'];axis=z['slow']
        for step in [1,12,24,48,96,128]:
            for w in [0,2,4,5]:
                j=np.arange(S)+S*w
                low=axis[j]
                row=tau[j]+step
                yield [bn,a['world'][w],step,old[row,j,low].mean(),old[row,j,1-low].mean(),
                       q[row,j,low].mean(),q[row,j,1-low].mean()]
write('fractions.csv','batch condition elapsed old_slow old_fast risk_slow risk_fast',matched())
z=np.load('second/world.npz')
a=np.load('second/decisions.npz')
d=np.load('second/diagnosis.npz')
s=np.load('confirmation_run/data.npz')
n=z['n']; m=np.stack((np.ones_like(n),n),2)
order=(z['order']-z['rot'])%8
charge=4*np.abs(z['ac'][order]*z['go'][order])
old=d['last']
err=(z['seen']!=old)&(charge>0)
counts=d['used_before'].astype(int)
L=counts.max()
eq=np.zeros((L+2,1536,2),int)
t,w,k=np.where(err)
eq[counts[t,w,k]+1,w,k]=1
cum=eq.cumsum(0)
def val(time):
    return np.take_along_axis(cum,time,axis=0)
for size in [32,64]:
    hits=val(counts)-val(np.maximum(0,counts-size))
    smooth=(hits+.5)/(np.minimum(counts,size)+1)
    risk=(counts*smooth+.5)/(counts+1)
    ask=(np.minimum(risk,.5)*charge).sum(2,keepdims=True)*m>.10
    expected=np.unpackbits(s['flags'][s['flag_keys'].tolist().index('win%d_both'%size)],axis=0).astype(bool)
    assert np.array_equal(ask,expected)
    if size==32: assert ask[m==4].all()
    print('independent decisions checked',size,ask.size)
tau=z['tau']
names=s['flag_keys'].tolist()
masks=np.unpackbits(s['flags'],axis=1)
slices={'main':(0,1024,0,128),'unchanged':(0,512,0,128),'switched':(512,768,0,128),'return':(768,1024,144,48)}
def groups():
    for label,(start,end,offset,width) in slices.items():
        j=np.arange(start,end)
        t=tau[j]+np.arange(width)[:,None]+offset
        ms=m[t,j];pen=a['loss'][t,j];fee=n[t,j,None]*a['base']
        for method in ['freq','mix','full','win32_both','win64_both','always']:
            f=masks[names.index(method),t,j].astype(bool)
            for step in [0,1,4]:
                include=(ms>0 if step==0 else ms==step)
                x=np.where(f,.10,pen)
                yield [label,method,step,include.sum(),f[include].mean(),x[include].mean(),(x+fee)[include].mean()]
write('opportunity.csv','slice method m contracts checks extra total',groups())
for line in (p/'fractions.csv').read_text().splitlines():
    if line.startswith('second,') and line.split(',')[2] in ['1','12','48','128']:print(line)
for line in (p/'opportunity.csv').read_text().splitlines():
    if line.startswith('main,') and line.split(',')[1] in ['win32_both','full','mix','always','freq']:print(line)
