import json,pathlib,math
root=pathlib.Path.home()/'yuan-0951'
a=json.load(open('audit.json')); orig=json.loads((root/'A/summary.json').read_text()); src=json.loads((root/'C/summary.json').read_text())
ids=('accuracy','attenuation','efficiency')
assert a['A']['row_count']==orig['n_rows'] and a['A']['wins']['joint']==orig['joint']
grid={(r['d'],r['case'],r['mode'],r['arm']):r for r in orig['groups']}
diff=[]; ng=0
for d,case,mode,arm,mse,ms,cost,hits,over in a['A']['summary']:
 r=grid[d,case,mode,arm]; cols=(mse,ms,cost,hits,over); ref=[r[k] for k in ('med_mse','med_ms','med_cost','hit','overrun')]
 if list(cols)!=ref: diff.append([d,case,mode,arm,cols,ref])
 ng+=len(cols)
assert len(grid)==len(a['A']['summary'])==60
for zz,og in zip(a['pairs'],orig['pairs'],strict=True):
 assert zz['pair']==og['pair']
 for mode in ('count','wall'):
  for i,n in enumerate(ids):
   if zz['A'][mode]['gates'][i]!=og['gates'][f'{mode}_{n}']:diff.append([zz['pair'],mode,n])
   ng+=1
c=a['C']['gates']
checks={'compatible':src['compatible_sound']['frozen_product'],'reverse_reject':src['pairs']-src['were_accepted']['reverse']['frozen_product'],'alternate_reject':src['pairs']-src['were_accepted']['alternate_sum']['frozen_product'],'joint':src['joint_h1'],'equivalent':src['exact_reproduction']}
for k,v in checks.items():
 if v!=c[k]:diff.append([k,c[k],v])
max_mse=max(abs(t-src['medians']['compatible'][k]) for k,t in a['C']['median_mse'].items())
assert max_mse<1e-15 and src['max_delta']==a['C']['stored_heldout_max_difference']
print(json.dumps(dict(differences=diff,A_scalar_checks=ng,C_gate_checks=len(checks),C_compatible_mse_roundoff=max_mse,C_pair_prediction_delta=src['max_delta']),ensure_ascii=False,indent=2))
assert not diff

