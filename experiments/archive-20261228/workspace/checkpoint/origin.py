from pathlib import Path
import csv,json,struct,subprocess,itertools
from collections import Counter,defaultdict
assert __debug__
def records(f,n):return enumerate(struct.iter_unpack('<'+str(n)+'Q',Path('raw/runs/64_J/'+f+'.bin').read_bytes()),1)
def perm(n):return tuple(map(int,format(n,'08o')[::-1]))
def pack(v):return int(''.join(map(str,v))[::-1],8)
def cycles(a):
 pool=set(range(8));c=[]
 while pool:
    n=0;i=min(pool)
    while i in pool:pool.remove(i);n+=1;i=a[i]
    c.append(n)
 return tuple(sorted(c))
def F(v):return tuple(i%4 for i in v[:5])
a=28215;p=31820;b=32384;q=27030
ids=[a,p,b,q,34735,35052,36656]
life=list(records('lineage',8))
born={r[2]:r for _,r in life if r[1]!=2};until={r[2]:r[0] for _,r in life if r[1]==2}
A,P,B,Q=[perm(born[i][-1]) for i in [a,p,b,q]]
tp,t,u=(born[i][0] for i in [p,b,36656])
def C(v):return tuple(A[v[A.index(i)]] for i in range(8))
assert C(Q)==P and C(P)==B==Q and tuple(A[i] for i in A)==tuple(range(8))
assert until[q]<t<until[p]<u<until[a] and born[p][4:6]==(a,q) and born[b][4:6]==(a,p)
assert all(born[i][4:6]==(a,b) and perm(born[i][-1])==P and until[p]<born[i][0]<u for i in (34735,35052))
def resident(when):
 tab=defaultdict(list)
 for i,v in born.items():
    if v[0]<when<until.get(i,2**63):tab[perm(v[-1])].append(i)
 return tab
first=resident(tp);second=resident(t)
lines={f:[[n,*r] for n,r in records(f,w) if (r[2] in ids if f=='lineage' else (r[6] in [p,b,34735,35052,36656] if f=='flux' else n in (427334,435589,436424)))] for f,w in [('lineage',8),('flux',10),('events',8)]}
meta={};jobs=[]
for V in itertools.permutations(range(8)):
 if F(V)!=F(P):continue
 I=C(V)
 assert C(I)==V
 tag=str(pack(V))
 meta[tag]=dict(P=tag,prior=str(pack(I)),dist=sum(i!=j for i,j in zip(P,V)),flip=I[0]%4!=B[0]%4,keep_B_recipe=F(I)[1:]==F(B)[1:],same_cycle=cycles(V)==cycles(Q),alt_Q_live=' '.join(map(str,first.get(I,[]))),alt_P_live=' '.join(map(str,second.get(V,[]))))
 jobs.append(f'{tag} {pack(V)} {pack(I)}')
h=json.loads(Path('result.json').read_text())['64_J_28215']
top=f'64 3 {a} {p} {b} 2767 2766 2703 2768 6 {tp} {t} {u} {pack(A)} {pack(P)} {pack(B)} {h["c"]} {len(jobs)}'
out=subprocess.run(['./mediate'],input='\n'.join([top]+jobs)+'\n',text=True,stdout=subprocess.PIPE,check=True).stdout
rows=[]
for row in out.splitlines():
 L,mode,aa,tag,diff,ok,*vals=row.split();r=meta[tag];v=list(map(int,vals))
 assert int(aa)==a and len(v)==16+8*int(ok)
 r.update(before_delta=int(diff),exposed=int(ok),read_at=v[0],write_at=v[8],rescue_at=v[16] if int(ok) else None,read_tot=v[4],write_tot=v[12],rescue_tot=v[20] if int(ok) else None,write_from_B=v[15],rescue_from_B=v[23] if int(ok) else None)
 rows.append(r)
assert len(rows)==len(meta)==96
with open('origin.csv','w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
Path('origin-events.json').write_text(json.dumps(lines,indent=1)+'\n')
print('Q / P / A',Q,P,A,'cycles',cycles(Q))
for cond in ['all','same_cycle','alt_Q_live','alt_P_live','keep_B_recipe']:
 v=[r for r in rows if cond=='all' or r[cond]]
 print(cond,len(v),Counter((r['flip'],r['before_delta'],r['read_at'],r['write_at'],r['rescue_at']) for r in v))
