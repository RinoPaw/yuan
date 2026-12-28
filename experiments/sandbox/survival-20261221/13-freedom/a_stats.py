from core import *
R=list(csv.DictReader(open('A.csv')))
I=boot(128);results=[]
for fam in ['even','sign']:
 for kind in ['ind','share']:
    print(fam,kind)
    V={}
    for m in ['winner','paid','rej','random','abs','old','shuffle']:
        L=[r for r in R if (r['fam'],r['kind'],r['method'])==(fam,kind,m)]
        assert [int(t['seed']) for t in L]==list(range(361000,361128))
        V[m]=np.array([[float(r[j]) for j in ['offer','hit','mse','extra','sourcehit']] for r in L])
        if kind=='ind' or m in ('old','shuffle'): print(m,np.round(V[m].mean(0),5))
    for x,y in [('abs','random'),('rej','random'),('old','shuffle'),('abs','paid')]:
        for i,k in enumerate(['offer','hit','mse']):
            a,b,c=ci(V[x][:,i]-V[y][:,i],I)
            results.append(dict(family=fam,kind=kind,method=x,ref=y,metric=k,diff=a,lo=b,hi=c))
            if fam=='even' and (kind=='ind' or x=='old'):print(x,y,k,a,b,c)
write('Aeffects',results)
