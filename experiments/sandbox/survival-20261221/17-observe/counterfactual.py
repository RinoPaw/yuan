from orchard import *
from statsB import ci
v=np.loadtxt('fruit.csv.gz',skiprows=1,delimiter=',')
gain=np.zeros((len(v),2))
for j,row in enumerate(v):
    s,t,d,e,q,day,dt,w,p,b,a,h,tie,access,y,seen,no,yes,H,G=row
    if p<2:continue
    for k,m in enumerate((no,yes)):
        cur,cue=after(int(p),b,a,int(day),int(dt),int(w),k)
        assert m==cur
        gain[j,k]=branch((d,e,q),cur,3,cue)-H
        if k==h:assert abs(G-H-gain[j,k])<1e-10
old=v[:,8]>=2;dt=v[:,6]
for lo,hi in ((2,5),(6,9),(10,12)):
    valid=old&(dt>=lo)&(dt<=hi)
    z=gain[valid]
    r=(valid*(gain[:,1]-gain[:,0])).reshape(256,432).sum(1)/valid.reshape(256,432).sum(1)
    print(lo,hi,'gain home relative',z.mean(0),'difference',ci(r,.025),'advantage switches to yes/no',sum((z[:,0]<=0)&(z[:,1]>0)),sum((z[:,0]>0)&(z[:,1]<=0)))
