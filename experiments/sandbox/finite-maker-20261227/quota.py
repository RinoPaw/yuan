from trial import *
from machine import Body
from collections import Counter,defaultdict
class Window(Body):
    def use(self,cue,flow,token,sealed,disconnected):
        if flow and 64<=int(token)<=97:
            if cue in 'UVCD':
                self.nold+=1
                sealed=self.nold>self.k
            else:
                self.nef+=1
                sealed=not self.earn
            if not sealed: self.accepted.append(token)
        return super().use(cue,flow,token,sealed,disconnected)

def test(d):
    d.mkdir()
    counts=defaultdict(Counter)
    needs=defaultdict(set)
    errors=[]
    n=0
    with gzip.open(d/'events.jsonl.gz','wt',compresslevel=2) as f,(d/'cases.csv').open('w',newline='') as h:
        w=csv.writer(h)
        w.writerow('world k branch oldhits efhits accepted valid97 made97 EF77 GH113 first8 last8 full lost97 debit97'.split())
        for uv in ('12','21'):
            b=fork(uv)
            span(b,'limit13',dict(zip(KEY,map(int,uv))),1,16)
            for cd in (''.join(x) for x in product('12345',repeat=2)):
                seed=deepcopy(b)
                span(seed,'limit13',dict(zip(KEY,map(int,uv+cd))),17,63)
                assert len(seed.stock)==0
                for ef in FUTURES:
                    stem=uv+cd+ef
                    for k,mode in list(product(range(15),('take','hold')))+[(4,'noWrite')]:
                        run=deepcopy(seed)
                        run.__class__=Window
                        run.k=k
                        run.earn=mode!='hold'
                        run.nold=run.nef=0
                        run.accepted=[]
                        mid=span(run,'no_ef' if mode=='noWrite' else 'limit13',dict(zip(KEY,map(int,stem))),64,97)
                        dump(f,[stem,k,mode,mid])
                        bal=seed.e
                        for r in mid:
                            bal+=3*r[3]-r[4]-int(r[11]!=None)-int(r[13]!=None)
                            assert r[5]==bal and bal>=0
                        paid=sum(1-r[4] for r in mid)
                        missing=sum(r[2]==None for r in mid)
                        built=[r[11] for r in mid if r[11]]
                        assert [x[4] for x in built]+list(run.stock)==run.accepted
                        assert all(x[3]=='49M' for x in built)
                        ready=code(run.part('M'))=='01'
                        expected=13-(11-ef.count('7')) if mode=='take' else 13
                        if (k>=expected)!=ready: errors.append([stem,k,mode,'deadline'])
                        if ready: needs[(ef,mode)].add(k)
                        for gh in FUTURES:
                            world=stem+gh
                            last=span(deepcopy(run),'limit13',dict(zip(KEY,map(int,world))),98,138)
                            dump(f,[gh,last])
                            pick=lambda lo: ''.join('_' if r[2] is None else str(r[2]) for r in last[lo-98:lo-98+8])
                            nxt=last[15][-1][6:]==gh
                            firstuse=pick(114)==gh+stem
                            final=pick(131)==gh+stem
                            full=ready and nxt and firstuse and final
                            efpass=mid[13][-1][4:6]==ef
                            w.writerow([world,k,mode,run.nold,run.nef,len(run.accepted),int(ready),len(built),int(efpass),int(nxt),int(firstuse),int(final),int(full),missing,paid])
                            counts[str(k)+'/'+mode].update(n=1,valid=int(ready),EF=int(efpass),GH=int(nxt),early=int(firstuse),late=int(final),full=int(full),missing=int(missing>0),unpaid=int(paid>0))
                            if (k>=expected)!=full: errors.append([world,k,mode,'full'])
                            n+=1
    assert n==24800
    rescue=Counter()
    with open('out/metrics.csv') as f:
        for r in csv.DictReader(f):
            if r['arm']=='aid': rescue.update(n=1,restored=int(r['actual4']==r['final8']=='1'),three_valid=int(r['readyM']=='3'),primary=int(r['full']))
    results=dict(n=n,errors=errors,old_min={a+'/'+b:min(x) for (a,b),x in needs.items()},results=counts,rescue=rescue)
    (d/'audit.json').write_text(json.dumps(results,indent=2)+'\n')
    print(n,len(errors))
FUTURES=('66','67','76','77')
if __name__=='__main__': test(Path(sys.argv[1]))
