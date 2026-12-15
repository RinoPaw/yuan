from pathlib import Path
import subprocess,os,time,json,shutil
import numpy as np
P=Path(__file__).resolve().parent; B=P.parent; deadline=1796768448.678941
env=os.environ.copy();env['PATH']=r'D:\Environment\msys64\clang64\bin;'+env['PATH']
def save(name,x):
 p=P/name;q=p.with_suffix('.tmp');q.write_text(json.dumps(x,indent=1));q.replace(p)
def run(m,w,steps,seed,prev=None):
 if time.time()>=deadline or shutil.disk_usage(P).free<36*1024**3:raise StopIteration()
 r=subprocess.run([str(P/'evolve.exe'),str(w),'1024',str(steps//1024),str(m),'900','1600',str(seed),'run',str(prev) if prev else '-'],cwd=P,env=env,capture_output=True,text=True,check=True,timeout=max(1,min(120,deadline-time.time())))
 f=P/r.stdout.strip().splitlines()[-1];a=np.memmap(f,dtype='<u4',mode='r',shape=(584,w));g=a[8::9];rules=(g>>1)&255
 # Count locally input-sensitive truth tables, not merely nonconstant outputs.
 x=rules&15;y=rules>>4
 sensitive=lambda z: ((z^(z>>1))&5)!=0
 sens=lambda z: sensitive(z)&(((z^(z>>2))&3)!=0)
 return f,dict(mode=m,steps=int(a[1,0]),sensitive=float((sens(x).sum()+sens(y).sum())/(128*w)),constant=float(((x==0)|(x==15)).sum()+((y==0)|(y==15)).sum())/(128*w),flips=int(a[4].sum(dtype=np.uint64)))
def main():
 rows=[];errors=[];lock=P/'RUNNING.lock';lock.mkdir()
 save('launch.json',dict(pid=os.getpid(),deadline=deadline))
 try:
  # Compare the same historical collapsed worlds under reversible local
  # rule-bit permutations and activity-conditioned permutations.
  for source in (2,15,6,13):
   d=B/'night6'/'lineages'/str(source);f=max((d/'native').glob('*.bin'),key=lambda p:int(p.stem.split('_')[-1]));w=f.stat().st_size//2336
   for mode in (0,1,2,3,4):
    try:
     p=f
     for k in range(8):
      p,z=run(mode,w,262144,41000+source,p);z.update(source=source,epoch=k,path=str(p));rows.append(z);save('progress.json',dict(rows=rows,errors=errors))
    except StopIteration:raise
    except Exception as e:errors.append(repr(e))
  # New worlds with combined mechanisms, varying environment and mutation kinetics.
  i=0
  while time.time()<deadline and i<6:
   for mode in (0,1,2,3,4):
    try:
     p,z=run(mode+16*(i%6),512,131072,42000+i);rows.append(z);save('progress.json',dict(rows=rows,errors=errors))
    except StopIteration:raise
    except Exception as e:errors.append(repr(e))
   i+=1
 except StopIteration:pass
 finally:save('status.json',dict(rows=len(rows),errors=errors,ended=time.time()));lock.rmdir()
if __name__=='__main__':main()


