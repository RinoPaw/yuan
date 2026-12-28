from pathlib import Path
import json,sys,hashlib
assert __debug__
p=Path(sys.argv[1])
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
s=sha(p/'context.cpp')
assert s=='c839a8116bbbac432b0a38ff9166d892243c1a2bb02f20cd7dce6858dd80344c'
x=json.loads(Path('inputs.json').read_text())
allr=[]
for k,v in x.items():
 for f,a in v.items():
    q=p/'runs'/k/f
    b=sha(q)
    allr.append(dict(key=k,file=f,bytes=q.stat().st_size,sha256=b,match=b==a))
print(json.dumps(dict(context=s,results=allr),indent=2))
assert len(allr)==18 and all(r['match'] for r in allr)
