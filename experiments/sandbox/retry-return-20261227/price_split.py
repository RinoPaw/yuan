"""Post hoc description of credit strata. Counts are descriptive."""
import json,sys,gzip,csv
from collections import Counter,defaultdict
from pathlib import Path
D=Path(sys.argv[1])
earn=Counter()
stages=defaultdict(Counter)
buckets=defaultdict(Counter)
with gzip.open(D/'events.jsonl.gz','rt') as f,(D/'cases.csv').open() as g:
    scores=csv.DictReader(g)
    for line in f:
        if line.startswith('["unit"'): continue
        entry=next(scores)
        arm=entry['arm']
        if arm not in ('net','grant'): continue
        _,seq,m,rows,last,pre,tail=json.loads(line)
        assert m==arm
        if arm=='net':
            original=int(entry['joint'])
            event=None
            for j,r in enumerate(rows):
                close=rows[j+1][1] if j<113 else last
                if not r[0][2]: continue
                note=close[9]
                if not note or not note[7] or r[3] or not close[5]: continue
                x,hit,drain,price,margin,high,target,edits=note
                copies=x-1+edits
                assert margin==192-(64*copies+18) and high==int(copies==2)
                earn[str(copies)+' copies']+=1
                if margin<=0 and event is None: event=str(copies)
        elif event:
            diff=int(entry['joint'])-original
            for n in [stages[seq],buckets[event]]:
                n.update(grant=int(entry['joint']),normal_rule=original,eligible=1,better=int(diff>0),worse=int(diff<0))
print(json.dumps(dict(earn=earn,by_seq=stages,by_copies=buckets),indent=2))
