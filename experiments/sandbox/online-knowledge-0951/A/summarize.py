"""Output summaries, all pair gates and competitor comparisons; read-only."""
import json, pathlib,statistics,collections
R=pathlib.Path(__file__).parent
rows=[json.loads(x) for x in (R/'paired.jsonl').read_text().splitlines()]
assert len(rows)==16*3*2*2
lookup={(r['pair'],r['d'],r['case'],r['mode']):r for r in rows}
assert len(lookup)==len(rows)
for r in rows:
  assert r['mode']!='count' or all(a['cost'] is None or a['cost']<=2048 for a in r['arms'].values())
def envelope(row,explicit=False):
  cand=[(a['nmse'],name,a) for name,a in row['arms'].items() if name!='yuan' and (not explicit or a['cost'] is not None)]
  return min(cand)
gates=[]
for i in range(1,17):
  q={mode:{d:lookup[i,d,'continuous',mode] for d in (16,128)} for mode in ('count','wall')}
  attain={}
  for m in q:
    lo,hi=q[m][16],q[m][128]
    a0,a1=lo['arms']['yuan'],hi['arms']['yuan']
    emin, rival, opt=envelope(hi)
    attain[m+'_accuracy']=a1['nmse']<=.90*emin
    attain[m+'_attenuation']=(a1['nmse']-a0['nmse'])<=emin-envelope(lo)[0]-.02
    if m=='count':
      attain['count_efficiency']=a1['cost']<=.90*envelope(hi,True)[2]['cost']
    else:
      attain['wall_efficiency']=a1['wall_ms']<=.90*opt['wall_ms'] and not a1['overrun'] and not opt['overrun']
  gates.append(dict(pair=i,gates=attain,joint=all(attain.values())))
group=collections.defaultdict(list)
for row in rows:
  for arm,a in row['arms'].items():
    case=row['case'];group[row['mode'],case,row['d'],arm].append(a)
out=[]
for (mode,case,d,arm),aa in sorted(group.items()):
  def med(k):
    x=[a[k] for a in aa if a[k] is not None]
    return statistics.median(x) if x else None
  out.append(dict(mode=mode,case=case,d=d,arm=arm,med_mse=med('mse'),med_nmse=med('nmse'),med_ms=med('wall_ms'),med_infer_ms=med('infer_ms'),med_cost=med('cost'),hit=sum(a['nmse']<=(.02 if case=='continuous' else .10) for a in aa),support_hits=(sum(a['support_hit'] for a in aa) if arm!='poly2' else None),overrun=sum(a['overrun'] for a in aa),timed=sum(a['timed'] for a in aa),n=len(aa)))
print(json.dumps(dict(n_rows=len(rows),joint=sum(g['joint'] for g in gates),gate_counts={k:sum(g['gates'][k] for g in gates) for k in gates[0]['gates']},pairs=gates,groups=out),indent=2))
