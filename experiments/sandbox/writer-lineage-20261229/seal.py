"""Keep intake feedback and energy. Withhold only the 131..146 material."""
from collections import deque, Counter
from copy import deepcopy
from pathlib import Path
import csv, gzip, json, statistics, math, random, sys
import probe

def serial(x):
    return json.dumps(x,separators=(',',':'))

def project(p):
    # The recorded stock level and the token in a build are allowed to differ.
    item=p[9]
    return p[:5]+p[6:9]+[(item[:4]+item[5:]) if item else None]+p[10:]

def main(prev,delayed,out):
    assert probe.digest(prev/'events.jsonl.gz')=='24ef1171c461a80720d09e4a45a364ae860d8a48e9e0f5d0abda629a12f29fc4'
    assert probe.digest(delayed/'events.jsonl.gz')=='d9213fe99577928065949060984e40969e01f0dac0adad3a9fee865ae7ccd432'
    assert probe.digest(delayed/'cases.csv')=='a8e3f217d306449f6d8c54920432d951b3cfba835af4d4339835044263fd8647'
    out.mkdir()
    H,E=probe.bootstrap(out)
    E.SCRIPT+=('EF'*123)[:245]
    def run(base,seal,targets,ready):
        b=deepcopy(base)
        stock=deque(base.stock)
        wallet=b.balance()
        lines=[]
        answers=[]
        ok=True
        n=0
        for j,(start,learn,length) in enumerate([(131,14,16),(147,0,16),(163,16,18)]+[(181+35*i,16,35) for i in range(7)]):
            mode='seal_ef' if seal and j==0 else 'abundant'
            goal=targets[j]
            if learn:
                steps=E.span(b,mode,goal,start,start+learn-1)
                ans=[b.act('E'),b.act('F')]
                answers.append(ans)
                steps+=E.span(b,mode,goal,start+learn,start+length-1)
                ok=bool(ok and ans==[goal['E'],goal['F']] and steps[learn][3] and steps[learn+1][3])
            else:
                steps=E.span(b,mode,goal,start,start+length-1)
            for r in steps:
                t,action,hit,paid,e,bins,reader,writer,v,item,gone,share=H.s.P.pack(r)
                assert t==131+len(lines) and hit==int(action==goal['EF'[(t-1)%2]])
                wallet+=192*hit
                assert paid==int(wallet>=64)
                if hit:
                    if seal and t<=146: n+=1
                    else: stock.append(str(t))
                if item: assert item[4]==stock.popleft()
                wallet-=64*(paid+bool(item)+bool(share))
                assert wallet>=0 and wallet//64==e and len(stock)==bins
                lines.append(H.s.P.pack(r))
        assert len(lines)==295 and b.balance()==wallet and list(stock)==list(b.stock)
        assert n==b.sealed-base.sealed
        prod=any(p[9] and p[9][0]!='M' and p[9][3] not in ('0M','16M') for p in lines[:16])
        return int(ready and prod and ok),lines,n,answers

    starts=[0,1]*256
    random.Random('handoff-v1-80000').shuffle(starts)
    data=[]
    ex=None
    with gzip.open(prev/'events.jsonl.gz','rt') as f, gzip.open(delayed/'events.jsonl.gz','rt') as g, \
          (delayed/'cases.csv').open() as c, (out/'cases.csv').open('w',newline='') as dest, \
          gzip.GzipFile(filename=str(out/'events.jsonl.gz'),mode='wb',compresslevel=2,mtime=0) as log:
        tab=csv.DictReader(c)
        for i,start in enumerate(starts):
            unit=json.loads(next(f))
            assert unit[1]['id']==400000+i
            for q in probe.ORDERS:
                prior=json.loads(next(f))
                for _ in range(3): next(f)
                ident,order,goals,branches,active,made=json.loads(next(g))
                result=next(tab)
                assert (ident,order)==(400000+i,q) and prior[1:3]==[q,'light']
                assert (int(result['world']),result['order'])==(ident,q)
                d,events,cuts,head,stat,stream,bill,pre,tail,base=probe.history(H,E,i,start,q,'light')
                assert serial([stat,stream,bill,probe.parts(base),list(base.stock)])==serial(prior[3:8])
                ef=dict(zip('EF',map(int,d['ef'])))
                targets=[ef,ef,unit[5]]+goals
                native,ref,n0,ans0=run(base,False,targets,stat['ready'])
                test,trace,n,ans=run(base,True,targets,stat['ready'])
                joined=prior[8]['native'][1]+prior[9]+prior[12]['native'][1]+sum([b[1] for b in branches['native']],[])
                assert n0==0 and serial(ref)==serial(joined) and native==int(result['native'])
                same=int(ans==ans0 and all(project(a)==project(b) for a,b in zip(ref,trace)))
                if same: assert native==test
                blocked=int(result['chain'])
                altered={}
                for x,y in zip(ref,trace):
                    assert not (y[9] and 131<=int(y[9][4])<=146)
                    if x[9] and y[9] and x[9][1]==y[9][1] and x[9][4]!=y[9][4]:
                        altered[x[9][1]]=[x[9][4],y[9][4]]
                relevant=[v for v in active if v[4]]
                swapped=bool(relevant and all(v[1] in altered for v in relevant))
                counter=int(blocked and native and test and same and swapped)
                if counter and not ex:
                    r=relevant[0]
                    ex=dict(id=ident,order=q,writer=r[1],use=r[0],tokens=altered[r[1]],sealed=n)
                row=dict(world=ident,order=q,native=native,sealed=test,lost=int(native and not test),
                         gained=int(test and not native),was_cut=blocked,still_passed=blocked*test,
                         same=same,sealed_tokens=n,counterexample=counter,
                         minimum_stock=min(p[5] for p in trace))
                if not data:
                    writer=csv.DictWriter(dest,fieldnames=list(row))
                    writer.writeheader()
                writer.writerow(row)
                log.write((serial([ident,q,trace,ans])+'\n').encode())
                data.append(row)
            if (i+1)%128==0: print(i+1,flush=True)
        assert not f.readline() and not g.readline() and next(tab,None) is None
    assert len(data)==1024
    def stats(rows):
        sums={k:sum(r[k] for r in rows) for k in list(rows[0])[2:-1]}
        minimum=[r['minimum_stock'] for r in rows if r['native']]
        sums['stock_low_passed']=[min(minimum),statistics.median(minimum),max(minimum)]
        return sums
    delta=[r['native']-r['sealed'] for r in data]
    v=[(delta[j]+delta[j+1])/2 for j in range(0,1024,2)]
    report=dict(totals=stats(data),by_order={q:stats([r for r in data if r['order']==q]) for q in probe.ORDERS},
                mean=statistics.mean(v),se=statistics.stdev(v)/math.sqrt(512),example=ex)
    (out/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
    print('complete',len(data))


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
