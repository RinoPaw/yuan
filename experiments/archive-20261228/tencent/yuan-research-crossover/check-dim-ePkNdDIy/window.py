import json, numpy as np, types
from pathlib import Path
from bench_dim_scale import run_one
src=Path('yuan_minimal_v2.py').read_text()
assert src.count('len(self.buf_x) > 48')==1
classes={}
for window in [48,96]:
    m=types.ModuleType(f"window{window}")
    exec(compile(src.replace('len(self.buf_x) > 48',f'len(self.buf_x) > {window}'),m.__name__,'exec'),vars(m))
    classes[window]=m.YuanMinimalV2
for seed in range(13000,13032):
    for w in ([48,96] if seed%2==0 else [96,48]):
        m=classes[w](64)
        o=run_one(m,64,seed)
        hits=[int(o['p'+str(i)]<0.02) for i in (1,2,3)]
        print(json.dumps(dict(seed=seed,D=64,window=w,hits=hits,all3=int(all(hits)),**o)),flush=True)
