import pathlib,re,collections,hashlib,json,random
P=pathlib.Path.home()/'yuan-foundations'
def hid(x):return hashlib.blake2b(x,digest_size=12).hexdigest()
def events(p):
 t=-1;ab=[];state=0
 with p.open('rb') as f:
  for l in f:
   l=l.rstrip(b'\r\n')
   if l.startswith(b'coll ') and b' between' in l:
    try:t=int(l.split()[1]);ab=[];state=1
    except ValueError:state=0
   elif l.startswith((b'EVENT: ',b'MISS: ')):
    try:t=int(l.split()[1]);ab=[];state=2
    except ValueError:state=0
   elif state==1 and l.startswith(b'LAMBDA: '):
    if len(ab)<2:ab.append(hid(l[8:]))
    else:yield t,*ab,hid(l[8:]);state=0
   elif state==1 and l==b'ELASTIC':state=0
   elif state==2 and l.startswith((b'OP1: ',b'OP2: ')):ab.append(hid(l[5:]))
   elif state==2 and l.startswith(b'ADD: ') and len(ab)==2:
    yield t,*ab,hid(l[5:]);state=0
def calc(p):
 win=collections.defaultdict(list);seen=set();last={};reuse=0;n=0
 for t,a,b,c in events(p):
  n+=1;reuse+=int(a in seen or b in seen);seen.add(c)
  if c not in (a,b):win[t//500].append((a,b,c))
 def core(e):
  # Iterative elimination: each retained product has at least one reaction
  # with both operands also produced by retained reactions.
  z={c for a,b,c in e}
  while True:
   q={c for a,b,c in e if a in z and b in z}
   if q==z:return q
   z=q
 out=[];prev=set();prevcore=set()
 for k,e in sorted(win.items()):
  c=core(e);r=set(e);rng=random.Random(k+40521);products=[x[2] for x in e];rng.shuffle(products)
  null=core([(a,b,q) for (a,b,_),q in zip(e,products)])
  out.append(dict(window=k,events=len(e),repeat=len(r&prev),core=len(c),core_retained=len(c&prevcore),null_core=len(null)))
  prev=r;prevcore=c
 return dict(path=str(p.relative_to(P)),events=n,operand_reuse=reuse,windows=out)
if __name__=='__main__':
 import sys
 b=sys.argv[1];files=sorted((P/b).rglob('events.log'));rows=[calc(p) for p in files];pathlib.Path(b+'.json').write_text(json.dumps(rows))
 w=[x for r in rows for x in r['windows']]
 print(b,len(files),sum(r['events'] for r in rows),len(w),sum(x['core'] for x in w),sum(x['null_core'] for x in w),sum(x['core_retained'] for x in w),sum(x['repeat'] for x in w))
