from pathlib import Path
import hashlib,json,subprocess,os,sys,shutil
import numpy as np
O=Path(__file__).resolve().parent
SRC=O.parent/'batch29'
W=128
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,x):
 tmp=p.with_suffix('.tmp');tmp.write_text(json.dumps(x,indent=2));tmp.replace(p)
def evolve(d,w,mode,seed,delta,prev=None,ar=900,cr=1600):
 d.mkdir(parents=True,exist_ok=True)
 shader=d/'evolve.spv'
 if not shader.exists():shutil.copy2(SRC/'evolve.spv',shader)
 t0=int(np.memmap(prev,dtype='<u4',mode='r',shape=(584,w))[1,0]) if prev else 0
 out=d/f'state_{seed}_{mode}_{w}_{t0+delta}.bin';meta=out.with_suffix('.json')
 spec=dict(mode=mode,seed=seed,W=w,steps=delta,ar=ar,cr=cr,input_sha=sha(prev) if prev else None,exe=sha(SRC/'evolve.exe'),shader=sha(shader))
 if meta.exists() and out.exists():
  z=json.loads(meta.read_text())
  if z['spec']==spec and z['sha']==sha(out):return out
  raise RuntimeError('checkpoint conflict')
 env=os.environ.copy();env['PATH']=r'D:\Environment\msys64\clang64\bin;'+env['PATH']
 args=[str(SRC/'evolve.exe'),str(w),'1024',str(delta//1024),str(mode),str(ar),str(cr),str(seed),'run',str(prev) if prev else '-']
 r=subprocess.run(args,cwd=d,env=env,capture_output=True,text=True,check=True,timeout=35)
 assert out.exists() and out.stat().st_size==584*w*4
 save(meta,dict(spec=spec,sha=sha(out),stdout=r.stdout))
 return out
def read(p,w):return np.memmap(p,dtype='<u4',mode='r',shape=(584,w)).T.reshape(w,584)
def cohort(mode,seed):
 d=O/'cohort'/f'{mode}_{seed}';prev=None
 for delta in (2048,6144,24576,98304):
  prev=evolve(d,W,mode,seed,delta,prev)
 print(mode,seed,prev.name,flush=True)
if __name__=='__main__':cohort(int(sys.argv[1]),int(sys.argv[2]))

