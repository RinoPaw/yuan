from core import *
I=boot(128);M=[];E=[]
R=list(csv.DictReader(open('D.csv')))
assert len(R)==128*5*6
for ks in [(5,6),(3,4),(0,),(-1,),(5,),(6,)]:
    order=''.join(map(str,ks))
    for m in ('original','count','none','norm_original','norm_count'):
        a=[r for r in R if int(r['k']) in ks and r['method']==m]
        v=np.array([[float(r[f]) for f in ['hit','loss','offered','num','work']] for r in a]).reshape(128,len(ks),5).mean(1)
        if m=='original':ref=v
        assert np.array_equal(ref[:,2:],v[:,2:])
        M.append(dict(order=order,method=m,**dict(zip(['hit','loss','offered','num','work'],v.mean(0)))))
        for i,k in enumerate(['hit','loss']):
            d,lo,hi=ci(v[:,i]-ref[:,i],I)
            E.append(dict(order=order,method=m,metric=k,delta=d,lo=lo,hi=hi))
write('Dmeans',M);write('Deffects',E)
