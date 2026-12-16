import pathlib,sys,subprocess,os,json,collections,numpy as np
O=pathlib.Path(__file__).resolve().parent;B=O.parent/'batch32'
sys.path.insert(0,str(O.parent/'batch31'));import engine
engine.O=O
env=os.environ.copy();env['PATH']=r'D:\Environment\msys64\clang64\bin;'+env['PATH']
seed=int(sys.argv[1]);src=B/'traces'/f'13_{seed}';d=O/'40527'/str(seed);d.mkdir(parents=True,exist_ok=True)
x=np.fromfile(src/'cpu.bin',dtype='<u4').reshape(584,32).T.copy();ev=np.fromfile(src/'events.bin',dtype='<u4').reshape(-1,12)
rng=np.random.default_rng(seed+40527);rows=[];states=[];blocks=[]
def dist(i,j):return min(abs(i//8-j//8),8-abs(i//8-j//8))+min(abs(i%8-j%8),8-abs(i%8-j%8))
for w in range(32):
 e=ev[(ev[:,0]==w)&(ev[:,2]==2)]
 groups=collections.Counter((min(int(i),int(a)),max(int(i),int(a)),int(t)) for _,t,k,i,a,*_ in e if a<64)
 counts=collections.Counter((i,a) for i,a,t in groups)
 ranked=sorted(counts,key=lambda p:(-counts[p],p));target=ranked[0] if ranked else None
 if target is None or counts[target]<2:continue
 choices=[p for p in ranked if p!=target and dist(*p)==dist(*target) and not set(p)&set(target)]
 if not choices:continue
 diff=lambda p:abs(counts[p]-counts[target])
 best=min(map(diff,choices));control=tuple(choices[int(rng.choice([j for j,p in enumerate(choices) if diff(p)==best]))])
 rows.append(dict(world=w,target=target,control=control,target_past=counts[target],control_past=counts[control]))
 for pair in ((64,64),target,control):states.append(x[w].copy());blocks.append(pair)
W=len(states);assert W>0
inp=d/'input.bin';np.array(states,dtype='<u4').T.copy().tofile(inp)
blk=d/'block.bin';np.array(blocks,dtype='<u4').tofile(blk)
out=d/'state.bin';log=d/'events.bin'
subprocess.run([str(O/'40527_block.exe'),str(inp),str(W),'32768','13',str(out),str(log),str(blk)],cwd=d,env=env,check=True,timeout=35)
a=np.fromfile(out,dtype='<u4').reshape(584,W).T.reshape(-1,3,584)
z=a[:,:,8:].reshape(-1,3,64,9)
e=np.fromfile(log,dtype='<u4').reshape(-1,12)
for j,row in enumerate(rows):
 for k,label in enumerate(('target','control'),1):
  u,v=z[j,0],z[j,k];pair=tuple(row[label])
  q=e[(e[:,0]==j*3+k)&(e[:,2]==2)]
  assert not any(tuple(sorted(map(int,[i,act])))==pair for _,t,kind,i,act,*_ in q)
  row[label+'_rule_diff']=float(np.mean((u[:,0]&510)!=(v[:,0]&510)))
  row[label+'_edge_diff']=float(np.mean(u[:,1:4]!=v[:,1:4]))
  outside=[i for i in range(64) if i not in pair]
  row[label+'_other_rule_diff']=float(np.mean((u[outside,0]&510)!=(v[outside,0]&510)))
 # check baseline exactly matches uninstrumented GPU from same input
base=d/'baseline.bin';np.array(states,dtype='<u4')[::3].T.copy().tofile(base)
gpu=engine.evolve(d/'gpu',len(rows),13,seed,32768,base)
assert np.array_equal(np.fromfile(gpu,dtype='<u4').reshape(584,-1).T,a[:,0])
engine.save(d/'results.json',rows)
print(seed,'worlds',len(rows),'past',np.mean([r['target_past'] for r in rows]),np.mean([r['control_past'] for r in rows]),{k:float(np.mean([r[k] for r in rows])) for k in rows[0] if k.endswith('_diff')})

