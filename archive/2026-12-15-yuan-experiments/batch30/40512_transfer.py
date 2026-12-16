from pathlib import Path
import numpy as np,json,subprocess,os,sys,shutil
O=Path(__file__).resolve().parent;mode=int(sys.argv[1]);src=O/'40510_dynamic'/f'{mode}_native';dest=O/'40512_transfer'/str(mode);dest.mkdir(parents=True,exist_ok=True)
f=max(src.glob('state_*.bin'),key=lambda p:int(p.stem.split('_')[-1]))
a=np.memmap(f,dtype='<u4',mode='r',shape=(584,192)).T.reshape(32,3,2,584)[:,0].copy()
q=a[:,:,8:].reshape(32,2,64,9);n=32
initial=dict(state=float(np.mean((q[:,0,:,0]&1)!=(q[:,1,:,0]&1))),rules=float(np.mean((q[:,0,:,0]&510)!=(q[:,1,:,0]&510))),edges=float(np.mean(q[:,0,:,1:4]!=q[:,1,:,1:4])),rng_equal=int(np.sum(a[:,0,0]==a[:,1,0])))
# Full, state-only (both receive A structure), structure-only (common state), identical control.
x=np.repeat(a[:,None],4,axis=1);x[:,:,:,0]=a[:,0,0,None,None]
for j in range(n):
 b=x[j,1,1];v=b[8::9]&1;b[:]=a[j,0];b[8::9]=(b[8::9]&~np.uint32(1))|v
 b=x[j,2,1];b[8::9]=(b[8::9]&~np.uint32(1))|(a[j,0,8::9]&1)
 x[j,3,1]=x[j,3,0]
for name in ('evolve.exe','evolve.spv'):shutil.copy2(src/name,dest/name)
W=256;prev=dest/'input.bin';x.reshape(W,584).T.copy().tofile(prev)
env=os.environ.copy();env['PATH']=r'D:\Environment\msys64\clang64\bin;'+env['PATH']
rows=[]
for dt in (1024,7168,57344):
 r=subprocess.run([str(dest/'evolve.exe'),str(W),'1024',str(dt//1024),str(mode),'900','1600','40512','run',str(prev)],cwd=dest,env=env,capture_output=True,text=True,check=True,timeout=35)
 prev=dest/r.stdout.strip().splitlines()[-1];v=np.memmap(prev,dtype='<u4',mode='r',shape=(584,W)).T.reshape(n,4,2,584);z=v[:,:,:,8:].reshape(n,4,2,64,9)
 for j in range(n):
  for k,label in enumerate(('full','state_only','structure_only','identical')):
   u,b=z[j,k];rows.append(dict(rep=j,t=int(v[j,k,0,1])-int(a[j,0,1]),treatment=label,state=float(np.mean((u[:,0]&1)!=(b[:,0]&1))),rule=float(np.mean((u[:,0]&510)!=(b[:,0]&510))),edges=float(np.mean(u[:,1:4]!=b[:,1:4]))))
 (dest/'results.json').write_text(json.dumps(dict(source=str(f),initial=initial,rows=rows),indent=2))
print('initial',initial)
for t in sorted({r['t'] for r in rows}):
 print(t,{k:{v:round(float(np.mean([r[v] for r in rows if r['t']==t and r['treatment']==k])),5) for v in ('state','rule','edges')} for k in ('full','state_only','structure_only','identical')})

