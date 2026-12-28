import concurrent.futures as cf
import itertools,json,os,pathlib,subprocess,sys,time
from datetime import datetime,timezone
root=pathlib.Path(__file__).resolve().parent
arms=[f'U{i}' for i in range(8)]+['capital','risk_capital']
seeds=[3,4,5,6,7,13,14,15,16,17]
jobs=list(itertools.product(seeds,arms))
workers=int(sys.argv[1]) if len(sys.argv)>1 else 12
env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',NUMEXPR_NUM_THREADS='1',PYTHONUNBUFFERED='1')
status={'commit':'52adcab2b52525adeea79fec37788da2e312f5a2','pid':os.getpid(),'workers':workers,'total':len(jobs),'started_at':datetime.now(timezone.utc).isoformat(),'completed':0,'failed':0,'runs':[]}
def save():
    p=root/'status.tmp'
    p.write_text(json.dumps(status,indent=2),encoding='utf-8')
    p.replace(root/'status.json')
def job(item):
    seed,arm=item
    key=f'{arm}_s{seed}'
    out=root/'results'/key
    out.mkdir(parents=True,exist_ok=True)
    target=out/f'{arm}_s{seed}_t4800.json'
    start=time.monotonic()
    if target.exists():
        q=json.loads(target.read_text(encoding='utf-8'))
        if q['steps']==4800 and q['arm']==arm and q['seed']==seed and len(q['trace'])==4800:
            return dict(arm=arm,seed=seed,exit=0,resumed=True,seconds=0)
        raise ValueError(f'Invalid existing result: {target}')
    with (root/'logs'/f'{key}.log').open('w',encoding='utf-8') as log:
        r=subprocess.run([sys.executable,str(root/'embodied'/'unified_online_experiment.py'),'--arms',arm,'--seeds',str(seed),'--steps','4800','--out',str(out),'--trace'],cwd=root,env=env,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS|subprocess.CREATE_NO_WINDOW)
    rc=r.returncode
    if not rc:
        try:
            q=json.loads(target.read_text(encoding='utf-8'))
            assert q['steps']==4800 and len(q['trace'])==4800 and q['arm']==arm and q['seed']==seed
        except Exception as e:
            print(key,e,flush=True)
            rc=98
    return dict(arm=arm,seed=seed,exit=rc,resumed=False,seconds=round(time.monotonic()-start,2))
if __name__=='__main__':
    save()
    with cf.ThreadPoolExecutor(max_workers=workers) as pool:
        fs={pool.submit(job,item):item for item in jobs}
        for f in cf.as_completed(fs):
            try: r=f.result()
            except Exception as e: r=dict(seed=fs[f][0],arm=fs[f][1],exit=99,error=str(e))
            status['runs'].append(r)
            status['completed']+=int(r['exit']==0)
            status['failed']+=int(r['exit']!=0)
            save()
            print(json.dumps(r),flush=True)
    status['finished_at']=datetime.now(timezone.utc).isoformat()
    save()
    sys.exit(int(bool(status['failed'])))
