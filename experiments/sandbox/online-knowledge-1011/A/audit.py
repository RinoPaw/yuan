from pathlib import Path
import json,hashlib,gzip,collections,statistics as st
import numpy as np
H=Path.home()
INPUT={'0951':'ecd15814c4693aff0c003b47cde97b1a38c53d12de6dd2c42e2660540ce41dcd','1001':'671272eede81b723978dd2f43b4fe33d4117ecd60267db7a659aad1ea0f6f43e'}
def h(b):return hashlib.sha256(b).hexdigest()
def read(rd):
 b=(H/f'yuan-{rd}/B/pairs.jsonl').read_bytes()
 assert h(b)==INPUT[rd]
 x=[json.loads(l) for l in b.splitlines()]
 assert [r['pair'] for r in x]==list(range(1,33))
 return x
def tape(row,rd):
 i=row['pair'];ns=f'LEO-20261222-{rd}/B/'+ ('prior-robustness/' if rd=='1001' else '')+f'dev/{i:02d}'
 seed=int(h(ns.encode())[:16],16)
 assert seed==int(row['seed' if rd=='1001' else 'dev_seed'],16)
 if rd=='0951':a=row['tape']
 else:
  r=np.random.default_rng(seed)
  a=[r.uniform(-1,1,(24,2)),r.normal(0,.06,24),r.uniform(-1,1,(96,2,2)),1.2+r.uniform(-.36,.26,(96,2)),r.uniform(-.9,.9,(96,2)),r.uniform(-1,1,(96,2))]
  a=[x.tolist() for x in a]
  assert row['paid_n']==24 and row['paid_cost']==.72 and row['deploy_feedback']==0
 assert h(json.dumps(a,separators=(',',':')).encode())==row['tape_sha256']
 return tuple(np.asarray(v) for v in a[2:5])
def rewards(t,l):
 A,g,s=t;x,z=A[:,:,0],A[:,:,1]
 d={'quadratic':x*z,'cubic':x*z*z,'smooth':np.tanh(3*x*z)}[l]
 e=np.column_stack((np.full(96,.025),g-(1.2+.45*x+.25*z+.35*d)))
 return e,e+np.column_stack((np.zeros(96),s))
def metric(o,e,v,R):
 a=tuple(t[0] for t in o['trace']) if 'trace'in o else tuple(map(int,o['actions']))
 n=len(a);ids=np.arange(n);b=R-.72+np.cumsum(v[ids,a])
 assert n==o['steps'] and n and np.all(b[:-1]>0) and bool(b[-1]<=0)==o['death']
 assert o['death'] or n==96
 assert abs(float(b[-1])-R-o['net'])<1e-11
 if 'trace'in o:assert np.max(np.abs(np.asarray(o['trace'])[:,2]-b))<1e-11
 else:assert abs(o['terminal']-b[-1])<1e-11 and o['risky']==sum(i!=0 for i in a)
 best=e.max(axis=1);c=float((best[ids]-e[ids,a]).sum());d=float(best[n:].sum())
 hit=np.flatnonzero(b>=R-1e-12);low=np.flatnonzero(b<R-1e-12)
 return dict(net=o['net'],death=o['death'],steps=n,hit=int(hit[0])+1 if len(hit) and not o['death'] else 97,sustained=(int(low[-1])+2 if len(low) else 1) if not o['death'] and b[-1]>=R-1e-12 else 97,choice_gap=c,dead_gap=d,pseudo_regret=c+d)
def stats(z,margin=.5):
 p=sum(v>1e-10 for v in z);n=sum(v<-1e-10 for v in z);m=st.mean(z)
 return dict(mean=m,positive=p,negative=n,pass_pos=m>=margin and p>=24,pass_neg=m<=-margin and n>=24)
