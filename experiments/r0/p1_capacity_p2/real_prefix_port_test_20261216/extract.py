import hashlib,sys,zipfile
from pathlib import Path
import replay as r
p=Path(sys.argv[1])
assert hashlib.sha256(p.read_bytes()).hexdigest()=="d08c1a0fcdf38376e465a771f19807c041ae61e49d67526c4ad3e3a649cca251"
with zipfile.ZipFile(p) as z:
 trace=z.read("traced.trace")
 snaps={int(x.split()[0]):x.split()[1] for x in z.read("traced.physical").decode().splitlines()}
def pack(s,b):return "".join(format(x,"x") for x in s+b)
s=[0]*64;b=[0]*len(r.edge);last=0;found=[]
for raw in trace.splitlines():
 tick,*k=map(int,raw.split()); assert tick>last
 for check in range((last//5000+1)*5000,tick,5000): assert snaps[check]==pack(s,b)
 y,c,car=r.transition(s,b,k,0)
 if tick in (170094,172356):
  print(tick,*k,pack(s,b),pack(y,c));found.append(tick)
 s,b=y,c;last=tick
 if tick in snaps:assert snaps[tick]==pack(s,b)
 if tick==172356:break
assert found==[170094,172356]
