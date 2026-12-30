"""Paired development forks at fixed boundaries. Launch in this directory."""
import collections, copy, csv, gzip, hashlib, json, math, random, statistics, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
META = json.loads((ROOT/'inputs.json').read_text())
OLD = ('sham', 'born', 'cd', 'all')
NEW = ('sham', 'born', 'earned', 'all', 'blind')
ARMS = ('light', 'birth', 'hybrid', 'both')
ORDERS = ('010','101')
N = 512


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def bootstrap(out):
    for p, sha in META['sources'].items():
        b = (ROOT.parent/p).read_bytes()
        assert hashlib.sha1(b'blob %d\0' % len(b)+b).hexdigest() == sha, p
    def dep(name):
        return str(ROOT.parent/(name+'-20261227'))
    sys.path.insert(0, dep('memory-handoff'))
    sys.argv = [sys.argv[0], dep('finite-maker'), str(out), dep('adaptive-trust'),
                dep('query-value'), dep('supply-switch')]
    import receipt
    H = receipt.h
    H.N, H.OFFSET = N, 80000
    E = H.s.E
    assert E.SCRIPT == 'UV'*8+'CD'*57+'EF'*8
    E.SCRIPT += 'EF'*17
    return H, E


def audit(old):
    for name,sha in META['historical'].items():
        assert digest(old/name)==sha
    arms=('hybrid','none','birth','both','each','sample','quarter','clean','light')
    totals={a:collections.Counter() for a in arms}
    with gzip.open(old/'events.jsonl.gz','rt') as f, (old/'cases.csv').open() as g:
        cases=csv.DictReader(g)
        for i in range(480):
            kind,d,*_=json.loads(next(f))
            assert kind=='unit' and d['id']==390000+i
            for q in ORDERS:
                for a in arms:
                    row=next(cases)
                    kind,s,b,_,last,ans,tail=json.loads(next(f))
                    assert (kind,s,b)==('case',q,a)
                    assert (row['i'],row['schedule'],row['arm'])==(str(i),q,a)
                    assert len(tail)==16
                    made={r[9][1] for r in tail if r[9]}
                    good=int(row['joint'])
                    ef=int(ans==list(map(int,d['ef'])) and tail[14][2] and tail[15][2])
                    prod=int(any(r[9] and r[9][0]!='M' and r[9][3] not in ('0M','16M') for r in tail))
                    assert good==int(row['ready'])*ef*prod
                    totals[a].update(n=1,joint=good)
                    for label,index in [('writer',7),('reader',6),('relay',11)]:
                        hit=int(any(r[index] in made for r in tail))
                        totals[a].update({label:hit,label+'_joint':hit*good})
                    change=int(any(r[7] in made and r[8] is not None and r[8]!=r[1] for r in tail))
                    totals[a].update(changed=change,changed_joint=change*good)
        assert not f.readline() and next(cases,None) is None
    assert totals['light']['joint']==700 and totals['both']['joint']==736
    return totals


def history(H,E,i,start,q,arm):
    d,events,cuts,initial,head=H.prepare(i,start)
    assert d['id']==400000+i
    span=E.span
    snapshots=[]
    def watch(b,mode,goal,lo,hi,*args,**kw):
        if lo==131:
            snapshots.append(copy.deepcopy(b))
        return span(b,mode,goal,lo,hi,*args,**kw)
    E.span=watch
    try:
        stat,(rows,last,ans,tail)=H.s.sample(initial,d,events,cuts,q,arm)
    finally:
        E.span=span
    (base,)=snapshots
    assert base.balance()==stat['cutoff']
    return d,events,cuts,head,stat,rows,last,ans,tail,base


def parts(b):
    return {slot:[[p.tag,p.src,p.raw,p.end,p.data] for p in rack]
            for slot,rack in b.rack.items()}


