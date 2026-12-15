import pathlib,json,csv,statistics as st
O=pathlib.Path(__file__).resolve().parent;rows=[]
header=next(csv.reader((O/'40584_r16.csv').open(encoding='utf-8-sig')))
for m in range(4):
 for s in range(144,152):
  z=list(csv.reader((O/f'trace_{m}_{s}.csv').open(encoding='utf-8-sig')));assert len(z)==4 and z[1][0]==z[3][0]=='trace'
  a=dict(zip(header,z[2]));v=list(map(int,z[3][1:]));assert v[0]<=int(a['birth']) and v[1]<=int(a['linkbirth']) and v[2]<=int(a['fold']) and v[3]<=int(a['freight']) and v[4]<=v[0] and v[5]<=int(a['linkbirth'])
  assert all(int(x)==0 for x in z[1][1:])
  rows.append(dict(mode=m,seed=s,birth=int(a['birth']),links=int(a['linkbirth']),freight=int(a['freight']),immediate=int(a['enabled_birth']),**dict(zip(('fed_birth','fed_creator_link','fed_fold','second_generation_freight','depth2_birth','fed_link_material','max_depth'),v))))
(O/'40586_lineage.json').write_text(json.dumps(rows,indent=2))
for m in range(4):
 a=[r for r in rows if r['mode']==m]
 print(m,{k:sum(r[k] for r in a) for k in a[0] if k not in ('mode','seed','max_depth')},'max_depth',max(r['max_depth'] for r in a))
print('state files',len(list(O.glob('*.bin'))))

