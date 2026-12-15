import argparse, concurrent.futures as cf, hashlib,json,os,sys,subprocess,time,shutil
from pathlib import Path
import numpy as np
N=64; ROWS=584; BR=586; BLOCK=8192
BASE=Path.home()/'yuan-foundations/batch27'
ROOT=Path(r'D:\yuan-experiments\batch28\trial30')
ENV=os.environ.copy()
ENV['PATH']=r'D:\Environment\msys64\clang64\bin'+os.pathsep+ENV['PATH']
def save(p,x):
 t=p.with_suffix('.tmp');t.write_text(json.dumps(x,indent=2),encoding='utf-8');t.replace(p)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def state(p,w,rows=ROWS):
 if p.stat().st_size!=rows*w*4:raise RuntimeError('bad snapshot size')
 return np.memmap(p,dtype='<u4',mode='r',shape=(rows,w))
def tag(dst,src,birth):
 assert 0<=dst<64 and 0<=src<64 and 0<birth<2**18
 return (birth<<14)|(src<<8)|(2<<6)|dst
def candidates(job):
 past,now,w,start,end=job
 sys.path.insert(0,str(BASE))
 from assay import components,compile_dag,eligible,patterns
 a=state(Path(past),w);b=state(Path(now),w)
 aa=np.array(a[8:,start:end].T.reshape(-1,N,9))
 bb=np.array(b[8:,start:end].T.reshape(-1,N,9))
 results=[];ec=rc=0
 for k in range(end-start):
  g0=aa[k,:,0].tolist();e0=aa[k,:,1:4].tolist();b0=aa[k,:,6:9].tolist()
  g=bb[k,:,0].tolist();e=bb[k,:,1:4].tolist();births=bb[k,:,6:9].tolist()
  cs=components(e);owner={i:c for c in cs for i in c}
  old=eligible(components(e0),e0,g0,b0);ec+=len(old)
  options=[]
  for c,terms,links in old:
   if not all(e[i][p]==src and births[i][p]==t for i,p,src,t in links):continue
   rc+=1;d=owner[c[0]]
   if len(d)<=len(c):continue
   m=compile_dag(d,e,g)
   if m is None:continue
   adj,ports,vals,ev=m;full,_=patterns(len(ports))
   ends=[i for i in d if i not in c and not adj[i]]
   for src in terms:
    if vals[src] in (0,full):continue
    for dst,p in adj[src]:
     if dst in c or p!=2:continue
     birth=births[dst][2]
     if not 0<birth<2**18:continue
     a0,a1=ev((dst,2,0)),ev((dst,2,1))
     effect=[i for i in ends if vals[i]!=a0[i] and vals[i]!=a1[i]]
     if not effect:continue
     idx=[sum(((i//8+j+phase)&1)<<q for q,(i,j) in enumerate(ports)) for phase in (0,1)]
     bits=lambda v:[(v>>i)&1 for i in idx]
     ambient=all(any(bits(vals[i])!=bits(v[i]) for i in effect) for v in (a0,a1))
     alt=[]
     for j in range(N):
      s=e[j][2];born=births[j][2]
      if j in d or s in d or s>=N or not 0<born<2**18:continue
      score=((g[j]>>1)!=(g[dst]>>1),(g[s]&1)!=(g[src]&1),abs(born-birth),j)
      alt.append((score,j,s,born))
     if alt:
      score,j,s,born=min(alt)
      options.append(dict(world=start+k,old=list(c),new=list(d),internal=links,target=[dst,src,birth],control=[j,s,born],ambient=ambient,ends=effect,match=list(score[:3])))
  if options:results.append(min(options,key=lambda z:(not z['ambient'],z['target'],z['old'])))
 return ec,rc,results
class Stop(Exception):pass
class Queue:
 def __init__(self,a):
  self.a=a;self.root=Path(a.output);self.root.mkdir(parents=True,exist_ok=True)
  self.deadline=time.monotonic()+a.hours*3600;self.lock=self.root/'RUNNING.lock'
  self.lock.mkdir();self.started=time.time()
  self.cfg=dict(worlds=a.worlds,workers=a.workers,seed=a.seed,arms=[[2,900,1600],[0,661,1075]],schema=1)
 def guard(self):
  if time.monotonic()>=self.deadline:raise Stop('time budget reached')
  if (self.root/'STOP').exists():raise Stop('STOP requested')
  if shutil.disk_usage(self.root).free<12*1024**3:raise Stop('disk reserve reached')
  r=subprocess.run(['nvidia-smi','--query-gpu=temperature.gpu','--format=csv,noheader,nounits'],capture_output=True,text=True,timeout=10,check=True)
  if max(float(s.strip()) for s in r.stdout.splitlines() if s.strip())>=86:raise Stop('GPU temperature >=86C at batch boundary')
 def execute(self,d,mode,ar,cr,seed,w,steps,prev=None,clamp=None,test=False):
  self.guard();d.mkdir(parents=True,exist_ok=True)
  branch=clamp is not None;rows=BR if branch else ROWS
  exe='branch.exe' if branch else 'evolve.exe';spv='branch.spv' if branch else 'evolve.spv'
  if not (d/spv).exists():shutil.copy2(BASE/spv,d/spv)
  t0=0 if prev is None else int(state(prev,w,rows)[1,0]);assert steps%1024==0
  name=(f'branch_{clamp}_' if branch else 'state_')+f'{seed}_{mode}_{w}_{t0+steps}.bin'
  dst=d/name;manifest=dst.with_suffix('.json')
  spec=dict(mode=mode,ar=ar,cr=cr,seed=seed,w=w,steps=steps,t0=t0,clamp=clamp,input_sha=sha(prev) if prev else None,exe_sha=sha(BASE/exe),shader_sha=sha(BASE/spv),test=test)
  if manifest.exists():
   old=json.loads(manifest.read_text());assert old['spec']==spec and old['sha256']==sha(dst);return dst
  cmd=[str(BASE/exe),str(w),'1024',str(steps//1024),str(mode),str(ar),str(cr),str(seed),'test' if test else 'run',str(prev) if prev else '-']
  if branch:cmd.append(str(clamp))
  r=subprocess.run(cmd,cwd=d,env=ENV,capture_output=True,text=True,check=True,timeout=min(120,max(1,int(self.deadline-time.monotonic()))))
  if test and 'CPU exact match' not in r.stdout:raise RuntimeError('exactness failed')
  assert np.all(state(dst,w,rows)[1]==t0+steps)
  save(manifest,dict(spec=spec,sha256=sha(dst),stdout=r.stdout))
  print(name,flush=True);return dst
 def smoke(self):
  p=self.root/'smoke';a=self.execute(p,2,900,1600,28101,129,1024,test=True)
  b=self.execute(p,2,900,1600,28101,129,1024,a,test=True)
  c=self.execute(p/'direct',2,900,1600,28101,129,2048,test=True)
  assert sha(b)==sha(c)
  y=np.zeros((BR,129),dtype='<u4');y[:ROWS]=state(b,129);n=y[8:584].reshape(N,9,129)
  tagged=0
  for k in range(129):
   ids=np.flatnonzero(n[:,3,k]<N)
   if len(ids):
    dst=int(ids[0]);y[7,k]=tag(dst,int(n[dst,3,k]),int(n[dst,8,k]));tagged+=1
  assert tagged>0
  inp=p/'branch_input.bin';y.tofile(inp)
  for c in (0,1,2):self.execute(p,2,900,1600,28102,129,1024,inp,c,True)
  print('GPU/CPU exactness and replay passed',flush=True)
 def compare(self,initial,final,cs,group):
  w=len(cs);a=state(initial,w,BR);b=state(final,w,BR)
  x=a[8:584].reshape(N,9,w);y=b[8:584].reshape(N,9,w);rows=[]
  for k,c in enumerate(cs):
   dst,src,birth=c[group];td,ts,tb=c['target']
   kept=all(int(y[i,1+p,k])==s and int(y[i,6+p,k])==t for i,p,s,t in c['internal'])
   rows.append(dict(world=c['world'],old_internal_retained=bool(kept),selected_edge_retained=bool(y[dst,3,k]==src and y[dst,8,k]==birth),original_module_control_retained=bool(kept and y[td,3,k]==ts and y[td,8,k]==tb),applied=int(b[584,k]),changed_output=int(b[585,k]),changed_ports=int(np.count_nonzero(x[:,1:4,k]!=y[:,1:4,k])),final_links=int(b[2,k])-int(b[3,k])))
  return rows
 def wave(self,i,pool):
  mode,ar,cr=self.cfg['arms'][i%2];seed=self.a.seed+i//2;w=self.a.worlds
  d=self.root/f'wave_{i:05d}';d.mkdir(exist_ok=True)
  if (d/'complete.json').exists():return
  start=self.execute(d,mode,ar,cr,seed,w,32768)
  end=self.execute(d,mode,ar,cr,seed,w,BLOCK,start)
  self.guard()
  jobs=[(str(start),str(end),w,k,min(w,k+128)) for k in range(0,w,128)]
  rows=list(pool.map(candidates,jobs));cs=[c for _,_,z in rows for c in z]
  save(d/'targets.json',cs)
  report=dict(wave=i,mode=mode,seed=seed,worlds=w,eligible=sum(x[0] for x in rows),retained=sum(x[1] for x in rows),selected=len(cs),ambient=sum(x['ambient'] for x in cs),branches={})
  if cs:
   k=len(cs);a=state(end,w);s=np.zeros((BR,k),dtype='<u4');s[:ROWS]=a[:,[c['world'] for c in cs]]
   native=[]
   for group in ('target','control'):
    self.guard();folder=d/group;folder.mkdir(exist_ok=True)
    s[7]=[tag(*c[group]) for c in cs];inp=folder/'initial.bin';s.tofile(inp)
    for clamp in (0,1,2):
     f=self.execute(folder,mode,ar,cr,seed,k,BLOCK,inp,clamp)
     report['branches'][f'{group}_{clamp}']=self.compare(inp,f,cs,group)
     if clamp==0:native.append(f)
   a,b=[state(p,k,BR) for p in native]
   assert np.array_equal(a[:7],b[:7]) and np.array_equal(a[8:584],b[8:584])
   report['paired_effects']={}
   for group in ('target','control'):
    x=report['branches'][f'{group}_0']
    for clamp in (1,2):
     y=report['branches'][f'{group}_{clamp}']
     report['paired_effects'][f'{group}_{clamp}']={key:sum(int(b[key])-int(a[key]) for a,b in zip(x,y)) for key in ('old_internal_retained','original_module_control_retained','final_links')}
  prev=end;t=40960;report['long_checkpoints']=[]
  for goal in (131072,262144,524288,1048576):
   prev=self.execute(d/'long',mode,ar,cr,seed,w,goal-t,prev);t=goal
   report['long_checkpoints'].append(dict(time=t,file=prev.name,sha256=sha(prev)))
  save(d/'complete.json',report)
  print('completed',i,'mode',mode,'selected',len(cs),'ambient',report['ambient'],flush=True)
 def run(self):
  p=self.root/'config.json'
  if p.exists():assert json.loads(p.read_text())==self.cfg
  else:save(p,self.cfg)
  self.smoke()
  if self.a.smoke_only:return
  with cf.ProcessPoolExecutor(max_workers=self.a.workers) as pool:
   for i in range(self.a.max_waves):
    self.guard();self.wave(i,pool)
    save(self.root/'progress.json',dict(last_complete=i,updated=time.time(),started=self.started))
def main():
 p=argparse.ArgumentParser();p.add_argument('--output',default=str(ROOT));p.add_argument('--hours',type=float,default=.5);p.add_argument('--worlds',type=int,default=8192);p.add_argument('--workers',type=int,default=20);p.add_argument('--seed',type=int,default=38001);p.add_argument('--max-waves',type=int,default=512);p.add_argument('--smoke-only',action='store_true');a=p.parse_args()
 assert 0<a.hours<=12 and 1<=a.worlds<=8192 and 1<=a.workers<=24
 q=Queue(a);status='completed';reason='requested waves completed'
 try:q.run()
 except Stop as e:status='stopped';reason=str(e);print('stopped:',e,flush=True)
 except BaseException as e:status='error';reason=repr(e);raise
 finally:
  save(q.root/'status.json',dict(status=status,reason=reason,started=q.started,ended=time.time()))
  q.lock.rmdir()
if __name__=='__main__':main()
