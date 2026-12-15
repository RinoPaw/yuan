import sys,json,time,re
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent))
from observe import functions
deadline=1796768448.678941
out=[]
for mode,epoch,ids in [(0,7,None),(10,6,[28,49,15]),(7,6,None),(6,5,[16])]:
 d=root.parent/'night6'/'lineages'/str(mode)
 z=json.loads((d/f'epoch_{epoch:02d}.json').read_text())
 ids=ids or [c['world'] for c in z['candidates'] if c['retained']]
 w=len(json.loads((d/'lineage.json').read_text())['worlds'])
 if not ids:continue
 def read(p,i):
  a=np.memmap(p,dtype='<u4',mode='r',shape=(584,w))
  return functions(np.array(a[8:,i]).reshape(64,9))[0]
 paths=sorted((d/'native').glob('state_*.bin'),key=lambda p:int(p.stem.split('_')[-1]))
 end=49152+sum([262144,1048576,4194304,8388608,16777216,33554432,67108864,134217728][:epoch+1])
 paths=[p for p in paths if int(p.stem.split('_')[-1])<=end and p.with_suffix('.json').exists()]
 if not paths:continue
 for i in ids:
  if time.time()>=deadline-5:break
  orig=read(d/'initial.bin',i);last=read(paths[-1],i);common=orig.keys()&last.keys()
  for sig in common:
   hist=[int(sig in read(p,i)) for p in paths]
   out.append(dict(mode=mode,world=i,epoch=epoch,signature=repr(sig),samples=len(hist),present=sum(hist),absent=len(hist)-sum(hist),history=hist,times=[int(p.stem.split('_')[-1]) for p in paths]))
  (root/'continuity_result.json').write_text(json.dumps(out,indent=1))
print(json.dumps(out))
