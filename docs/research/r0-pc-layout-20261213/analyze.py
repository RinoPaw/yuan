"""Q. Standard library. Use on an unchanged repository checkout."""
import csv,gzip,statistics,sys,math,hashlib,io
from collections import defaultdict,Counter
from pathlib import Path
root=Path(__file__).resolve().parent
modes='base fw vac best'.split()
def rows():
    for i in range(8):
        with gzip.open(root/f'raw{i}.csv.gz','rt',encoding='utf8',newline='') as f:
            yield from csv.DictReader(f)
def pack(src):
    with src.open('rb') as f:
        head=f.readline()
        batches=[bytearray(head) for _ in range(8)]
        for row in f:
            idx=(int(row.split(b',',1)[0])-12645001)//8
            assert 0<=idx<8
            batches[idx].extend(row)
    for i,d in enumerate(batches):
        path=root/f'raw{i}.csv.gz'
        if path.exists():assert gzip.decompress(path.read_bytes())==d
        else:path.write_bytes(gzip.compress(d,compresslevel=6,mtime=0))
def save(name,records):
    buf=io.StringIO()
    wr=csv.DictWriter(buf,fieldnames=records[0],lineterminator='\n')
    wr.writeheader();wr.writerows(records)
    f=root/(name+'.csv')
    content=buf.getvalue().encode()
    if f.exists():assert f.read_bytes()==content,name
    else:f.write_bytes(content)
def analyze():
    sums=defaultdict(Counter);nums=defaultdict(Counter);counts={1:Counter(),3:Counter()}
    seen=set()
    for x in rows():
        assert None not in x and len(x)==460
        def I(n):return int(x[n])
        a=I('bath');s=I('seed');w=I('win')
        key=s,a,w
        assert key not in seen and 0<=w<96 and I('z')==s<<32|a<<28|w<<12
        seen.add(key)
        assert 400000+32768*w<I('tick')<=400000+32768*(w+1)
        assert math.exp(-.4)/4<=float(x['u'])<.5
        ct=counts[a];ct['origins']+=1
        v={'merge':int(I('physical')>0),'early_merge':int(0<I('physical')<=2048),'same_id':int(I('same')>0)}
        ids=list(map(int,x['ids'].split()))
        assert (I('KF0')+1,I('KW0')-1,I('KZ0'))==(I('DF0'),I('DW0'),I('DZ0'))
        assert I('Krng')==I('Drng')
        if I('physical'):assert x['Kfinal']==x['Dfinal']
        for m in 'KD':
            for nm in ('F','W','Z','opp'):
                for t in ('0','2048',''):v[m+nm+t]=I(m+nm+t)
            net=I(m+'fwd')-I(m+'rev')
            assert net==x['post'].count('9')+(m=='D')+I(m+'add')-I(m+'lost')-I(m+'finalF')
            assert I(m+'E')==I(m+'work')+I(m+'heat')
            v[m+'netLong']=net
            v[m+'addLong']=I(m+'add');v[m+'lostLong']=I(m+'lost')
            postids=list(map(int,x[m+'ids'].split()))
            for i,field in enumerate(('c','supp'),1):
                assert (ids[I(field)] not in postids)==bool(I(m+'exit'+str(i)))
            ex=bool(I(m+'exit1') and I(m+'exit2'))
            v[m+'exit']=int(ex)
            ct[m+'exit']+=ex
            assert ex==bool(x[m+'nF'])
            for r,n in [('fw','nF'),('vac','nV'),('best','bestX')]:
                v[m+r+'ok']=int(ex and I(m+n)>=(0 if r=='best' else 1))
                ct[m+r+'ok']+=v[m+r+'ok']
            for l in range(1,5):
                start=m+str(l)
                if ex:assert I(m+'sham')==I(m+'1basehash')
                for k in modes:
                    p=start+k
                    if ex:
                        assert I(p+'rng')==I(start+'baserng')
                        assert I(p+'need')<=I(p+'n')<=I(p+'all')
                        assert bool(I(p+'n'))==bool(I(p+'first'))
                        if k=='base':assert I(p+'opp')==I(m+'opp')
                        else:assert (I(p+'x')>=0)==v[m+k+'ok']
                        if I(p+'x')<0:assert I(p+'hash')==I(start+'basehash')
                    for metric,field in [('work','n'),('necessary','need'),('twice','n'),('net','net'),('in','in'),('out','out'),('op','opp'),('any','all')]:
                        val=I(p+field) if ex else 0
                        if metric in ['work','necessary','any','twice']:val=int(val>=(2 if metric=='twice' else 1))
                        col=m+k+metric
                        v[col]=v.get(col,0)+val/4
                    if ex and k!='base':
                        for sign,ok in [('gain',I(start+'basen')>0 and not I(p+'n')),('loss',not I(start+'basen') and I(p+'n')>0)]:
                            ct[m+k+sign]+=int(ok)
            for metric in ['work','necessary','twice','net','in','out','op','any']:
                y=v[m+'base'+metric]
                v[m+'effect'+metric]=y-(v[m+'fw'+metric]+v[m+'vac'+metric])/2
                for k in modes[1:]:
                    diff=y-v[m+k+metric]
                    v[m+'vs'+k+metric]=diff
                    if v[m+k+'ok']:v[m+'matched'+k+metric]=diff
        both=v['Kexit']*v['Dexit'];ct['both']+=both
        for n in list(v):
            if n.startswith('K') and 'D'+n[1:] in v and 'matched' not in n:
                v['delta'+n[1:]]=v[n]-v['D'+n[1:]]
        if both:
            for n in ['deltabasework','deltaeffectwork','Keffectwork']:v['both'+n]=v[n]
        for n,y in v.items():sums[s,a][n]+=y;nums[s,a][n]+=1
    worlds=[];table=defaultdict(dict)
    for (s,a),d in sorted(sums.items()):
        row=dict(seed=s,bath=a,origins=nums[s,a]['merge'])
        for name in sorted(d):
            value=d[name]/nums[s,a][name]
            row[name]=value;table[name,a][s]=value
        worlds.append(row)
    assert len(worlds)==128
    cols=sorted(set().union(*[set(r) for r in worlds]))
    save('worlds',[{k:r.get(k,'') for k in cols} for r in worlds])
    save('counts',[dict(bath=a,**d) for a,d in counts.items()])
    result=[]
    for name in sorted(set(n for n,a in table)):
        x,y=table[name,1],table[name,3]
        for a,v in [(1,x),(3,y),(13,{s:x[s]-y[s] for s in x.keys()&y.keys()})]:
            n=len(v)
            if not n:continue
            mean=statistics.mean(v.values())
            # No interval for conditional strata with missing worlds.
            half=1.99834054252*statistics.stdev(v.values())/8 if n==64 else None
            split=lambda h:statistics.mean(z for s,z in v.items() if (s>12645032)==h) if n==64 else ''
            result.append(dict(metric=name,bath=a,n=n,mean=mean,lo=mean-half if half is not None else '',hi=mean+half if half is not None else '',half1=split(False),half2=split(True)))
    save('summary',result)
    print('Verified',len(seen),'windows,',sum(c['Kexit']+c['Dexit'] for c in counts.values()),'eligible histories')
if __name__=='__main__':
    assert __debug__
    if len(sys.argv)>1:pack(Path(sys.argv[1]))
    analyze()
