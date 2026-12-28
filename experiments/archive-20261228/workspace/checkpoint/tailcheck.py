from pathlib import Path
import csv,json,struct,hashlib
from collections import defaultdict
assert __debug__
rows=list(csv.DictReader(open('returns.csv')))
assert len(rows)==49 and sum(int(r['prior_self']) for r in rows)==9
sub=[r for r in rows if int(r['prior_self'])]
assert [int(r['A']) for r in sub if int(r['read'])]==[31735]
assert not any(int(r['possible']) for r in sub) and not any(int(r['direct']) for r in rows)
assert sum(int(r['possible'])>0 for r in rows)==1
x=next(r for r in rows if r['key']=='64_J' and r['A']=='28215')
assert not any(int(x[q]) for q in ['item_activates','item_assembles','later'])
traces=[]
for r in rows:
 if not int(r['read']):continue
 key=r['key'];a=int(r['A']);m=int(r['item']);d=int(r['end']);start=int(r['start'])
 def rec(f,n):
    b=Path('raw/runs',key,f+'.bin').read_bytes()
    assert hashlib.sha256(b).hexdigest()==json.loads(Path('inputs.json').read_text())[key][f+'.bin']
    return struct.iter_unpack('<'+str(n)+'Q',b)
 own=[v for v in rec('lineage',8) if v[4]==a and start<v[0]<d]
 origin={j[6]:j[2] for j in rec('flux',10) if start<j[0]<d}
 trace=[dict(t=v[0],item=v[2],partner=v[5],material_by=origin[v[2]]) for v in own]
 traces.append(dict(key=key,A=a,initial_item=m,later=trace))
 assert [v['item'] for v in trace if v['partner']==m]==list(map(int,r['read_ids'].split()))
assert len(traces)==6
print(json.dumps(traces,indent=1))
