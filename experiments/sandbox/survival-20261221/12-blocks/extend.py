from grow import *
Dnames=('open','extend','fixed','replay')
def one(seed,k,prior=None):
    pol=init('warmGateRandom',seed,())
    seen=set()
    seq=[]
    for j,(data,(kind,cy,terms,T)) in enumerate(stream(seed)):
        offer={n for n in seen if n>=3}
        if k=='extend':offer.update(n+1 for n in seen if 2<=n<4)
        if k=='fixed':offer={3,4}
        if k=='replay':offer=set(prior[j][3])
        assert offer.issubset({3,4})
        menu(pol,tuple((1,)*n for n in sorted(offer)))
        p,g,c,calls,_=trial(pol,data)
        assert sum(c)<=data[2]
        seen.update(len(t) for t in g if len(t)>=2)
        seq.append([np.mean((p-T)**2).item(),int(set(g)==set(terms)),sum(c),sorted(offer),sorted(seen),calls,kind])
    return seq
if __name__=='__main__':
    with gzip.open('extend.jsonl.gz','xt') as f:
        for i in range(354300,354324,2):
            streams={s:{k:one(s,k) for k in Dnames[:-1]} for s in (i,i+1)}
            for s in (i,i+1):
                streams[s]['replay']=one(s,'replay',streams[s^1]['extend'])
                print(json.dumps([s,streams[s]],allow_nan=False,separators=(',',':')),file=f,flush=True)
            print(i,time.process_time(),flush=True)
