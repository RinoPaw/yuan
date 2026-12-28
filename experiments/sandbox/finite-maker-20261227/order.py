from trial import *
import trial
from collections import Counter
D=Path(sys.argv[1])
D.mkdir()
baseline={}
with gzip.open('out/events.jsonl.gz','rt') as f:
    for line in f:
        typ,*p=json.loads(line)
        if typ=='first': arm,uv,first=p
        if arm not in ('limit12','limit13'): continue
        if typ=='second': cd,second=p
        if typ=='third': ef,third=p
        if typ=='last':
            gh,last=p
            baseline[arm,uv+cd+ef+gh]=first+second+third+last
base=trial.SCRIPT
book={}
fail=[]
with gzip.open(D/'events.jsonl.gz','wt',compresslevel=2) as f,(D/'cases.csv').open('w',newline='') as fh:
    w=csv.writer(fh)
    w.writerow('case world M97 total_built63 energy63 ef77 gh113 original_scope eligible starts7 corrected'.split())
    for choice in ('limit12','limit13','skip7','skip6'):
        stat=Counter()
        for uv,cd,ef,gh in product(('12','21'),(''.join(x) for x in product('12345',repeat=2)),('66','67','76','77'),('66','67','76','77')):
            world=uv+cd+ef+gh
            goal=dict(zip(KEY,map(int,world)))
            b=fork(uv)
            arm=choice if choice.startswith('limit') else 'limit12'
            p=span(b,arm,goal,1,16)
            trial.ORDERED=tuple(s for s in ORDERED if not (choice.startswith('skip') and s=='W'+choice[-1]))
            q=span(b,arm,goal,17,63)
            trial.ORDERED=ORDERED
            z=span(b,arm,goal,64,97)
            ready=code(b.part('M'))=='01'
            tail=span(b,arm,goal,98,138)
            rows=p+q+z+tail
            ref=baseline[arm,world]
            assert [e[:5] for e in rows[:63]]==[e[:5] for e in ref[:63]]
            assert sum(bool(e[11]) for e in q)==sum(bool(e[11]) for e in ref[16:63])
            assert q[-1][5:8]==ref[62][5:8]
            if not choice.startswith('skip'): assert rows==ref
            if choice.startswith('skip'):
                assert b.part('W'+choice[-1])==None
            act=lambda a: ''.join(str(e[2]) for e in rows[a-1:a+7])
            m=sum(bool(e[11] and e[11][0]=='M' and e[11][8]!='--') for e in rows[:130])
            ok=rows[76][15][:6]==rows[96][15][:6]==world[:6] and rows[112][15]==world and act(114)==act(131)==gh+world[:6] and m>=4
            extra=[]
            eligible='7' in gh
            starts=passed=False
            if eligible:
                cue='GH'[gh.index('7')]
                trial.SCRIPT=base+cue+cue
                new=dict(goal)
                new[cue]=0
                extra=span(b,arm,new,139,140)
                starts=extra[0][2]==7
                passed=starts and extra[1][2]==0 and extra[1][3]==1
                if choice in ('limit13','skip7') and (not starts or passed!=(choice=='limit13')):
                    fail.append((world,choice,'change'))
            if choice=='skip7' and not ok: fail.append((world,choice,'retention'))
            stat.update(n=1,valid=int(ready),all8=int(ok),eligible=int(eligible),starts=int(starts),changed=int(passed))
            dump(f,[choice,world,rows,extra])
            w.writerow([choice,world,int(ready),sum(bool(e[11]) for e in q),q[-1][5],rows[76][15][4:6],rows[112][15][6:],int(ok),int(eligible),int(starts),int(passed)])
        book[choice]=stat
(D/'summary.json').write_text(json.dumps(dict(counts=book,issues=fail),indent=2)+'\n')
print(book,len(fail))
