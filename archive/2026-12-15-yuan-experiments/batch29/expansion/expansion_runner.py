import argparse, concurrent.futures as cf, collections, hashlib,json,os,subprocess,time,shutil,random,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parent
NIGHT=ROOT.parent/'night6'
ENV=os.environ.copy();ENV['PATH']=r'D:\Environment\msys64\clang64\bin'+os.pathsep+ENV['PATH']
def save(p,v):
 p.parent.mkdir(parents=True,exist_ok=True);q=p.with_suffix('.tmp');q.write_text(json.dumps(v,indent=1),encoding='utf-8');q.replace(p)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run(job):
 d=ROOT/'worlds'/job['id'];d.mkdir(parents=True,exist_ok=True);out=d/'state.bin';meta=d/'result.json'
 if meta.exists():
  z=json.loads(meta.read_text());assert {k:v for k,v in z['job'].items() if k!='deadline'}=={k:v for k,v in job.items() if k!='deadline'} and z['sha256']==sha(out);return z
 prev=job.get('prev') or '-'
 args=[str(ROOT/'exchange.exe'),str(job['L']),str(job['mode']),str(job['env']),str(job['seed']),str(job['density']),str(job['steps']),prev,str(out),str(job['probe'])]
 t=time.time();r=subprocess.run(args,env=ENV,capture_output=True,text=True,check=True,timeout=max(1,min(150,job.get('deadline',time.time()+150)-time.time())),creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS)
 z=json.loads(r.stdout);z.update(job=job,path=str(out),sha256=sha(out),input_sha=sha(Path(prev)) if prev!='-' else None,wall=time.time()-t)
 save(meta,z);return z
def make(id,L,m,h,seed,density,steps,probe,prev=None):
 return dict(id=id,L=L,mode=m,env=h,seed=seed,density=density,steps=steps,probe=probe,prev=prev)
def branch(id,z,mode,env,steps,probe):
 a=z['job'];return make(id,a['L'],mode,env,a['seed'],a['density'],steps,probe,z['path'])
def compare(a,b):
 x=Path(a['path']).read_bytes()[40:];y=Path(b['path']).read_bytes()[40:]
 assert len(x)==len(y)
 return sum((u^v).bit_count() for u,v in zip(x,y))/(8*len(x))
def screen():
 # Distinct choices of controller interpretation, geometric neighborhood,
 # gate condition, and transport. One world per size/density per rule variant.
 return [make(f'screen_{m:03d}_{L}_{d}',L,m,0,40101,d,12_000_000,400_000) for m in range(128) for L,d in [(32,500),(64,250 if m%2 else 750)]]
def pick(z):
 # This selects which *external diagnostic* to pursue, never changes local laws.
 a=z['state'];p=z['probe'];n=z['job']['L']**2*8
 return abs(a['neighbor_difference']-2*a['density']*(1-a['density']))+p[0]['bit_difference']/n
def history_jobs(rows):
 groups=collections.defaultdict(list)
 for z in rows:groups[z['job']['mode']&15].append(z)
 out=[]
 for key,ls in groups.items():
  z=max(ls,key=pick);m=z['job']['mode']
  for env in (0,1,2,3,4,5):
   out.append(branch(f'history_{key:02d}_{env}',z,m,env,32_000_000,400_000))
 return out
def wash_jobs(rows):
 return [branch('wash_'+z['job']['id'],z,z['job']['mode'],0,8_000_000,400_000) for z in rows]
def lineage_jobs(rows,epoch):
 # Novel experiments on existing history: change geometry/gate/transport one
 # property at a time, preserve native branch at each epoch.
 out=[]
 for i,z in enumerate(rows):
  m=z['job']['mode'];step=min(1_000_000_000,64_000_000*(epoch+1));probe=min(8_000_000,400_000*(epoch+1))
  for label,mode,h in [('native',m,0),('geometry',m^([4,8][epoch%2]),0),('role',m^([1,2,16,32,64][epoch%5]),0),('environment',m,1+epoch%5)]:
   out.append(branch(f'epoch_{epoch:03d}_{i:02d}_{label}',z,mode,h,step,probe))
 return out
