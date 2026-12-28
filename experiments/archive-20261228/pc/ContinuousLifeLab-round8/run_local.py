import concurrent.futures as cf,json,os,pathlib,subprocess,sys,time
from datetime import datetime,timezone
root=pathlib.Path(__file__).resolve().parent
jobs=[(s,a) for s in range(13,23) for a in ['L0','L1','O0','O1']]
workers=12
env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',PYTHONUNBUFFERED='1')
status=dict(commit='88bff5ff89100efa7d6526d1a1150d092c4931fc',pid=os.getpid(),workers=workers,total=len(jobs),completed=0,failed=0,started_at=datetime.now(timezone.utc).isoformat(),runs=[])
def save():
 p=root/'status.tmp';p.write_text(json.dumps(status,indent=2),encoding='utf-8');p.replace(root/'status.json')
def job(item):
 s,a=item;key=f'{a}_s{s}';out=root/'results'/key;start=time.monotonic()
 with (root/'logs'/f'{key}.log').open('w',encoding='utf-8') as log:
  r=subprocess.run([sys.executable,str(root/'embodied'/'model_planning_isolation.py'),'--arm',a,'--seed',str(s),'--out',str(out)],cwd=root,env=env,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS|subprocess.CREATE_NO_WINDOW)
 rc=r.returncode
 if not rc:
  try:
   q=json.loads((out/f'{key}_t4800.json').read_text());assert len(q['trace'])==4800 and len(q['value_probes'])==240 and q['seed']==s and q['arm']==a
  except Exception as e: print(key,e,flush=True);rc=98
 return dict(seed=s,arm=a,exit=rc,seconds=round(time.monotonic()-start,2))
if __name__=='__main__':
 save()
 with cf.ThreadPoolExecutor(max_workers=workers) as pool:
  fs={pool.submit(job,j):j for j in jobs}
  for f in cf.as_completed(fs):
   try:r=f.result()
   except Exception as e:r=dict(seed=fs[f][0],arm=fs[f][1],exit=99,error=str(e))
   status['runs'].append(r);status['completed']+=int(r['exit']==0);status['failed']+=int(r['exit']!=0);save();print(json.dumps(r),flush=True)
 status['finished_at']=datetime.now(timezone.utc).isoformat();save();sys.exit(int(bool(status['failed'])))
