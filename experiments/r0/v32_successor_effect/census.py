"""Full candidate supply and first-hit audit of the already sampled histories."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import os
import sys
import hashlib
import subprocess
import csv
import json
from collections import defaultdict

here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'v32_p2'))
from build import compile_cpp,SUFFIX
out=Path(sys.argv[1]).resolve(strict=True)
assert __debug__ and hashlib.sha256((out/'v31_core.hpp').read_bytes()).hexdigest()=='53496f52de73a4321fc771169490b95d4ebbe869963890699ef47a9443cd9e70'
assert not (out/'census.csv').exists()
compile_cpp(out,here/'census.cpp','census')

def replay(j):
    pre=out/f'checked{j}'
    assert not pre.with_suffix('.counts').exists()
    subprocess.run([out/('census'+SUFFIX),str(j*16),str((j+1)*16),pre],check=True)
    return pre

with ThreadPoolExecutor(max_workers=min(20,os.cpu_count() or 1)) as pool:
    paths=list(pool.map(replay,range(48)))
for suf,name in (('.states','selected.csv'),('.windows','windows.csv'),('.parent','parents.txt')):
    b=(out/name).read_text(encoding='ascii')
    if name.endswith('.csv'):
        b=b.split('\n',1)[1]
    assert b==''.join(p.with_suffix(suf).read_text(encoding='ascii') for p in paths),name

with (out/'census.csv').open('xb') as f:
    f.write(b'h,w,before,after,total,swapped,ready,matched,first\n')
    for p in paths:
        f.write(p.with_suffix('.counts').read_bytes())
totals={}
stages=['total','swapped','ready','matched','first']
with (out/'census.csv').open() as file:
    for row in csv.DictReader(file):
        h=int(row['h'])
        bath=('EQ','DRIVE')[h//384]
        label=row['before']+'-'+row['after']
        data=totals.setdefault(bath,{}).setdefault(label,{s:defaultdict(int) for s in stages})
        values=[int(row[s]) for s in stages]
        assert values==sorted(values,reverse=True)
        for s,x in zip(stages,values):
            if x: data[s][h]+=x
for bath in totals.values():
    for label,counts in bath.items():
        bath[label]={s:dict(events=sum(sub.values()),parents=len(sub)) for s,sub in counts.items()}
    assert sum(a['first']['events'] for a in bath.values())==1536
result=dict(first_state_check=True, windows_check=True,parent_terminal_check=True,baths=totals)
(out/'census.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
print('All selection, window and parent records reproduced.')
