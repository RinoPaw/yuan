import pathlib,sys,subprocess,os,json,hashlib,numpy as np,shutil
O=pathlib.Path(__file__).resolve().parent;B=O.parent/'batch31'
sys.path.insert(0,str(B));import engine
engine.O=O
env=os.environ.copy();env['PATH']=r'D:\Environment\msys64\clang64\bin;'+env['PATH']
mode,seed=map(int,sys.argv[1:]);d=O/'traces'/f'{mode}_{seed}';d.mkdir(parents=True,exist_ok=True)
src=B/'cohort'/f'{mode}_{seed}'/f'state_{seed}_{mode}_128_131072.bin'
# All worlds sampled by fixed position, not selected for a discovered feature.
w=32;inp=d/'input.bin';np.memmap(src,dtype='<u4',mode='r',shape=(584,128))[:,:w].copy().tofile(inp)
out=d/'cpu.bin';log=d/'events.bin'
subprocess.run([str(O/'trace.exe'),str(inp),str(w),'32768',str(mode),str(out),str(log)],cwd=d,env=env,check=True,timeout=25)
gpu=engine.evolve(d/'gpu',w,mode,seed,32768,inp)
assert out.read_bytes()==gpu.read_bytes(),'CPU/GPU mismatch'
e=np.memmap(log,dtype='<u4',mode='r').reshape(-1,12)
z=dict(mode=mode,seed=seed,W=w,steps=32768,events=len(e),joins=int(sum(e[:,2]==0)),cuts=int(sum(e[:,2]==1)),rewrites=int(sum(e[:,2]==2)),sha=engine.sha(out),trace_sha=engine.sha(log))
a=np.fromfile(inp,dtype='<u4').reshape(584,w);b=np.fromfile(out,dtype='<u4').reshape(584,w)
assert z['joins']==int((b[2]-a[2]).sum()) and z['cuts']==int((b[3]-a[3]).sum())
assert z['rewrites']>=int((b[7]-a[7]).sum())
engine.save(d/'verified.json',z);print(z)

