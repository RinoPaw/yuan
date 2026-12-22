import collections as c, hashlib as h, itertools as it, gzip, json, math, pathlib as p, statistics as s
base=p.Path.home()/'yuan-0951'
def sha(path):return h.sha256((base/path).read_bytes()).hexdigest()
def source_text(path):return (base/path).read_text()
def read(path):
 f=gzip.open(base/path,'rt') if path.endswith('.gz') else open(base/path)
 with f:return list(map(json.loads,f))
def seed(prefix,i):return h.sha256(f'{prefix}/{i:02d}'.encode()).hexdigest()[:16]
for w in 'AC':
 for line in source_text(w+'/LOCK.sha256').splitlines():
  hash_,name=line.split(); assert sha(w+'/'+name)==hash_
assert sha('A/paired.jsonl')=='9faff5524f22cf50a17359217ec76aa258d2bcd94e3a8a6d78f114184757f61f'
assert sha('C/pairs.jsonl.gz')=='e6d0cd576fa4e3bf23d9eda056d669d1a5ed6e7879a230a18ac5c798f88a47f2'
assert (base/'A/paired.jsonl').read_bytes()==(base/'A/paired-first.jsonl').read_bytes()+(base/'A/paired-resume.jsonl').read_bytes()
arms={'yuan','sparse_omp','poly2','genetic','truncdict'}
defs=[range(1,17),(16,64,128),('continuous','binary-parity'),('count','wall')]
a={}; costs=c.Counter(); over=c.Counter(); out=[]
for r in read('A/paired.jsonl'):
 key=(r['pair'],r['d'],r['case'],r['mode']); assert key not in a
 a[key]=r['arms']; assert r['seed_hex']==seed('LEO-20261222-0951/A/dev',r['pair'])
 assert set(r['order'])==arms and len(r['order'])==5 and set(r['arms'])==arms
 for arm,v in r['arms'].items():
  assert math.isfinite(v['nmse']) and v['nmse']>=0 and v['wall_ms']>=0
  if r['mode']=='count':
   assert v['score_cap']==2048 and v['elapsed_cap_ms'] is None and not v['overrun']
  else:
   assert v['score_cap'] is None and v['elapsed_cap_ms']==40 and v['overrun']==(v['wall_ms']>44)
  if arm=='poly2':
   assert v['cost'] is None and v['fixed_implicit_width']==(r['d']+1)*(r['d']+2)//2
  else:
   assert sum(v['breakdown'].values())==v['cost']
   assert r['mode']!='count' or v['cost']<=2048
  if v['overrun']:over[(r['d'],r['case'],arm)]+=1
assert set(a)==set(it.product(*defs))
def best(row,ex=False):return min((v['nmse'],k,v) for k,v in row.items() if k!='yuan' and (not ex or v['cost'] is not None))
gates=c.Counter(); wins=c.Counter()
for i in defs[0]:
 rr={'pair':i,'A':{}}
 for mode in defs[3]:
  lo,hi=(a[i,d,'continuous',mode] for d in (16,128)); y=hi['yuan']; riv=best(hi); rl=best(lo)
  tests=[y['nmse']<=.9*riv[0], y['nmse']-lo['yuan']['nmse']<=riv[0]-rl[0]-.02]
  if mode=='count':tests += [y['cost']<=.9*best(hi,True)[2]['cost']]
  else:
   v=riv[2]
   g=y['wall_ms']<=.9*v['wall_ms'] and not y['overrun'] and not v['overrun']
   tests += [g];wins['wall_allarms_strict']+=g and not any(v['overrun'] for v in hi.values())
  rr['A'][mode]=dict(rival=riv[1],gates=tests)
  for j,t in enumerate(tests):gates[f'{mode}_{j}']+=t
 wins['joint']+=all(all(v['gates']) for v in rr['A'].values())
 out.append(rr)
summ=[]
for d,case,mode in it.product(*defs[1:]):
 rows=[a[i,d,case,mode] for i in defs[0]]
 for k in sorted(arms):
  xs=[r[k] for r in rows]
  summ.append([d,case,mode,k,s.median(x['mse'] for x in xs),s.median(x['wall_ms'] for x in xs),s.median(x['cost'] for x in xs) if k!='poly2' else None,sum(x['nmse']<=(.02 if case=='continuous' else .1) for x in xs),sum(x['overrun'] for x in xs)])
