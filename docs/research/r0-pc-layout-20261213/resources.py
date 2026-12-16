"""R analysis by seed. Effect contrasts all use changed minus original."""
from analyze import *
from itertools import islice
def packR(file):
    with file.open('rb') as f:
        head=f.readline();batches=[bytearray(head) for _ in range(8)]
        for row in f:batches[(int(row.split(b',')[0])-12645001)//8].extend(row)
    for i,d in enumerate(batches):
        path=root/f'resource{i}.csv.gz'
        if path.exists():assert gzip.decompress(path.read_bytes())==d
        else:path.write_bytes(gzip.compress(d,compresslevel=6,mtime=0))
def records():
    for i in range(8):
        with gzip.open(root/f'resource{i}.csv.gz','rt',encoding='ascii') as f:
            for x in csv.DictReader(f):
                assert None not in x
                yield {k:int(v) for k,v in x.items()}
def score():
    d=defaultdict(Counter);counts=defaultdict(Counter);n=Counter()
    changes=Counter()
    it=records()
    while True:
        series=list(islice(it,4))
        if not series:break
        assert len(series)==4
        base,off,good,g_off=series
        s,a,w,k=[base[x] for x in ('seed','bath','win','rep')]
        n[s,a]+=1
        for name,r,mode in zip(('B','Boff','P','Poff'),series,[(0,0),(0,1),(1,0),(1,1)]):
            assert [r[x] for x in ('seed','bath','win','rep','rng')]==[s,a,w,k,base['rng']]
            assert (r['P'],r['stop'])==mode
            assert r['E']==r['work']+r['heat'] and r['F0']+r['in']-r['out']-r['F1']==r['fwd']-r['rev']
            if r['stop']:
                assert not(r['tagF'] or r['tagW'] or r['tag0'])
                assert bool(r['refused'])==bool(series[2*r['P']]['tagF']+series[2*r['P']]['tagW'])
                if not r['refused']:assert r['hash']==series[2*r['P']]['hash']
            for l in '012':
                assert r['relay'+l]<=r['direct'+l]<=r['stock'+l]+r['input'+l]
            assert r['tag0']<=r['tagF']
            early=r['tag0']+r['stock0']+r['input0']
            other=r['stock1']+r['input1']
            metrics=dict(early=early>0,earlyRepeated=early>=2,earlyTag=r['tag0']>0,
                  earlyOther=early>r['tag0'],other=other>0,old=r['stock1']>0,new=r['input1']>0,
                  otherCount=other,tag=r['tag1']>0,total=other+r['tag1']>0,repeated=other+r['tag1']>=2,
                  late=r['stock2']+r['input2']>0,lateTag=r['tag2']>0,
                  helped=r['direct1']>0,needed=r['relay1']>0,
                  everHelped=sum(r['direct'+i] for i in '012')>0,everNeeded=sum(r['relay'+i] for i in '012')>0,
                  blocked=r['refused']>0,net=r['fwd']-r['rev'],add=r['in'],lost=r['out'])
            for t,val in metrics.items():
                d[s,a][name+'_'+t]+=val;counts[a,name][t]+=val
        for lab,b,p in [('on',base,good),('off',off,g_off)]:
            delta=int(bool(p['stock1']+p['input1']))-int(bool(b['stock1']+b['input1']))
            changes[a,lab,delta]+=1
    assert sum(n.values())==1717*32 and len(n)==128
    save('resource_counts',[dict(bath=a,arm=x,trials=sum(k for (s,h),k in n.items() if h==a),**c) for (a,x),c in counts.items()])
    worlds=[];data=defaultdict(dict)
    for (s,a),c in sorted(d.items()):
        assert n[s,a]%32==0
        y={name:v/n[s,a] for name,v in c.items()}
        for metric in metrics:
            y['on_'+metric]=y['P_'+metric]-y['B_'+metric]
            y['off_'+metric]=y['Poff_'+metric]-y['Boff_'+metric]
            y['interaction_'+metric]=y['on_'+metric]-y['off_'+metric]
        worlds.append(dict(seed=s,bath=a,origins=n[s,a]//32,**y))
        for k,v in y.items():data[k,a][s]=v
    save('resource_worlds',worlds)
    stats=[]
    for k in sorted({k for k,a in data}):
        x,y=data[k,1],data[k,3]
        for a,z in [(1,x),(3,y),(13,{s:x[s]-y[s] for s in x})]:
            assert len(z)==64
            mu=statistics.mean(z.values());half=1.99834054252*statistics.stdev(z.values())/8
            stats.append(dict(metric=k,bath=a,mean=mu,lo=mu-half,hi=mu+half))
    save('resource_summary',stats)
    print('Verified',sum(n.values()),'quartets. Paired changes:',sorted(changes.items()))
if __name__=='__main__':
    assert __debug__
    if len(sys.argv)>1:packR(Path(sys.argv[1]))
    score()
