from core import *
R=list(csv.DictReader(open('E.csv')))
assert len(R)==3072
I=boot(256)
out=[]
for tag in ['deep','repeat','sign','mix','low','null','loud']:
    for k in [None]+([5,6] if tag in ('deep','repeat','sign','mix') else []):
        S=[r for r in R if r['tag']==tag and (k==None or int(r['k'])==k)]
        def get(key):
            return np.array([float(r[key]) for r in S]).reshape(256,-1)
        def group(x):return ci(x.mean(1),I)
        assert (get('seed')==np.arange(365000,365256)[:,None]).all()
        a,b,c=map(get,['oldloss','refit','loss'])
        d=dict(tag=tag,k=k,count=len(S),old=a.mean(),new=c.mean(),refit=b.mean(),delta=group(c-a),selection=group(b-a),fit=group(c-b),maxOld=a.max(),maxNew=c.max(),cost=get('cost').mean())
        if tag!='mix':
            d.update(hits=int(get('hit').sum()),hits2=int(get('hit2').sum()),deltaHit=group(get('hit2')-get('hit')),offered=int(get('offered').sum()))
        out.append(d)
write('Estats',out)
