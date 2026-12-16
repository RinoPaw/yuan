"""Post-hoc first-work timing curves, conditioned on matched layouts."""
from analyze import *
d=defaultdict(lambda:defaultdict(list))
for x in rows():
    s,a=int(x['seed']),int(x['bath'])
    for m in 'KD':
        if not x[m+'nF']:continue
        for k in modes[1:]:
            if int(x[m+'1'+k+'x'])<0:continue
            for l in range(1,5):
                p=m+str(l)
                i,j=[int(x[p+t+'first']) or 4097 for t in ('base',k)]
                d[a,m,k][s].append((i,j))
out=[]
for (a,m,k),group in sorted(d.items()):
    assert len(group)==64
    for time in (64,128,256,512,1024,2048,4096,'wait'):
        def metric(x):return x if time=='wait' else int(x<=time)
        b1=[];b2=[]
        for sub in group.values():
            b1.append(statistics.mean(metric(i) for i,j in sub))
            b2.append(statistics.mean(metric(j) for i,j in sub))
        delta=[y-x for x,y in zip(b1,b2)]
        mean=statistics.mean(delta);half=1.99834054252*statistics.stdev(delta)/8
        out.append(dict(bath=a,mode=m,swap=k,time=time,n=sum(map(len,group.values()))//4,
            keep=statistics.mean(b1),changed=statistics.mean(b2),effect=mean,lo=mean-half,hi=mean+half))
save('timing',out)
for r in out:
    if r['mode']=='K' and r['swap']=='best':print(r['bath'],r['time'],*[round(r[k],5) for k in ('keep','changed','effect','lo','hi')])
