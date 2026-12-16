from pathlib import Path
import json
from replay import scan
totals=[]
for a in range(6):
  rows=[]
  for k in range(8):
    p=Path(f'e4/a{a}_{k}.physical')
    lines=p.read_text().splitlines()
    assert len(lines)==201
    for t,line in enumerate(lines):
      h=line.split();assert int(h[0])==5000*t
      s=[int(x,16) for x in h[1][:64]];b=[int(x,16) for x in h[1][64:]]
      assert len(b)==112
      E,K,B,M,reg,*_=scan(s,b,a//2)
      zz=list(map(int,h[2:42]))
      assert zz[:11]==[E,K,B,*M,*reg]
      X=zz[11:15];C,S,W,Q,dk,birth,death,accepted,tri=zz[15:24]
      cross,rx,slots=zz[24:28],zz[28:32],zz[32:40]
      assert M==[X[0],X[1]-C,X[2]+C,C+S]
      assert W==-20*X[0]+(24 if a%2 else 6)*X[1]+(-12 if a%2 else 6)*X[2]
      assert E==W+Q and K==dk and B==birth-death
      assert [x+y for x,y in zip(cross,rx)]==[2*x for x in reg]
      assert accepted==sum(slots) and slots[6]==birth+death and slots[7]==0
      assert tri>=scan(s,b,a//2)[-1]
    rows.append(zz)
  r={'arm':a,'chains':8,'proposals':8000000,'snapshots':1608,'accepted':sum(x[22] for x in rows),'birth':sum(x[20] for x in rows),'death':sum(x[21] for x in rows),'tri_peak':max(x[23] for x in rows),'tri_chains':sum(x[23]>0 for x in rows),'net_C':sum(x[15] for x in rows),'S':sum(x[16] for x in rows),'slots':[sum(x[j] for x in rows) for j in range(32,40)]}
  totals.append(r);print(r,flush=True)
print('INDEPENDENT_SNAPSHOT_RECOUNT_PASS',sum(x['snapshots'] for x in totals))
Path('e4_totals.json').write_text(json.dumps(totals,indent=2))
