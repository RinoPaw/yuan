import collections,csv,json,gzip,statistics
from itertools import chain
stats=[]
with gzip.open("out/events.jsonl.gz","rt") as f,gzip.open("delayed/events.jsonl.gz","rt") as g,open("delayed/cases.csv") as tab:
 rows=csv.DictReader(tab)
 for i in range(512):
  unit=json.loads(next(f))
  for q in ("010","101"):
   line=json.loads(next(f))
   for _ in range(3): next(f)
   rid,seq,goals,branches,*_=json.loads(next(g))
   z=next(rows)
   assert line[2]=="light" and seq==q==line[1]==z["order"] and int(z["world"])==rid
   stream=line[8]["native"][1]+line[9]+line[12]["native"][1]+list(chain.from_iterable(seg[1] for seg in branches["native"]))
   stock=len(line[7])
   wallet=line[3]["cutoff"]//64
   marks={}
   L=B=C=0
   for p in stream:
    L+=p[3]
    C+=int(bool(p[11]))
    if p[9]:
     s=p[9][0]
     assert p[0]-marks.get(s,-100)>=33
     marks[s]=p[0]
     B+=1
    assert 3*(p[5]-stock)==p[4]-wallet+L-2*B+C
   if int(z["native"]): stats.append([L,B,C,p[5]-stock])
print(len(stats),[(min(a),statistics.median(a),max(a)) for a in zip(*stats)])
