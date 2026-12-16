import pathlib,json,hashlib
p=pathlib.Path.home()/'yuan-foundations'/'batch22'
for n in ('conservative','internal','resume'):
 f=p/n/'results.json';rows=json.loads(f.read_text())
 for mode in sorted(set(r['mode'] for r in rows)):
  z=[{k:v for k,v in r.items() if k!='final_types'} for r in rows if r['mode']==mode]
  dest=p/f'{n}_{mode}_summary.json';dest.write_text(json.dumps(z,separators=(',',':')))
  print(dest.name,len(z),dest.stat().st_size)
 print(f.relative_to(p),hashlib.sha256(f.read_bytes()).hexdigest())
for n in ('internal/27002_local_0.25/state.json','resume/exact/state.json'):
 f=p/n;print(n,hashlib.sha256(f.read_bytes()).hexdigest())
