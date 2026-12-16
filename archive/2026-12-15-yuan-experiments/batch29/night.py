import argparse,concurrent.futures as cf,hashlib,json,os,subprocess,sys,time,shutil,traceback
from pathlib import Path
import numpy as np
from observe import inspect_job
from probe import probe,relation,history_probe
from material import material
ROOT=Path(__file__).resolve().parent
ENV=os.environ.copy();ENV['PATH']=r'D:\Environment\msys64\clang64\bin'+os.pathsep+ENV['PATH']
def save(p,v):
 p.parent.mkdir(parents=True,exist_ok=True);q=p.with_suffix('.tmp');q.write_text(json.dumps(v,ensure_ascii=True,indent=1),encoding='utf-8');q.replace(p)
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
class Stop(Exception):pass
class Queue:
 def __init__(self,a):
  self.a=a;self.dest=ROOT/a.run;self.dest.mkdir(exist_ok=True);self.start=time.time();self.deadline=time.monotonic()+a.hours*3600
  self.lock=self.dest/'RUNNING.lock';self.lock.mkdir()
  self.updates=0;self.completed=0;self.errors=[];self.gpu_ok=True;self.phase='startup';self.cpu_done=0
  self.initial_free=shutil.disk_usage(self.dest).free;self.baseline=digest(ROOT/'evolve.exe');self.shader=digest(ROOT/'evolve.spv')
 def progress(self,detail):
  save(self.dest/'progress.json',dict(pid=os.getpid(),phase=self.phase,detail=detail,elapsed=time.time()-self.start,remaining=max(0,self.deadline-time.monotonic()),completed=self.completed,gpu_updates=self.updates,cpu_jobs=self.cpu_done,errors=self.errors[-8:],gpu_available=self.gpu_ok,updated=time.time()))
 def guard(self):
  if time.monotonic()>self.deadline:raise Stop('six-hour budget reached')
  if (self.dest/'STOP').exists():raise Stop('STOP requested')
  free=shutil.disk_usage(self.dest).free
  if free<24*1024**3 or self.initial_free-free>60*1024**3:raise Stop('disk budget reached')
 def health(self):
  self.guard()
  r=subprocess.run(['nvidia-smi','--query-gpu=temperature.gpu,utilization.gpu,power.draw,memory.free','--format=csv,noheader,nounits'],capture_output=True,text=True,timeout=10,check=True)
  line=r.stdout.strip().splitlines()[0];temp=float(line.split(',')[0])
  with (self.dest/'telemetry.jsonl').open('a') as f:f.write(json.dumps(dict(t=time.time(),gpu=line,phase=self.phase))+'\n')
  if temp>=86:raise RuntimeError('GPU temperature >=86C; suspend GPU work')
 def execute(self,d,mode,seed,w,steps,prev=None,ar=900,cr=1600,test=False):
  self.health();assert steps%1024==0
  d.mkdir(parents=True,exist_ok=True)
  shader=d/'evolve.spv'
  if not shader.exists():shutil.copy2(ROOT/'evolve.spv',shader)
  assert digest(shader)==self.shader
  t0=0
  if prev:
   a=np.memmap(prev,dtype='<u4',mode='r',shape=(584,w));t0=int(a[1,0]);del a
  f=d/f'state_{seed}_{mode}_{w}_{t0+steps}.bin';meta=f.with_suffix('.json')
  spec=dict(seed=seed,mode=mode,w=w,steps=steps,t0=t0,ar=ar,cr=cr,input=str(prev) if prev else None,input_sha=digest(prev) if prev else None,exe_sha=self.baseline,shader_sha=self.shader)
  if meta.exists():
   z=json.loads(meta.read_text());assert z['spec']==spec and digest(f)==z['sha256'];return f
  cmd=[str(ROOT/'evolve.exe'),str(w),'1024',str(steps//1024),str(mode),str(ar),str(cr),str(seed),'test' if test else 'run',str(prev) if prev else '-']
  t=time.monotonic()
  r=subprocess.run(cmd,cwd=d,env=ENV,check=True,capture_output=True,text=True,timeout=max(1,min(180,int(self.deadline-time.monotonic()))))
  if test and 'CPU exact match' not in r.stdout:raise RuntimeError('exact check failed')
  if f.stat().st_size!=584*w*4:raise RuntimeError('checkpoint size')
  a=np.memmap(f,dtype='<u4',mode='r',shape=(584,w));assert np.all(a[1]==t0+steps)
  n=a[8:].reshape(64,9,w);stats=dict(links=float((a[2].astype('int64')-a[3]).mean()),flips=int(a[4].sum(dtype=np.uint64)),changes=int(a[7].sum(dtype=np.uint64)),rule_diversity=float(np.mean([len(np.unique(n[:,0,i]&510)) for i in range(min(w,128))])))
  del n,a
  save(meta,dict(spec=spec,sha256=digest(f),stats=stats,stdout=r.stdout,wall=time.monotonic()-t))
  self.updates+=w*steps;print(self.phase,f.name,stats,flush=True);return f
 def safe(self,*args,**kw):
  if not self.gpu_ok:return None
  try:return self.execute(*args,**kw)
  except Stop:raise
  except Exception as e:
   self.errors.append(dict(phase=self.phase,error=repr(e),time=time.time()));self.progress('GPU job failed; isolating')
   try:self.execute(self.dest/'recovery'/str(len(self.errors)),0,39999,129,1024,test=True)
   except Stop:raise
   except Exception as ex:self.gpu_ok=False;self.errors.append(dict(phase=self.phase,error=repr(ex)))
   return None
 def inspect(self,pool,paths,w):
  sample=min(w,self.a.assay);jobs=[([str(p) for p in paths],w,i,min(i+32,sample)) for i in range(0,sample,32)]
  from collections import Counter
  rows=list(pool.map(inspect_job,jobs));c=sum((Counter(z['counts']) for z in rows),Counter())
  return dict(counts=dict(c),candidates=sorted([v for z in rows for v in z['candidates']],key=lambda z:-z['score'])[:64],probe=probe(paths[-1],w),transition=relation(paths[0],paths[-1],w))
 def sweep(self,pool):
  self.phase='rule mechanisms';items=[]
  for m in range(16):
   self.guard();self.progress(f'mechanism {m}')
   d=self.dest/'screen'/str(m);w=self.a.worlds
   a=self.safe(d,m,39100,w,32768)
   if a is None:continue
   b=self.safe(d,m,39100,w,8192,a)
   if b is None:continue
   c=self.safe(d,m,39100,w,8192,b)
   if c is None:continue
   z=self.inspect(pool,[a,b,c],w);save(d/'analysis.json',z)
   # Check the conserved rule-bit counts per world for exchange modes.
   x=np.memmap(a,dtype='<u4',mode='r',shape=(584,w))[8::9];y=np.memmap(c,dtype='<u4',mode='r',shape=(584,w))[8::9]
   if m in (3,13):assert all(np.array_equal(((x>>i)&1).sum(axis=0),((y>>i)&1).sum(axis=0)) for i in range(1,9))
   if m==14:assert np.array_equal(((x>>9)&1).sum(axis=0),((y>>9)&1).sum(axis=0))
   del x,y
   items.append(dict(mode=m,path=c,w=w,analysis=z));self.completed+=1
   print('screen',m,z['counts'],flush=True)
  return items
 def histories(self,pool,items):
  self.phase='environment histories'
  for row in items:
   m=row['mode']
   if m not in (0,2,5,6,7,12,13,15):continue
   self.guard();self.progress(f'history forks {m}')
   d=self.dest/'history'/str(m);w=row['w'];p=row['path'];branches=[]
   for h in (1,3,4):
    f=self.safe(d/str(h),m+16*h,39200+m,w,65536,p)
    if f is None:continue
    # Identical environment during wash, keep all other dynamics unchanged.
    g=self.safe(d/str(h),m,39200+m,w,8192,f)
    if g is not None:branches.append((h,f,g))
   out=[]
   if len(branches)>1:
    a=branches[0]
    for b in branches[1:]:
     out.append(dict(a=a[0],b=b[0],after_history=history_probe(a[1],b[1],w),after_wash=history_probe(a[2],b[2],w)))
   save(d/'analysis.json',out);self.completed+=1
 def select(self,items):
  self.phase='candidate continuations';out=[]
  for row in items:
   self.guard();m=row['mode'];w=row['w'];a=row['analysis'];p=row['path']
   # Select up to32 functionality candidates, 16 feedback candidates, and16 unselected indexes.
   ids=list(dict.fromkeys([z['world'] for z in a['candidates'][:32]]+list(np.argsort(a['probe']['late_per_world'])[-16:])+list(range(min(w,16)))))
   if not ids:continue
   d=self.dest/'lineages'/str(m);d.mkdir(parents=True,exist_ok=True)
   n=np.memmap(p,dtype='<u4',mode='r',shape=(584,w));f=d/'initial.bin';np.asarray(n[:,ids]).tofile(f)
   save(d/'lineage.json',dict(source=str(p),source_sha=digest(p),worlds=[int(i) for i in ids],mode=m))
   out.append(dict(mode=m,w=len(ids),path=f,origin=f,dir=d,seed=39300+m))
  return out
 def develop(self,pool,lineages):
  self.phase='longitudinal development'
  # Original selected histories continue. Distinct exposure forks are retained separately.
  for epoch,steps in enumerate((262144,1048576,4194304,8388608,16777216,33554432,67108864,134217728)):
   next_rows=[]
   for row in lineages:
    self.guard();m=row['mode'];w=row['w'];p=row['path'];d=row['dir'];seed=row['seed']
    self.progress(f'lineage {m} epoch {epoch}, {steps} updates/world')
    # Limit a single command to 4M updates per world; no long opaque dispatch.
    remaining=steps
    while remaining:
     step=min(remaining,4194304)
     f=self.safe(d/'native',m,seed,w,step,p)
     if f is None:break
     p=f;remaining-=step
    if remaining:continue
    z=self.inspect(pool,[row['origin'],row['path'],p],w)
    save(d/f'epoch_{epoch:02d}.json',z);row['path']=p
    self.completed+=1;next_rows.append(row)
    if epoch in (0,2,4):
     for h in (2,5):
      f=self.safe(d/f'epoch{epoch}_env{h}',m+16*h,seed,w,262144,p)
      if f is not None:save(f.with_suffix('.probe.json'),history_probe(p,f,w))
   lineages=next_rows
   if not lineages:break
 def harvest(self,futures,wait=False):
  for f,job in list(futures.items()):
   if f.done() or wait:
    try:
     z=f.result();save(self.dest/'material'/('_'.join(map(str,job))+'.json'),z);self.cpu_done+=1
    except Exception as e:self.errors.append(dict(phase='material',job=job,error=repr(e)))
    del futures[f]
 def run(self):
  self.progress('starting')
  self.phase='acceptance'
  a=self.safe(self.dest/'acceptance',3,39901,129,2048,test=True)
  if a:
   b=self.safe(self.dest/'acceptance',3,39901,129,2048,a,test=True)
   c=self.safe(self.dest/'acceptance'/'direct',3,39901,129,4096,test=True)
   if b and c:assert digest(b)==digest(c)
  if self.a.smoke:
   with cf.ProcessPoolExecutor(max_workers=2) as pool:
    d=self.dest/'smoke';w=32;a=self.execute(d,5,39902,w,4096);b=self.execute(d,5,39902,w,4096,a)
    z=self.inspect(pool,[a,b],w);save(d/'analysis.json',z)
    save(d/'material.json',pool.submit(material,(39000,4,10000,16)).result())
    self.completed+=1
   return
  # CPU material jobs are distinct sizes/mechanisms rather than large replicate batches.
  with cf.ProcessPoolExecutor(max_workers=12) as matpool, cf.ProcessPoolExecutor(max_workers=10) as pool:
   jobs=[(39400+m*10+l,m,4000000,l) for m in range(5) for l in (16,32,64)]
   futures={matpool.submit(material,j):j for j in jobs}
   try:
    items=self.sweep(pool);self.harvest(futures)
    self.histories(pool,items);self.harvest(futures)
    lineages=self.select(items);self.harvest(futures)
    self.develop(pool,lineages)
   finally:self.harvest(futures,True)
 def finish(self,status,reason):
  self.progress(reason)
  save(self.dest/'status.json',dict(status=status,reason=reason,phase=self.phase,started=self.start,ended=time.time(),gpu_updates=self.updates,completed=self.completed,cpu_jobs=self.cpu_done,errors=self.errors))
  self.lock.rmdir()
import threading,ctypes
def monitor(stop,path):
 class FT(ctypes.Structure):_fields_=[('lo',ctypes.c_uint32),('hi',ctypes.c_uint32)]
 def cpu():
  a,b,c=FT(),FT(),FT()
  if not ctypes.windll.kernel32.GetSystemTimes(ctypes.byref(a),ctypes.byref(b),ctypes.byref(c)):return None
  return [int(x.lo)+(int(x.hi)<<32) for x in (a,b,c)]
 last=cpu()
 while not stop.wait(3):
  try:
   now=cpu();load=None
   if now and last:
    di,dk,du=[b-a for a,b in zip(last,now)]
    if dk+du:load=100*(1-di/(dk+du))
   last=now
   r=subprocess.run(['nvidia-smi','--query-gpu=temperature.gpu,utilization.gpu,power.draw,clocks.sm,memory.used,fan.speed','--format=csv,noheader,nounits'],capture_output=True,text=True,timeout=8,check=True)
   with path.open('a') as f:f.write(json.dumps(dict(t=time.time(),cpu_percent=load,gpu=r.stdout.strip()))+'\n')
  except Exception as e:
   with path.open('a') as f:f.write(json.dumps(dict(t=time.time(),error=repr(e)))+'\n')

def main():
 p=argparse.ArgumentParser();p.add_argument('--run',default='night6');p.add_argument('--hours',type=float,default=6);p.add_argument('--worlds',type=int,default=1024);p.add_argument('--assay',type=int,default=256);p.add_argument('--smoke',action='store_true');a=p.parse_args()
 assert 0<a.hours<=6 and 1<=a.assay<=a.worlds<=2048
 q=Queue(a);status='completed';reason='planned exploratory jobs complete'
 stop=threading.Event();th=threading.Thread(target=monitor,args=(stop,q.dest/'load.jsonl'),daemon=True);th.start()
 try:q.run()
 except Stop as e:status='stopped';reason=str(e)
 except Exception as e:status='error';reason=repr(e);traceback.print_exc()
 finally:
  stop.set();th.join(timeout=10);q.finish(status,reason)
 if status=='error':sys.exit(1)
if __name__=='__main__':main()

