from timing import *
def ci(v,q=.025):
    I=np.random.default_rng(243).integers(len(v),size=(20000,len(v)))
    return np.array([v.mean(),*np.quantile(v[I].mean(1),[q,1-q])]).round(6)
def testA():
    with gzip.open('A.csv.gz','rt') as f:
        data=list(csv.reader(f))
    D=np.array(data[1:],float).reshape(128,3,2,24,-1)
    with open('Adays.csv','x') as f:
        w=csv.writer(f);w.writerow(['period','day',*labels])
        for j,u in enumerate([47,48,49]):
            d=D[:,j,:,13:];assert np.all(d[:,:,:,1]==u)
            a=d[:,:,:,-18:-9];v=d[:,:,:,-9:]
            assert np.all(np.where(a==0,d[:,:,:,10:11],d[:,:,:,11:12])==v)
            for i in range(11):w.writerow([u,56+i*4,*v[:,:,i].mean((0,1))])
            print('period',u,'oracle',np.max(d[:,:,:,10:12],axis=3).mean().round(5))
            print('means',v.mean((0,1,2)).round(5))
            for b,c in [(1,2),(0,1),(0,3),(0,4),(0,5),(0,6),(0,7),(1,8)]:
                z=v[...,b]-v[...,c]
                print(labels[b],'-',labels[c],ci(z.mean((1,2))),np.sum(a[...,b]!=a[...,c]),(z>0).sum(),(z<0).sum())
if __name__=='__main__':testA()
