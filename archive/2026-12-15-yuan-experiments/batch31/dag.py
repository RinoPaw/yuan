import json,subprocess,sys,concurrent.futures,hashlib,time
from engine import O,save,sha
# Bounded post-processing DAG; GPU stages already materialized with per-checkpoint provenance.
tasks={
 'census':([],None,'cohort/*/census.json',8),
 'history':([],None,'history/*/probe.json',8),
 'material':([],None,'material_*.bin',576),
 'decode':(['history'],'40516_decode.py','40516_history_decode.json',1),
 'lineage':(['census'],'40517_lineage.py','40517_snapshot_lineage.json',1),
 'material_metrics':(['material'],'40520_metrics.py','40520_material_metrics.json',1),
 'reachability':([],'40519_reachability.py','40519_reachability.json',1),
}
state={}
def check(name):
 dep,script,glob,n=tasks[name];fs=sorted(O.glob(glob))
 if len(fs)!=n:raise RuntimeError(f'{name}: {len(fs)} != {n}')
 return {str(p.relative_to(O)):sha(p) for p in fs}
def run(name):
 dep,script,_,_=tasks[name];start=time.monotonic()
 if script:
  r=subprocess.run([sys.executable,str(O/script)],cwd=O,capture_output=True,text=True,timeout=40,check=True)
  log=r.stdout
 else:log='existing dependency'
 return dict(status='done',seconds=time.monotonic()-start,hashes=check(name),log=log)
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
 pending=set(tasks)
 while pending:
  ready=sorted(n for n in pending if all(state.get(d,{}).get('status')=='done' for d in tasks[n][0]))
  if not ready:
   for n in pending:state[n]=dict(status='blocked',deps=tasks[n][0])
   break
  fs={ex.submit(run,n):n for n in ready}
  for f in concurrent.futures.as_completed(fs):
   n=fs[f]
   try:state[n]=f.result()
   except Exception as e:state[n]=dict(status='failed',error=str(e))
   pending.remove(n);save(O/'dag_status.json',state);print(n,state[n]['status'],state[n].get('log','')[:3500],flush=True)
save(O/'dag_status.json',state)

