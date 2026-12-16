import numpy as np,csv,json,pathlib,zlib
p=pathlib.Path(__file__).resolve().parent
rows=list(csv.DictReader((p/'40513_scale.csv').open(encoding='utf-8-sig')))
rng=np.random.default_rng(40513)
def spatial(x):
 a=x.ravel();b=np.roll(x,-1,axis=1).ravel();c=np.roll(x,-1,axis=0).ravel()
 def bit_mi(a,b):
  u=((a[:,None]>>np.arange(8))&1).astype(float);v=((b[:,None]>>np.arange(8))&1).astype(float);p=u.mean(0);q=v.mean(0);r=(u*v).mean(0)
  z=np.array([r,p-r,q-r,1-p-q+r]);ex=np.array([p*q,p*(1-q),(1-p)*q,(1-p)*(1-q)])
  with np.errstate(divide='ignore',invalid='ignore'):mi=np.where(z>0,z*np.log2(z/np.maximum(ex,1e-20)),0).sum(0)
  return float(mi.mean())
 return (bit_mi(a,b)+bit_mi(a,c))/2
out=[]
for r in rows:
 L=int(r['L']);m=int(r['mode']);s=int(r['seed'])
 if int(r['steps'])!=512*L*L:continue
 x=np.fromfile(p/f'scale_{L}_{m}_{s}.bin',dtype=np.uint8).reshape(L,L)
 v=spatial(x);null=[spatial(rng.permutation(x.ravel()).reshape(L,L)) for _ in range(16)]
 out.append(dict(L=L,mode=m,seed=s,mass=int(r['mass']),entropy=float(r['entropy']),activity=int(r['changes'])/int(r['steps']),mi=v,mi_null=float(np.mean(null)),mi_excess=v-float(np.mean(null)),zlib_ratio=len(zlib.compress(x.tobytes()))/x.size))
(p/'40513_scale_metrics.json').write_text(json.dumps(out,indent=2))
for L in (16,64):
 for m in range(8):
  a=[r for r in out if r['L']==L and r['mode']==m];print(L,m,{k:round(float(np.mean([r[k] for r in a])),6) for k in ('entropy','activity','mi_excess','zlib_ratio')})

