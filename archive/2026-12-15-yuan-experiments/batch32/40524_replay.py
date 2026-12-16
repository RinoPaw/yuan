import numpy as np,json,collections,pathlib
O=pathlib.Path(__file__).resolve().parent
rng=np.random.default_rng(40524)
def calc(d):
 a=np.fromfile(d/'input.bin',dtype='<u4').reshape(584,32).T.copy()
 b=np.fromfile(d/'cpu.bin',dtype='<u4').reshape(584,32).T
 ev=np.fromfile(d/'events.bin',dtype='<u4').reshape(-1,12)
 z=a[:,8:].reshape(32,64,9);end=b[:,8:].reshape(32,64,9)
 rows=[]
 for w in range(32):
  e=ev[ev[:,0]==w];q=z[w].copy();dead={};life=[];rebuild=[];r=e[e[:,2]==2]
  for _,t,k,i,actor,p,old,new,aux,aa,bb,cc in e:
   t,k,i,actor,p,old,new,aux=map(int,(t,k,i,actor,p,old,new,aux))
   if k==0:
    assert int(q[i,1+p])==64 and int(q[actor,4+aux])==64
    q[i,1+p]=actor;q[actor,4+aux]=i;q[i,6+p]=t+1
    key=(i,p,actor)
    if key in dead:rebuild.append(t-dead[key])
   elif k==1:
    assert int(q[i,1+p])==actor and int(q[i,6+p])==aux
    slot=np.flatnonzero(q[actor,4:6]==i);assert len(slot)==1
    q[actor,4+slot[0]]=64;q[i,1+p]=64;q[i,6+p]=0
    dead[(i,p,actor)]=t;life.append(t+1-aux)
   else:
    assert (int(q[i,0])&510)==(old&510)
    q[i,0]=(int(q[i,0])&~510)|(new&510)
  assert np.array_equal(q[:,1:],end[w,:,1:]) and np.array_equal(q[:,0]&510,end[w,:,0]&510)
  # A two-hop chronological rule rewrite chain; exclude simultaneous swaps.
  def chain(e):
   last={};n=0;rev=0;pending=[];t0=-1
   for row in e:
    _,t,k,i,a,*_=map(int,row)
    if t!=t0:
     for ii,aa in pending:last[(ii,aa)]=t0
     pending=[];t0=t
    if a==64 or a==i:continue
    if any(ii==a and t-tt<=1024 for (ii,aa),tt in last.items()):n+=1
    if (a,i) in last and t-last[(a,i)]<=1024:rev+=1
    pending.append((i,a))
   return n,rev
  obs=chain(r);null=[]
  for j in range(8):
   v=r.copy();rng.shuffle(v[:,4]);null.append(chain(v))
  rows.append(dict(world=w,events=len(e),rewrite=len(r),cuts=len(life),rebirths=len(rebuild),median_lifetime=float(np.median(life)) if life else None,median_rebirth=float(np.median(rebuild)) if rebuild else None,chains=obs[0],reciprocal=obs[1],null_chains=float(np.mean([v[0] for v in null])),null_reciprocal=float(np.mean([v[1] for v in null]))))
 (d/'replay.json').write_text(json.dumps(rows,indent=2))
 return dict(path=d.name,worlds=len(rows),**{k:sum(r[k] for r in rows) for k in ('events','rewrite','cuts','rebirths','chains','reciprocal','null_chains','null_reciprocal')})
out=[calc(d) for d in sorted((O/'traces').iterdir()) if (d/'verified.json').exists()]
(O/'40524_summary.json').write_text(json.dumps(out,indent=2))
print(json.dumps(out))