def assemble(rd):
 res=(1.5,4.) if rd=='0951' else (1.,1.5,4.)
 laws=('quadratic',) if rd=='0951' else ('quadratic','cubic','smooth')
 table=[]
 for row in read(rd):
  tp=tape(row,rd)
  for l in laws:
   e,v=rewards(tp,l)
   for R in res:
    p={}
    lev=('correct','neutral','reversed') if rd=='0951' else ('0.0','0.5','1.0','1.5','2.0')
    for m in lev:
     for k in ('frozen','yuan','poly2'):
      if rd=='0951':
       key=f"{'yuan' if k=='frozen' else k}/{m}/{int(k!='frozen')}"
       src=row['trials'][key]
       assert src['survey_n']==24 and src['survey_cost']==.72
       if k=='frozen':assert src['reserves'][str(R)]==row['trials'][f'poly2/{m}/0']['reserves'][str(R)]
      else:src=row['arms'][f'{l}/{m}/{k}']
      p[f'{m}/{k}']=metric(src['reserves'][str(R)],e,v,R)
    fc,fw=[p[f'{m}/frozen']['net'] for m in (lev[0],lev[-1])];comp={}
    for k in ('yuan','poly2'):
     a,w=(p[f'{m}/{k}'] for m in (lev[0],lev[-1]))
     c=dict(headroom=fc-fw,endpoint=w['net']-a['net'],gain_gap=(w['net']-fw)-(a['net']-fc),repair=w['net']-fw,residual=fc-w['net'])
     for b in ('pseudo_regret','choice_gap','dead_gap','hit','sustained'):c[b+'_delta']=w[b]-a[b]
     assert abs(c['gain_gap']-c['endpoint']-c['headroom'])<1e-11
     comp[k]=c
    table.append(dict(round=rd,pair=row['pair'],law=l,reserve=R,level=lev,metrics=p,contrasts=comp))
 return table
def summary(raw):
 by=collections.defaultdict(list)
 for r in raw:by[(r['round'],r['law'],r['reserve'])].append(r)
 out=[]
 for g,rr in sorted(by.items()):
  assert len(rr)==32
  x=dict(round=g[0],law=g[1],reserve=g[2],methods={},metrics={})
  for key in rr[0]['metrics']:
   z=[r['metrics'][key] for r in rr]
   x['metrics'][key]=dict(**{k:st.mean(v[k] for v in z) for k in ('net','choice_gap','dead_gap','pseudo_regret','hit','sustained')},ruin=sum(v['death'] for v in z),hit_n=sum(v['hit']<=96 for v in z),sustained_n=sum(v['sustained']<=96 for v in z))
  for k in ('yuan','poly2'):
   zz=[r['contrasts'][k] for r in rr];el=[z for z in zz if z['headroom']>1e-10]
   b={m:stats([z[m] for z in zz],1 if m in ('hit_delta','sustained_delta') else .5) for m in zz[0]}
   b.update(ratio=sum(z['repair'] for z in el)/sum(z['headroom'] for z in el) if el else None,ratio_n=len(el),unfavorable_denominators=32-len(el))
   x['methods'][k]=b
  x['Yuan_minus_Poly2_repair']=stats([r['contrasts']['yuan']['repair']-r['contrasts']['poly2']['repair'] for r in rr])
  out.append(x)
 return out
if __name__=='__main__':
 assert h(Path('PREREG.md').read_bytes())=='3faabdeb3357c42b6a90726a911577fe2414f7e8ef200bfbea0032c50fcc1866'
 data=assemble('0951')+assemble('1001'); assert len(data)==352
 with gzip.open('pairs.jsonl.gz','xt')as f:
  for r in data: print(json.dumps(r,separators=(',',':'),allow_nan=False),file=f)
 out=summary(data);Path('summary.json').write_text(json.dumps(out,indent=2,allow_nan=False)+'\n')
 print('PASS archival raw/tape SHA, paired conservation, all ruin and headroom identities',len(data))
 for a in out:
  for k,b in a['methods'].items():
   print(a['round'],a['law'],a['reserve'],k,'headroom endpoint gain residual regret hit sustained',*[round(b[z]['mean'],6) for z in ('headroom','endpoint','gain_gap','residual','pseudo_regret_delta','hit_delta','sustained_delta')],'ratio',round(b['ratio'],6),b['ratio_n'],'Y-P repair',round(a['Yuan_minus_Poly2_repair']['mean'],6),a['Yuan_minus_Poly2_repair']['pass_pos'])
