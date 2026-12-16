from pathlib import Path
from collections import Counter,defaultdict
import hashlib,json,re,zipfile,os,tarfile,io,concurrent.futures
r=Path("C:/Users/rino/Documents/Codex/2026-12-09/neng/work/yuan-read-f7b5535")
w=r.parent
out=w.parent/'outputs'
zs=sorted(out.glob('*.zip'))
sha=lambda b:hashlib.sha256(b).hexdigest()
base=Path("C:/Users/rino/Documents/Codex/2026-12-09/neng/work/yuan-read-f7b5535/docs/research/r0-pc-20261212")
def ensure(p):
 q=p.resolve()
 assert q.drive=='C:' and not q.as_posix().lower().startswith('c:/c/') and (q==base or base in q.parents) and base.resolve()==base
 q.mkdir(exist_ok=True,parents=True)
assert not base.exists()
ensure(base)
groups=['9d1','autonomy','contact','direction','mobile','organization','lineage']
def files():
 for k,p in zip(groups,zs,strict=True):
  with zipfile.ZipFile(p) as z:
   for name in z.namelist():yield k,name,z.read(name)
 for p in out.iterdir():
  if p.name.startswith(('yuan-reread','yuan-r0-plan')):yield 'review',p.name,p.read_bytes()
 for f in sorted(w.iterdir()):
  if f.is_dir() and (f.name.startswith(('probe_','yuan_probe_','yuan_gpu_final','yuan_gpu_results','yuan_9d1_holdout_results','yuan_lineage_single','yuan_lineage_smoke'))):
   for p in f.rglob('*'):
    if p.is_file() and p.suffix!='.pyc':yield ('lineage-extra' if 'lineage' in f.name else '9d1-extra' if 'holdout' in f.name else 'signals'),p.relative_to(w).as_posix(),p.read_bytes()
  if f.is_file() and f.name.startswith(('yuan_gpu_','yuan_probe_','yuan_9d1_probe_')) and f.suffix in ('.py','.txt'):yield 'signals',f.name,f.read_bytes()
def extra():
 for f in [*sorted(w.glob('orgstage_e_*.csv')),w/'yuan_direction_12612999_1.csv']:
  yield 'preliminary',f.name,f.read_bytes()
def put(p,b):
 ensure(p.parent)
 assert not p.exists()
 p.write_bytes(b)
def fmt(x):return (json.dumps(x,ensure_ascii=False,indent=1,sort_keys=True)+'\n').encode()
def compress(k,j,items):
 name=f'data/{k}-{j:02}.tar.xz'
 with tarfile.open(base/name,'x:xz',preset=3,format=tarfile.USTAR_FORMAT) as t:
  for n,b in items:
   info=tarfile.TarInfo(n);info.size=len(b)
   t.addfile(info,io.BytesIO(b))
 return name,sha((base/name).read_bytes())
ensure(base/'data')
data={};raw={};records={};oldhashes={};size=Counter();index=Counter();buff=defaultdict(list)
srcinfo={k:{'name':p.name,'sha256':sha(p.read_bytes())} for k,p in zip(groups,zs)}
for k,p in zip(groups,zs):
 with zipfile.ZipFile(p) as z:
  if 'SHA256SUMS.txt' in z.namelist():
   for line in z.read('SHA256SUMS.txt').decode('utf-8-sig').splitlines():
    if not line.strip():continue
    h,n=line.split(maxsplit=1)
    assert sha(z.read(n.lstrip('*')))==h.lower(),n
  for n in z.namelist():
   if (out/n).is_file():assert (out/n).read_bytes()==z.read(n)
print('source checksums OK',flush=True)
executor=concurrent.futures.ThreadPoolExecutor(max_workers=8)
jobs=[]
def flush(k):
 if buff[k]:
  jobs.append(executor.submit(compress,k,index[k],buff[k]))
  index[k]+=1;buff[k]=[];size[k]=0
from itertools import chain
for k,n,b in chain(files(),extra()):
 path=k+'/'+n
 assert path not in records and '..' not in path and '\\' not in path and ':' not in path
 if n=='SHA256SUMS.txt':
  b=b.decode('utf-8-sig')
  for a,c in oldhashes.items():b=b.replace(a,c)
  b=b.encode()
 if b'C:/Users/' in b:
  orig=sha(b)
  b=b.replace(b'C:/Users/rino/Documents/Codex/2026-12-09/neng/work/',b'D:/Research/')
  assert b'C:/Users/' not in b,n
  oldhashes[orig]=sha(b)
 rec={'sha256':sha(b),'bytes':len(b)}
 records[path]=rec
 if k=='mobile' and n.startswith('contact_'):
  dep='contact/'+n;assert records[dep]['sha256']==rec['sha256']
  rec['from']=dep
 elif k=='lineage-extra' and 'lineage/results/'+Path(n).name in records and records['lineage/results/'+Path(n).name]['sha256']==rec['sha256']:
  rec['from']='lineage/results/'+Path(n).name
 elif n.endswith(('.npz','.bin','.check')) or n.endswith('.csv') and (len(b)>600000 or re.search(r'[0-9]{7}',n) or 'orgstage_h_block' in n):
  if size[k]+len(b)>65000000:flush(k)
  rec['from']=f'data/{k}-{index[k]:02}.tar.xz'
  buff[k].append((path,b));size[k]+=len(b)
 else:put(base/path,b)
for k in buff:flush(k)
print('records',len(records),'jobs',len(jobs),'modified',len(oldhashes),flush=True)
for j in concurrent.futures.as_completed(jobs):
 n,h=j.result();raw[n]=h;print(n,(base/n).stat().st_size,flush=True)
executor.shutdown()
put(base/'MANIFEST.json',fmt({'files':records,'archives':raw,'source_packages':srcinfo,'readme_path_edits':oldhashes}))
print('done',sum((base/n).stat().st_size for n in raw),flush=True)

