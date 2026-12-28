from calibrate import *
def ci(v):
    return np.array([v.mean(),*np.quantile(v[I].mean(1),[.05/6,1-.05/6])]).round(6)
I=np.random.default_rng(314).integers(128,size=(20000,128))
a=np.zeros((128,9,2,len(M),24,9))
with gzip.open('B.csv.gz','rt') as f:
    r=csv.reader(f);next(r)
    for i,row in enumerate(r):
        s,u,c,name=row[:4]
        d,l,t,ye,yw,be,bw,me,mw,ae,aw,pe,pw,z,g,mm,dd,hh=map(float,row[4:])
        assert g==[ye,yw][int(z)] and z==vote([pe,pw],t)
        v=[ye,yw]
        a[int(s)-370000,U.index(int(u)),int(c)-1,M.index(name),int(d)//4-1]=[
            g,v[int(mm)],v[int(dd)],v[int(hh)],int(me>=0)+int(mw>=0),
            [me,mw][int(z)]>=0,ae,((ye-pe)**2+(yw-pw)**2)/2,max(v)]
assert i+1==128*9*2*7*24
A=a[:,:,:,:,13:]
Z=A.mean((2,4))
with open('Bmeans.csv','x') as f:
    w=csv.writer(f)
    w.writerow('period method gain readable selectedReadable alphaE mse maxGain'.split())
    for j,u in enumerate(U):
        for h,m in enumerate(M):
            v=Z[:,j,h].mean(0)
            w.writerow([u,m,v[0],*v[4:]])
        print(u,Z[:,j,:,0].mean(0).round(4),'fixed',Z[:,j,0,:4].mean(0).round(4))
Y=Z.mean(1)
for j,m in enumerate(M):
    print(m,Y[:,j,[0,4,5,6,7]].mean(0).round(5),ci(Y[:,4,0]-Y[:,j,0]))
print('fixed',Y[:,0,:4].mean(0))
for j in [0,2,3]:print(j,ci(Y[:,0,1]-Y[:,0,j]))
print('nonaligned',Z[:,np.array(U)%4!=0,:,0].mean((0,1)))
print('oracle',Y[:,0,8].mean())
