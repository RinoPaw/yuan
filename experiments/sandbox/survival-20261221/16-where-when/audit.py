from calibrate import *
def close(a,b):assert abs(a-b)<1e-9
with gzip.open('A.csv.gz','rt') as f:
    for i,r in enumerate(csv.DictReader(f)):
        d=int(r['day']);k=d-4*int(r['lag'])
        if d==4: past=[{0:6.},{0:0.}]
        for j,side in enumerate('EW'):
            for name,dt,b in [('delay',8,k),('receipt',8,k-4 if k>0 else k),('now',4,k),('shift',4,k-4 if k>0 else k)]:
                vals=[v for t,v in past[j].items() if t>0 and t<=d-dt]
                if b in past[j] and (b>0 and b<=d-dt or k==0):
                    target=past[j][b]
                else:target=sum(vals)/max(1,len(vals))
                close(target,float(r[name+side]))
        a=int(r['ridgeA']);past[a][d]=float(r['ye' if not a else 'yw'])
print(i+1,'A audited')
with gzip.open('B.csv.gz','rt') as f:
    for i,row in enumerate(csv.reader(f)):
        if i==0:continue
        m=row[3]
        d,l,t,ye,yw,be,bw,me,mw,ae,aw,pe,pw,z,g,mm,dd,hh=map(float,row[4:])
        if d==4:
            vals={(0,0):6.,(0,1):0.};acc=[[0.,0.],[0.,0.]]
        for j,rec in enumerate([me,mw]):
            close(rec,vals.get((d-4*l,j),-1.))
            n,h=acc[j if m=='local' else 0]
            a=min(1.,max(0.,n/h)) if h else float(m=='trust')
            close(a,[ae,aw][j])
        j=int(z);vals[d,j]=g
        b=[be,bw][j];v=[me,mw][j]
        if v>=0:
            a=acc[j if m=='local' else 0];a[0]+=(v-b)*(g-b);a[1]+=(v-b)**2
print(i,'B audited')