def guard(deadline):
 if time.time()>=deadline:raise StopIteration('original six-hour deadline')
 if (ROOT/'STOP').exists():raise StopIteration('STOP requested')
 if shutil.disk_usage(ROOT).free<36*1024**3:raise StopIteration('disk reserve')
def progress(phase,rows,errors,deadline):
 save(ROOT/'progress.json',dict(phase=phase,completed=len(rows),updates=sum(z['job']['steps'] for z in rows),probe_updates=sum(2*z['job']['probe'] for z in rows),remaining=max(0,deadline-time.time()),errors=errors[-8:],updated=time.time()))
def main():
 launch=json.loads((NIGHT/'launch.json').read_text(encoding='utf-8-sig'))
 from datetime import datetime
 deadline=datetime.fromisoformat(launch['start']).timestamp()+launch['budget_seconds']
 lock=ROOT/'RUNNING.lock';lock.mkdir()
 save(ROOT/'launch.json',dict(pid=os.getpid(),deadline=deadline,main_pid=launch['pid'],workers=16))
 rows=[];errors=[];phase='screen';seen=set()
 def batch(pool,jobs):
  guard(deadline);it=iter(jobs);pending={};done=[]
  while True:
   try:
    guard(deadline)
    while len(pending)<16:
     j=next(it,None)
     if j is None:break
     if j['id'] in seen:continue
     seen.add(j['id']);j['deadline']=deadline
     pending[pool.submit(run,j)]=j
   except StopIteration:pass
   if not pending:break
   fs,_=cf.wait(pending,timeout=2,return_when=cf.FIRST_COMPLETED)
   for f in fs:
    j=pending.pop(f)
    try:z=f.result();rows.append(z);done.append(z);print(phase,j['id'],z['state'],flush=True)
    except Exception as e:errors.append(dict(job=j['id'],error=repr(e)));print('error',j['id'],repr(e),flush=True)
   progress(phase,rows,errors,deadline)
  return done
 status='stopped';reason='budget'
 try:
  with cf.ThreadPoolExecutor(max_workers=16) as pool:
   a=batch(pool,screen());guard(deadline)
   if not a:raise RuntimeError('no completed screen')
   phase='environment history';b=batch(pool,history_jobs(a));guard(deadline)
   phase='common environment wash';c=batch(pool,wash_jobs(b));guard(deadline)
   by=collections.defaultdict(list)
   for z in c:by[z['job']['id'].rsplit('_',1)[0]].append(z)
   out=[]
   for key,ls in by.items():
    native=next((z for z in ls if z['job']['id'].endswith('_0')),None)
    if native:
     for z in ls:
      if z is not native:out.append(dict(group=key,history=z['job']['id'],post_wash_bit_difference=compare(native,z),same_mass=native['state']['mass']==z['state']['mass']))
   save(ROOT/'history_comparison.json',out)
   lineages=[max(ls,key=pick) for ls in by.values()] or sorted(a,key=pick,reverse=True)[:16]
   epoch=0
   while True:
    guard(deadline);phase=f'candidate development {epoch}'
    extra=[]
    for p in sorted((ROOT/'inbox').glob('*.json')):
     try:
      for j in json.loads(p.read_text()):
       assert all(k in j for k in ('id','L','mode','env','seed','density','steps','probe','prev'))
       assert j['id'].isascii() and j['id'].replace('_','').isalnum() and 8<=j['L']<=256 and 0<=j['mode']<128 and 0<=j['env']<=5 and 0<j['steps']<=1000000000 and 0<j['probe']<=8000000
       if j['prev']:assert Path(j['prev']).resolve().is_relative_to(ROOT.resolve())
       if j['id'] not in seen:extra.append(j)
     except Exception as e:errors.append(dict(file=p.name,error=repr(e)))
    if extra:batch(pool,extra)
    z=batch(pool,lineage_jobs(lineages,epoch))
    if not z:raise RuntimeError('no completed continuation')
    native=[r for r in z if r['job']['id'].endswith('_native')]
    if native:lineages=native
    epoch+=1
 except StopIteration as e:reason=str(e)
 except BaseException as e:status='error';reason=repr(e);traceback.print_exc()
 finally:
  progress(phase,rows,errors,deadline);save(ROOT/'status.json',dict(status=status,reason=reason,completed=len(rows),errors=errors,ended=time.time()));lock.rmdir()
if __name__=='__main__':main()

