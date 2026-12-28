from observe import *
class One:
    def __init__(self):
        self.P=np.eye(4)
        self.w=np.zeros(4)
    def take(self,z,tie,b):
        v=self.w@z
        return int(tie if v==b else v>b)
    def fit(self,z,g):
        v=self.P@z;k=v/(1+z@v)
        self.w+=k*(g-self.w@z)
        self.P-=np.outer(k,v)
def play(s):
    one=One();raw=One()
    rows=[]
    for row in run(s):
        _,t,d,e,q,y,m,coin,old,_,base,go,slow,g,*_=row
        z=feature((d,e,q))
        a=one.take(z,coin,0.)
        b=raw.take(z,coin,base)
        if a:one.fit(z,go-base)
        if b:raw.fit(z,go)
        rows.append([s,t,d,e,q,y,m,coin,old,base,go,slow,g,a,b,go if a else base,go if b else base])
    rand=np.random.default_rng([s,29]).permutation([v[13] for v in rows])
    return [v+[k] for v,k in zip(rows,rand)]
if __name__=='__main__':
    with gzip.open('B2.csv.gz','xt',compresslevel=2) as f:
        w=csv.writer(f);w.writerow('s t d e q y cue tie old home go slow oldgain a raw gain rawgain rand'.split())
        for s in range(379000,379256):w.writerows(play(s))
    print(time.process_time(),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
