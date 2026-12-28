"""Exploratory matched histories. No individual action is assigned causal credit."""
import csv,gzip,json
from pathlib import Path
from collections import Counter,defaultdict
def compare(root):
    scores=defaultdict(dict)
    with (root/'cases.csv').open() as f:
        for row in csv.DictReader(f):
            if row['condition']=='111':
                scores[int(row['unit'])][row['arm']]=int(row['joint'])
    by=defaultdict(Counter)
    n=0
    with gzip.open(root/'events.jsonl.gz','rt') as f:
        for line in f:
            if line.startswith('["unit"'):
                _,d,events,_=json.loads(line)
                i=n
                n+=1
            elif line.startswith('["case","111","adaptive"'):
                _,_,_,a,la,ta,pa=json.loads(line)
            elif line.startswith('["case","111","masked"'):
                _,_,_,b,lb,tb,pb=json.loads(line)
                x,y=scores[i]['adaptive'],scores[i]['masked']
                extra=[j for j,r in enumerate(a) if r[2][3] and r[2][4] and events[j][4]>=.25]
                first=next((j for j in range(114) if a[j]!=b[j]),None)
                assert first==(extra[0] if extra else None)
                if first==None:
                    assert (x,la,ta,pa)==(y,lb,tb,pb)
                else:
                    assert a[first][2][2]==b[first][2][2]==1 and not b[first][2][4]
                moves=sum(a[j][2][8] for j in extra)
                name='none' if not extra else 'with_change' if moves else 'without_change'
                for key in (name,'total'):
                    by[key].update(units=1,extra=len(extra),moves=moves,win=int(x>y),loss=int(x<y),tie=int(x==y))
    assert n==len(scores)==384
    print(root,json.dumps(by))
for d in ['run2','direct']: compare(Path(d))
