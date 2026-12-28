from pathlib import Path
import base64,json,csv,numpy as np
p=Path('../mine/bundle')
weights={str(i):np.load(p/f'p{i}.npy').tolist() for i in [3,7]}
maps=[]
for seed in range(83261001,83261009):
 r=np.random.default_rng(seed)
 rows=[]
 for t in range(480):
  rows.append([*r.uniform(-1,1,8),*r.uniform(.2,1.4,4),*r.normal(0,.035,4),*r.random(2),r.random(),int(r.integers(4))])
 maps.append(base64.b64encode(np.array(rows,dtype='<f8').tobytes()).decode())
summary=json.load(open(p/'rotation_summary.json'))
for key in ['batch3','frozen3']:
 a=np.array([[float(r[k]) for k in ['total','returns']] for r in csv.DictReader(open(p/'narrow.csv')) if r['method']==key])
 b=np.array([[float(r[k]) for k in ['total','returns']] for r in csv.DictReader(open(p/'rotation.csv')) if r['method']=='yuan'])
 u,v=a.mean(0)
 summary[key]=dict(mean=[u,None,None,v],wins=[int((b[:,0]>a[:,0]).sum()),None,None,int((b[:,1]>a[:,1]).sum())])
Path('data.js').write_text('const survey='+json.dumps(dict(weights=weights,maps=maps,summary=summary),separators=(',',':'))+';\nif(typeof module!=="undefined")module.exports=survey;')
Path('check.json').write_text(json.dumps([r for f in ['rotation','narrow'] for r in csv.DictReader(open(p/(f+'.csv'))) if int(r['seed'])<=83261008]))