def main():
    out=Path(sys.argv[1])
    old=Path(sys.argv[2]) if len(sys.argv)>2 else None
    out.mkdir()
    H,E=bootstrap(out)
    if old:
        (out/'historical.json').write_text(json.dumps(audit(old),indent=2)+'\n')
        print('historical audit complete',flush=True)

    class Hook(H.s.Agent):
        def signal(self,action,flow):
            tag,value=super().signal(action,flow)
            if tag is None: return tag,value
            w=self.part('W'+str(action))
            assert w.tag==tag
            gate=self.gate
            raw=int(w.raw)
            stop=(gate=='all' or (gate=='born' and 131<=w.end-48<=146)
                  or (gate=='cd' and 17<=raw<=130)
                  or (gate=='earned' and 131<=raw<=146))
            if gate=='blind': return tag,w.data[0]
            return tag, action if stop else value

    def trial(base,gate,goal,lo):
        b=copy.deepcopy(base)
        if gate!='native':
            b.__class__=Hook
            b.gate=gate
        end=144 if lo==131 else 178
        log=E.span(b,'abundant',goal,lo,end)
        ans=[b.act('E'),b.act('F')]
        log+=E.span(b,'abundant',goal,end+1,end+2)
        ok=int(ans==[goal['E'],goal['F']] and log[-2][3] and log[-1][3])
        return b,[ans,[H.s.P.pack(r) for r in log],ok]

    starts=[0,1]*(N//2)
    random.Random('handoff-v1-%d'%H.OFFSET).shuffle(starts)
    data=[]
    with gzip.GzipFile(filename=str(out/'events.jsonl.gz'),mode='wb',compresslevel=2,mtime=0) as f, (out/'cases.csv').open('w',newline='') as g:
        def record(row):
            f.write((json.dumps(row,separators=(',',':'))+'\n').encode())
        for i,start in enumerate(starts):
            for q in ORDERS:
                for a in ARMS:
                    d,events,cuts,head,stat,rows,last,pre,tail,b130=history(H,E,i,start,q,a)
                    target=dict(zip('EF',map(int,d['ef'])))
                    rng=random.Random('writer-shift-v1-'+str(d['id']))
                    goal={k:(target[k]+rng.randrange(1,8))%8 for k in 'EF'}
                    if q==ORDERS[0] and a==ARMS[0]:
                        record(['unit',d,events,cuts,head,goal])
                    first={}
                    for gate in ('native',)+OLD:
                        b,res=trial(b130,gate,target,131)
                        first[gate]=res
                        if gate=='native': original=b
                    assert first['native'][:2]==[list(pre),tail]
                    assert first['native']==first['sham']
                    row=dict(world=d['id'],order=q,arm=a,joint=stat['joint'])
                    for gate,(_,trail,ok) in first.items():
                        prod=any(p[9] and p[9][0]!='M' and p[9][3] not in ('0M','16M') for p in trail)
                        row['first_'+gate]=int(stat['ready'] and prod and ok)
                    assert row['first_native']==row['joint']
                    bridge=[H.s.P.pack(r) for r in E.span(original,'abundant',target,147,162)]
                    active=parts(original)
                    for p in tail:
                        if p[9]: assert active[p[9][0]][0][0]==p[9][1]
                    second={}
                    for gate in ('native',)+NEW:
                        _,res=trial(original,gate,goal,163)
                        second[gate]=res
                        row['next_'+gate]=int(row['joint'] and res[2])
                    assert second['native']==second['sham']
                    row['chain']=int(row['next_native'] and not row['first_cd'] and not row['next_earned'])
                    row['chain_blind']=int(row['chain'] and not row['next_blind'])
                    record(['case',q,a,stat,rows,last,parts(b130),list(b130.stock),first,bridge,
                            active,list(original.stock),second])
                    if not data:
                        writer=csv.DictWriter(g,fieldnames=list(row))
                        writer.writeheader()
                    writer.writerow(row)
                    data.append(row)
            if (i+1)%64==0: print(i+1,flush=True)
    totals={}
    for a in ARMS:
        x=[r for r in data if r['arm']==a]
        assert len(x)==N*2
        counts={k:sum(r[k] for r in x) for k in list(x[0])[3:]}
        by_order={q:{k:sum(r[k] for r in x if r['order']==q) for k in counts} for q in ORDERS}
        pairs={}
        for phase,gates in [('first',OLD),('next',NEW)]:
            for gate in gates:
                k=phase+'_'+gate
                diff=[r[phase+'_native']-r[k] for r in x]
                assert all(x[j]['world']==x[j+1]['world'] for j in range(0,len(x),2))
                vals=[(diff[j]+diff[j+1])/2 for j in range(0,len(x),2)]
                mean,se=statistics.mean(vals),statistics.stdev(vals)/math.sqrt(N)
                pairs[k]=dict(loss=diff.count(1),gain=diff.count(-1),mean=mean,se=se,
                              direction=bool(mean>2.5*se and mean>=.02))
        totals[a]=dict(counts=counts,by_order=by_order,pairs=pairs)
    (out/'summary.json').write_text(json.dumps(totals,indent=2)+'\n')
    print('complete',len(data))


if __name__=='__main__':
    main()
