import concurrent.futures as cf,json,os,pathlib,subprocess,sys,time
from datetime import datetime,timezone
root=pathlib.Path(__file__).resolve().parent
jobs=[(s,h,w,d) for h in (4,8,12) for w in (8,32) for d in (0,1) for s in range(13,18)]
workers=12
env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',PYTHONUNBUFFERED='1')
status=dict(commit='ea7b6d6133030130504b70b14a9ddc9642f2af83',pid=os.getpid(),workers=workers,total=len(jobs),completed=0,failed=0,started_at=datetime.now(timezone.utc).isoformat(),phase='selftest',runs=[])
def save():
 p=root/'status.tmp';p.write_text(json.dumps(status,indent=2),encoding='utf-8');p.replace(root/'status.json')
def execute(args,log):
 with log.open('w',encoding='utf-8') as f:
  return subprocess.run([sys.executable,str(root/'embodied'/'planning_capacity.py'),*args],cwd=root,env=env,stdout=f,stderr=subprocess.STDOUT,creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS|subprocess.CREATE_NO_WINDOW).returncode
def job(item):
 s,h,w,d=item;arm=f'H{h}W{w}D{d}';key=f'{arm}_s{s}';out=root/'results'/key;start=time.monotonic()
 rc=execute(['--seed',str(s),'--horizon',str(h),'--width',str(w),'--dedup',str(d),'--out',str(out)],root/'logs'/f'{key}.log')
 if not rc:
  try:
   q=json.loads((out/f'{key}_t4800.json').read_text());assert len(q['trace'])==4800 and q['seed']==s and q['arm']==arm
  except Exception as e:print(key,e,flush=True);rc=98
 return dict(seed=s,arm=arm,exit=rc,seconds=round(time.monotonic()-start,2))
if __name__=='__main__':
 save();rc=execute(['--selftest'],root/'logs'/'selftest.log');status['selftest_exit']=rc
 if rc:
  status['phase']='blocked';status['finished_at']=datetime.now(timezone.utc).isoformat();save();sys.exit(rc)
 status['phase']='matrix';save()
 with cf.ThreadPoolExecutor(max_workers=workers) as pool:
  fs={pool.submit(job,j):j for j in jobs}
  for f in cf.as_completed(fs):
   try:r=f.result()
   except Exception as e:r=dict(seed=fs[f][0],arm=str(fs[f][1:]),exit=99,error=str(e))
   status['runs'].append(r);status['completed']+=int(r['exit']==0);status['failed']+=int(r['exit']!=0);save();print(json.dumps(r),flush=True)
 status['phase']='finished';status['finished_at']=datetime.now(timezone.utc).isoformat();save();sys.exit(int(bool(status['failed'])))
