from pathlib import Path
import os,time,json,subprocess,shutil,sys
import numpy as np
P=Path(__file__).resolve().parent; B=P.parent; D=1796768448.678941
sys.path.insert(0,str(B))
from observe import inspect_job
env=os.environ.copy();env['PATH']=r'D:\Environment\msys64\clang64\bin;'+env['PATH']
def save(n,z):
 q=P/(n+'.tmp');q.write_text(json.dumps(z,indent=1));q.replace(P/n)
def run(m,w,n,seed,prev):
 if time.time()>=D-5 or shutil.disk_usage(P).free<36*1024**3:raise StopIteration
 r=subprocess.run([str(P/'evolve.exe'),str(w),'1024',str(n//1024),str(m),'900','1600',str(seed),'run',str(prev) if prev else '-'],cwd=P,env=env,capture_output=True,text=True,check=True,timeout=max(1,min(90,D-time.time()-2)))
 f=P/r.stdout.strip().splitlines()[-1];a=np.memmap(f,dtype='<u4',mode='r',shape=(584,w));g=a[8::9];x=(g>>1)&15;y=(g>>5)&15
 return f,dict(constant=float((((x==0)|(x==15)).sum()+((y==0)|(y==15)).sum())/(128*w)),flips=int(a[4].sum(dtype=np.uint64)),t=int(a[1,0]))
def main():
 lock=P/'RUNNING.lock';lock.mkdir();rows=[];errors=[];save('launch.json',dict(pid=os.getpid(),deadline=D))
 try:
  branches=[]
  for source in (2,15,6,13):
   d=B/'night6'/'lineages'/str(source)/'native';f=max(d.glob('*.bin'),key=lambda p:int(p.stem.split('_')[-1]));w=f.stat().st_size//2336
   for m in (0,5,10,11,12):
    branches.append((source,m,w,f,f))
  for epoch in range(1000):
   nextb=[]
   for source,m,w,origin,prev in branches:
    try:
     # First test recovery, then change environment or remove the rewrite rule.
     regime=0 if epoch<4 else (epoch-3)%6
     mode=m+16*regime if epoch<8 or epoch%3 else 16*regime
     n=min(1048576,65536*2**min(epoch,4))
     f,z=run(mode,w,n,44000+source*32+m,prev)
     z.update(source=source,mode=m,actual_mode=mode,epoch=epoch,path=str(f))
     z['function']=inspect_job(([str(prev),str(f)],w,0,min(w,32)))['counts']
     rows.append(z);save('progress.json',dict(rows=rows,errors=errors));nextb.append((source,m,w,origin,f))
    except StopIteration:raise
    except Exception as e:errors.append(repr(e));save('progress.json',dict(rows=rows,errors=errors))
   branches=nextb
   if not branches:break
 except StopIteration:pass
 finally:save('status.json',dict(rows=len(rows),errors=errors,ended=time.time()));lock.rmdir()
if __name__=='__main__':main()

