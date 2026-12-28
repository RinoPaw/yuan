"""POST HOC mechanism audit. Fixed outputs only; no fitted changes. Requires analyse.py."""
from analyse import *
def extra():
 ka,A=parse('scored');kb,B=parse('new')
 p={'':fit(A[:,:,2],A[:,:,4],A[:,:,1])}
 output=[]; breakdown=[]
 for pair,l,r in [('HS',2,4),('LP',5,7)]:
  h=clip(B[:,:,l]);s=clip(B[:,:,r]);o=B[:,:,1]
  out=calc(h,s,o,p);y=B[:,:,0]
  # Scalar case equals a single gradient step from .5,.5 in expert weights with step a/2
  m=(h+s)/2
  alt=clip(m+p['']['one'][0]*.5*(h*lag((o-m)*h)+s*lag((o-m)*s)))
  assert np.allclose(out['one'],alt,rtol=0,atol=1e-12)
  lo=np.minimum(h,s);hi=np.maximum(h,s)
  for model in ['two','one','live_static']:
   out[model+'_inside']=np.clip(out[model],lo,hi)
  out['oracle']=np.clip(y,lo,hi)
  out['five']=clip(B[:,:,6])
  T={k:i for i,k in enumerate(kb)}
  J=np.array([12*int(t=='delay')+np.arange(24) for r,t in kb])
  def sub(z):return np.take_along_axis(z,J,1)
  L={k:sub((v-y)**2).mean(1) for k,v in out.items()}
  for tag,tags in [('all',TAGS),('no_flip',[k for k in TAGS if k!='flip'])]+[(k,[k]) for k in TAGS]:
   idx=np.array([[T[r,k] for k in tags] for r in sorted(set(r for r,t in kb))])
   M={k:v[idx].mean(1) for k,v in L.items()}
   for a,b in [('one','unit'),('one','mid'),('one','live_static'),('live_static','mid'),('live_static','five'),('two','unit'),('live_two','two'),('oracle','five')]+[(k,k+'_inside') for k in ['one','two','live_static']]:
    output.append(dict(pair=pair,group=tag,a=a,b=b,ma=M[a].mean(),mb=M[b].mean(),**comp(M[a]-M[b])))
   # Same clean sign opposition both ways. Purely descriptive.
   si=idx.ravel()
   both=(sub(y*h)[si]<0)&(sub(y*s)[si]<0)
   change=sub((out['mid']-y)**2-(out['two']-y)**2)[si]
   err=sub((out['oracle']-y)**2)[si]
   breakdown.append(dict(pair=pair,group=tag,sign_opposite=both.sum(),n=both.size,oracle_err=err.sum(),oracle_opposite=err[both].sum(),gain=change.sum(),gain_opposite=change[both].sum()))
 save('posthoc.csv',output);save('breakdown.csv',breakdown)
 print("PASS scalar gradient identity; POST HOC only")
if __name__=='__main__':
 import analyse
 analyse.OUT=Path(sys.argv[1]);analyse.OUT.mkdir(mode=0o700,exist_ok=False)
 extra()
