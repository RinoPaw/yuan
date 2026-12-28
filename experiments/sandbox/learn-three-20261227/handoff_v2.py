"""Second endpoint. Engineering diagnostics on copies of the unmodified engine."""
from pathlib import Path
from collections import defaultdict,Counter
from itertools import product
import json,sys,gzip,csv
from experiment import drive,first,middle,compact_fork,output,FUTURES
MODES=['native','share','sham','wrong','idle']+['scan'+str(j) for j in range(8)]
LABELS='UVCDEFGH'
def canonical(obj):
    return json.loads(json.dumps(obj))
def standby(b):
    return {s:x[1].tag for s,x in b.rack.items() if len(x)==2}
def match(rows):
    return [r[:5]+r[6:] for r in rows]

def one(h,g,t,c,mode,freeze):
    b=h[0]
    prior=standby(b)
    e=b.e
    r,_=drive(h,g,c,t,'no_ef' if freeze else 'live',None)
    shared=mode in ('share','sham','wrong')
    scan=mode.startswith('scan') or mode=='idle'
    addr=LABELS[(t-1+(int(mode[-1]) if mode.startswith('scan') else 0))%8] if scan else c
    row=LABELS.index(addr)//2
    slot='R'+str(row)
    col=LABELS.index(addr)%2
    dest=prior.get(slot)
    available=bool(dest and standby(b).get(slot)==dest)
    changed=r['value'] is not None and r['value']!=r['a']
    cost=int(scan or shared and changed and available)
    tag=val=before=None
    skipped=int(cost and b.e==0)
    paid=cost-skipped
    if paid:
        b.e-=1
        if available and mode not in ('idle','sham'):
            cell=b.rack[slot][1]
            tag=cell.tag
            if shared:
                assert b.part('W'+str(r['a'])).tag==r['writer'] or r['writer'] in r['retired']
                val=r['value']
            else:
                val=b.part(slot).data[col]
            col=1-col if mode=='wrong' else col
            pair=list(cell.data)
            before=pair[col]
            pair[col]=val
            cell.data=tuple(pair)
    assert e+3*r['hit']-r['paid']-int(bool(r['built']))-paid==b.e>=0
    r['e']=b.e
    from experiment import compact
    return compact(r),[t,addr,paid,skipped,tag,col,before,val]

def reference():
    out={}
    with gzip.open('out/events.jsonl.gz','rt') as f:
        for line in f:
            if line.startswith('["root",'):
                _,u,p,records=json.loads(line)
                if not p: assert canonical(first(u,False)[2])==records
            if not (line.startswith('["mid",') and ',"live",' in line): continue
            _,uv,old,cd,_,records,_,_,_=json.loads(line)
            out[uv,old,cd]=records
            for j in FUTURES:
                _,ef,rows,_=json.loads(next(f))
                assert j==ef
                out[uv,old,cd,ef]=rows
    assert len(out)==500
    return out