def term(ast,off):
 op=ast[0]
 if op=='bias':return ()
 if op=='in':return (ast[1]+off,)
 if op=='mul':return tuple(sorted(term(ast[1],off)+term(ast[2],off)))
 raise ValueError(ast)
def val(co,x):return sum(w*math.prod(x[k] for k in m) for m,w in co.items())
def mse(pred,y):return sum((a-b)**2 for a,b in zip(pred,y,strict=True))/len(y)
cc=c.Counter(); max_saved=0; max_exp=0; mx_rows=0; cmse=c.defaultdict(list)
for idx,r in enumerate(read('C/pairs.jsonl.gz'),1):
 assert r['pair']==idx and r['seed_hex']==seed('LEO-20261222-0951/C/composition/dev',idx)
 assert (len(r['x']),r['probe_n'],r['holdout_n'])==(108,12,96)
 sources=[]
 for k,src in enumerate(r['source']):
  assert src['offset']==4*k and len(src['x'])==48
  assert all(all(v==0 for j,v in enumerate(x) if j//4!=k) for x in src['x'])
  ast=[term(e,4*k) for e in src['ast']]; assert len(set(ast))==len(ast) and all(len(m)<=2 for m in ast)
  cc['source_exact']+=set(ast)-{()}=={tuple(src['truth_factors'])}
  sources.append(dict(zip(ast,src['weights'],strict=True)))
 assert len(sources)==2
 a0,a1=sources; co=c.defaultdict(float)
 for (m,w),(n,v) in it.product(a0.items(),a1.items()):co[tuple(sorted(m+n))]+=w*v
 saved={tuple(m):w for m,w in r['expansion']}
 assert co.keys()==saved.keys() and all(len(m)<=4 and max(m,default=0)<8 for m in co)
 max_exp=max(max_exp,max(abs(co[m]-saved[m]) for m in co))
 pd=[val(a0,x)*val(a1,x) for x in r['x']]; gd=[val(co,x) for x in r['x']]
 local=0; state={}
 for case,t in r['rows'].items():
  y=t['labels']; state[case]={}
  for k,z in t['arms'].items():
   pred=z['prediction']
   if k in ('frozen_product','generic_symbolic'):
    px=pd if k=='frozen_product' else gd
    max_saved=max(max_saved,max(abs(u-v) for u,v in zip(px,pred,strict=True)))
    assert z['semantic_models']==1 and z['target_fits']==0 and z['weights_frozen']
   pp=mse(pred[:12],y[:12]); ht=mse(pred[12:],y[12:])
   accepted=pp<=.25*mse([0]*12,y[:12]); sound=accepted and ht<=.25*mse([0]*96,y[12:])
   assert accepted==z['accepted'] and sound==z['sound']
   assert abs(ht-z['mse_test_raw'])<1e-12 and abs(pp-z['mse_probe'])<1e-12
   state[case][k]=(accepted,sound,ht)
   if case=='compatible':cmse[k].append(ht)
  aa=t['arms']
  local=max(local,max(abs(u-v) for u,v in zip(aa['frozen_product']['prediction'][12:],aa['generic_symbolic']['prediction'][12:],strict=True)))
 z='frozen_product'; q=state['compatible'][z]
 ok=q[1] and not state['reverse'][z][0] and not state['alternate_sum'][z][0] and all(q[2]<=.9*state['compatible'][k][2] and q[2]<state['compatible'][k][2] for k in ('generic_symbolic','source_refit'))
 cc['compatible']+=q[1];cc['reverse_reject']+=not state['reverse'][z][0];cc['alternate_reject']+=not state['alternate_sum'][z][0];cc['joint']+=ok;cc['equivalent']+=local<=1e-11
 mx_rows=max(mx_rows,local)
 out[idx-1]['C']={'compatible':q[1],'reverse_reject':not state['reverse'][z][0],'alternate_reject':not state['alternate_sum'][z][0],'equivalent':local<=1e-11,'joint':ok}
assert len(cmse[z])==16 and max_exp<=1e-11 and max_saved<=1e-11
print(json.dumps(dict(A=dict(gates=gates,wins=wins,summary=summ,row_count=len(a),over=[[list(k),v] for k,v in sorted(over.items())]),C=dict(gates=cc,expanded_coefficient_difference=max_exp,recomputed_prediction_error=max_saved,stored_heldout_max_difference=mx_rows,median_mse={k:s.median(v) for k,v in cmse.items()}),pairs=out),ensure_ascii=False,indent=2))
