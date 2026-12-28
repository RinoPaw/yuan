import json,subprocess,itertools,csv
from pathlib import Path
from collections import Counter
assert __debug__
def read(n):return json.loads(Path(n+'.json').read_text())
def pack(v):return sum(x<<(3*i) for i,x in enumerate(v))
lines=[];meta={};base=read('result')
for key,h in base.items():
  k,who=key.rsplit('_',1);a=int(who);L=int(k[:2]);mode=2 if k[-1]=='S' else 3
  A=h['A'];P=h['P'];B=h['arms']['original']['written'];c=h['c']
  ex=next(m for m in read('audit')[k]['hits'] if m['actor']==a)
  tp=next(m for m in read('toolchain')[k] if m[0]==a)[4]
  def write(V):
    if mode==2:return [A[V[i]] if c else V[A[i]] for i in range(8)]
    return [A[V[A.index(i)]] for i in range(8)]
  def imm(V):return [v%4 for v in V[:5]]
  assert write(P)==B
  jobs={'orig':P,'self':A}
  for i,j in itertools.combinations(range(8),2):
    V=P.copy();V[i],V[j]=V[j],V[i]
    if imm(V)==imm(P):jobs[str(i)+str(j)]=V
  assert len(jobs)==2+sum(h['counts']['2'])
  lines.append(' '.join(map(str,[L,mode,a,h['p'],h['b'],*ex['sites'],ex['kind'],tp,h['t'],h['u'],pack(A),pack(P),pack(B),c,len(jobs)])))
  for name,V in jobs.items():
    I=write(V);lines.append(f'{name} {pack(V)} {pack(I)}')
    meta[key,name]=dict(key=key,swap=name,P=pack(V),B=pack(I),flip=int(I[0]%4!=B[0]%4),recipe=int(imm(I)[1:]!=imm(B)[1:]))
s='\n'.join(lines)+'\n';Path('mediation.txt').write_text(s)
out=subprocess.run(['./mediate'],input=s,text=True,stdout=subprocess.PIPE,check=True).stdout
rows=[];cols=['at','space','active','free','builds','same_k','B_source','at_B']
for line in out.splitlines():
 L,mode,a,tag,diff,ok,*vals=line.split();key=L+'_'+{'2':'S','3':'J'}[mode]+'_'+a
 r=meta[key,tag].copy();r.update(before_delta=int(diff),exposed=int(ok))
 assert len(vals)==8*(2+int(ok))
 for j,role in enumerate(['read','write','rescue']):
    for c,col in enumerate(cols):
        r[role+'_'+col]=int(vals[8*j+c]) if 8*j+c<len(vals) else None
 if tag=='orig':assert r['before_delta']==0 and r['exposed']==1 and r['write_at_B']==r['rescue_at_B']==r['read_at_B']==1
 for tag0,o in base[key]['arms'].items():
    if not o['read'] or pack(o['read'])!=r['P']:continue
    assert [r['read_'+col] for col in cols[:-1]]==[o['out'][q] for q in ['at','empty','stock','free','total','same_k','from_B']]
 rows.append(r)
assert len(rows)==len(meta)
with open('mediation.csv','w',newline='') as fp:
 w=csv.DictWriter(fp,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
for key in base:
 v=[r for r in rows if r['key']==key];print(key,'(flip, pre differences, exposure, read, write, rescue)',Counter((r['flip'],r['before_delta'],r['exposed'],r['read_at'],r['write_at'],r['rescue_at']) for r in v if r['swap'].isdigit()),'self',[(r['read_at'],r['write_at'],r['rescue_at']) for r in v if r['swap']=='self'])
