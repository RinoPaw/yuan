from pathlib import Path
import numpy as np,json
from importlib import import_module
m=import_module('40506_scc');B=m.B;O=m.O
def main():
 rows=[]
 for d in sorted(B.iterdir(),key=lambda p:int(p.name)):
  w=(d/'initial.bin').stat().st_size//2336
  files=sorted((d/'native').glob('*.bin'),key=lambda p:int(p.stem.split('_')[-1]))
  # Nine evenly ranked checkpoints including initial and last; not continuous tracing.
  sel=[d/'initial.bin']+[files[i] for i in np.linspace(0,len(files)-1,8,dtype=int)]
  zs=[m.read(p,w) for p in sel]
  for i in range(w):
   cs=[m.components(m.graph(z[i])) for z in zs]
   present=[set(c) for c in cs]
   allm=set.union(*present)
   tracks=[sum(v in a for a in present) for v in allm]
   same=set.intersection(*present)
   end=present[-1]
   recurrent=sum(v in present[0] and any(v not in a for a in present[1:-1]) for v in end)
   rows.append(dict(lineage=int(d.name),world=i,unique_scc=len(allm),all9=len(same),end_scc=len(end),end_recurrent=recurrent,max_observations=max(tracks,default=0),checkpoint_count=9))
 (O/'40507_scc_tracks.json').write_text(json.dumps(rows,indent=2))
 print(json.dumps(dict(worlds=len(rows),all9=sum(r['all9'] for r in rows),worlds_all9=sum(r['all9']>0 for r in rows),end_scc=sum(r['end_scc'] for r in rows),end_recurrent=sum(r['end_recurrent'] for r in rows),unique_scc=sum(r['unique_scc'] for r in rows))))
if __name__=='__main__':main()