def sequence(d):
    refs=reference()
    d.mkdir()
    summary=defaultdict(Counter)
    firsts=Counter()
    problems=[]
    n=0
    with gzip.open(d/'events.jsonl.gz','wt',compresslevel=2) as log,(d/'metrics.csv').open('w',newline='') as table:
        csvout=csv.writer(table)
        csvout.writerow('uv old cd ef mode block copy72 raw72 read86 read87 first repeat final96 paid64_87 paid64_96 min_e'.split())
        for uv,old,cd in product(('12','21'),(4,0),(''.join(x) for x in product('12345',repeat=2))):
            h,m,_,g=middle(first(uv,False),uv,cd,old,'live',None)
            assert canonical(m)==refs[uv,old,cd]
            cohort={q[0].tag for q in h[0].rack.values()}
            assert len(cohort)==12
            for ef in FUTURES:
                g.update(zip('EF',map(int,ef)))
                base_cost={}
                for mode in MODES:
                    run=compact_fork(h)
                    b=run[0]
                    rows=[]
                    fees=[]
                    snapshots={}
                    for t,c in enumerate('EF'*7+'EFUVCD'+'UVCD',64):
                        line,fee=one(run,g,t,c,mode,False)
                        rows.append(line)
                        fees.append(fee)
                        if t in (72,74,77,83,86,87):
                            snapshots[t]=[output(b,'EF'),[[p.tag,p.data,p.end] for p in b.rack['R2']]]
                    if mode=='native':
                        assert canonical(rows[:20])==refs[uv,old,cd,ef]
                        natural=match(rows)
                    assert match(rows)==natural
                    assert all(x[4] for x in rows) and not any(x[3] for x in fees)
                    assert rows[8][11][0]=='R2' and rows[8][11][3]==(6,6)
                    dest=rows[8][11][1]+'/R2'
                    assert snapshots[86][0]==ef and snapshots[86][1][0][2]==87
                    assert snapshots[86][1][1][0]==dest==snapshots[87][1][0][0]
                    assert snapshots[86][1][0][0] in rows[-1][12]
                    answer=''.join(str(x) for x in snapshots[86][1][1][1])
                    assert answer==snapshots[87][0]
                    replay=[6,6]
                    for line,fee in zip(rows,fees):
                        t,addr,pay,skip,tag,j,prior,v=fee
                        if tag==dest:
                            assert pay and replay[j]==prior
                            if mode.startswith('scan'):
                                assert v==int(ef[j]) or t<=74
                            elif mode in ('share','wrong'):
                                assert v==line[10] and line[9].endswith('/W6') and v==7
                                assert j==('EF'.index(line[1])^int(mode=='wrong'))
                            else: raise AssertionError('unexpected intervention')
                            replay[j]=v
                    assert tuple(replay)==snapshots[87][1][0][1]
                    before=sum(z[2] for z in fees)
                    base_cost[mode]=before
                    if mode in ('sham','wrong'): assert before==base_cost['share']
                    if mode.startswith('scan'): assert before==base_cost['idle']
                    json.dump([uv,old,cd,ef,mode,rows,fees,snapshots],log,separators=(',',':'))
                    log.write('\n')
                    for block in (0,1):
                        child=compact_fork(run)
                        branch=[]
                        costs=[]
                        for t,c in enumerate('EFEFUVCDU',88):
                            line,fee=one(child,g,t,c,mode,block)
                            branch.append(line)
                            costs.append(fee)
                        assert not any(x[3] for x in costs) and all(r[4] for r in branch)
                        retired=[x for r in rows+branch for x in r[12]]
                        assert len(retired)==len(cohort) and set(retired)==cohort
                        assert all(r[8]==dest for r in branch[:4])
                        firstuse=''.join(str(r[2]) for r in branch[:2])
                        second=''.join(str(r[2]) for r in branch[2:4])
                        final=output(child[0],'EFUVCD')
                        assert firstuse==answer and final[2:]==uv+cd and all(r[3] for r in branch[4:])
                        if block:
                            assert firstuse==second and all(r[10] is None for r in branch[:4])
                        feeall=before+sum(x[2] for x in costs)
                        low=min(x[5] for x in rows+branch)
                        n+=1
                        csvout.writerow([uv,old,cd,ef,mode,block,'66',rows[8][11][1],ef,answer,firstuse,second,final,before,feeall,low])
                        json.dump([block,branch,costs,final],log,separators=(',',':'))
                        log.write('\n')
                        for index in (str(old)+'/'+ef,'all'):
                            ctr=summary[index+'/'+mode+'/'+str(block)]
                            ctr.update(n=1,first=int(firstuse==ef),repeat=int(second==ef),final=int(final==ef+uv+cd),paid=before,total=feeall)
                        if not block:
                            firsts[mode+'/'+ef+'/'+firstuse]+=1
                        good=mode=='share' or mode.startswith('scan')
                        expected=ef if good else ef[::-1] if mode=='wrong' else '66'
                        if firstuse!=expected or (not block and mode!='wrong' and second!=ef):
                            problems.append([uv,old,cd,ef,mode,block])
    assert n==10400
    (d/'audit.json').write_text(json.dumps(dict(histories=n,paired=400,Summary=summary,firsts=firsts,issues=problems),indent=2)+'\n')
    print('histories',n,'exceptions',len(problems))
    if problems: raise SystemExit(2)

if __name__=='__main__':
    sequence(Path(sys.argv[1]))
