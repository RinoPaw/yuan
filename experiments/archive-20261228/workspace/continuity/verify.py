"""Baseline counts and short list. Run from package root."""
import csv,json
from collections import Counter
from pathlib import Path
def get(n):return json.loads(Path(n+'.json').read_text())
assert __debug__
a=get('path'); r=get('refined'); f=get('focus')
cases=[(key,h) for key,v in a.items() for h in v]
assert len(cases)==49
assert Counter(o['first'] for k,o in cases)=={'A':22,'B':23,'both_live':4}
keep=[(k,o) for k,o in cases if o['first']=='B' and not o['matching_known']]
assert len(keep)==14
assert [sum(bool(o['counts'].get(g)) for k,o in keep) for g in ['attempt','activate','use']]==[12,11,6]
rows={o['actor']:r[k][str(o['actor'])] for k,o in keep}
assert len(rows)==14
assert sorted(n for n,x in rows.items() if x['good'])==[19269,23102,33362,33917,38556]
assert sorted(n for n,x in rows.items() if x['direct'])==[33362,33917,38556]
assert sorted(n for n,x in rows.items() if any(d['earlier'] for d in x['detail']))==[38556]
assert rows[10072]['empty']==[[2028156,488,2026062,2025766]]
assert len(f['remaining'])==6 and len({t for it in f['remaining'] for t in it['preparations']})==9
assert {t for it in f['remaining'] for t in it['possible_return']}=={8251563,8277527,8346312,8380385}
assert len(list(csv.reader(open('cases.csv',encoding='utf-8-sig'))))==50
print('49 anchors → 23 part first → 14 no confirmed alternative → 6 timing → 5 partner → 3 other input → 1 retained self-made partner. Only upper bounds.')
