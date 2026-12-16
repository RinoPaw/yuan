import pathlib,json,csv,statistics as st
O=pathlib.Path(__file__).resolve().parent;sel=json.loads((O/'40559_selection.json').read_text());rows=[]
header=next(csv.reader((O/'40556_L32.csv').open(encoding='utf-8-sig')))
for s in sel:
 h,seed=s['layout'],s['seed'];z=list(csv.reader((O/f'ablate_{h}_{seed}.csv').open(encoding='utf-8-sig')))
 ref=[v for v in csv.DictReader((O/'40556_L32.csv').open(encoding='utf-8-sig')) if int(v['mode'])==2 and int(v['seed'])==seed and int(v['density'])==h and int(v['t'])==524288][0]
 assert dict(zip(header,z[0]))==ref
 assert len(z)==19
 for i in range(1,len(z),2):
  a=dict(zip(header,z[i]));b=z[i+1];assert b[0]=='block' and a['arm']==b[3] and a['t']==b[4]
  n=int(a['occupied']);assert n==int(ref['occupied'])+int(a['births'])-int(a['deaths'])
  rows.append(dict(layout=h,seed=seed,arm=int(a['arm']),t=int(a['t'])//1024-512,n=n,birth=int(a['births']),death=int(a['deaths']),linked=int(a['linked']),blocked=int(b[6]),opportunities=int(b[5])))
(O/'40559_ablation.json').write_text(json.dumps(rows,indent=2))
for h in (50,85):
 for t in (16,64,128):
  for a in (1,2,3):
   z=[r for r in rows if (r['layout'],r['t'],r['arm'])==(h,t,a)]
   print(h,t,a,{k:round(st.mean(r[k] for r in z),3) for k in ('n','birth','linked','blocked','opportunities')})
for a in (1,2,3):
 z=[r for r in rows if r['t']==128 and r['arm']==a];print('total',a,{k:sum(r[k] for r in z) for k in ('n','birth','linked','blocked','opportunities')})

