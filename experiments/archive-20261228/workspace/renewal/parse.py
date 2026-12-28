from pathlib import Path
import csv, json
j=json.loads(Path('scan.json').read_text());cases={(key,h['A']):h for key,v in j.items() for h in v['cases']}
out=[]
names='Y emptyY activeY freeY srcY Z emptyZ activeZ freeZ srcZ hits total rng'.split()
for s in Path('trace.txt').read_text().splitlines():
 k,who,arm,*v,events=s.split();h=cases[k,int(who)]
 row=dict(branch=k,A=int(who),arm=arm);row.update(dict(zip(names,map(int,v),strict=True)))
 paths=[] if events=='-' else [tuple(map(int,p.split(':'))) for p in events.split(',')]
 row['afterZ']=sum(t>h['links'][1]['t'] for t,g in paths)
 row['all_events']=events
 if arm=='original':
    assert row['srcY']==h['X'] and row['srcZ']==h['Y']
    assert paths==[(r[1],r[6]) for r in h['later']]
 else:assert row['hits']==1
 out.append(row)
with open('trace.csv','w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=out[0]);w.writeheader();w.writerows(out)
