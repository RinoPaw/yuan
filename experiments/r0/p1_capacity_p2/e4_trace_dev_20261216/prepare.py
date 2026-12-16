"""Generate a trace-only variant and an observer-optional independent replay from fixed Git sources."""
from pathlib import Path
from sys import argv
d=Path(argv[1])
p=d/"native_l8_run.cpp"
s=p.read_text()
steps='if(steps==100000){tr.open(pre+".trace");assert(tr);}'
arg='if(argc!=8||string(argv[1])!="--engineering-approved")'
assert s.count(steps)==s.count(arg)==1
s=s.replace(arg,'if(argc!=8||(string(argv[1])!="--engineering-approved"&&string(argv[1])!="--engineering-trace"))')
s=s.replace(steps,'if(steps==100000||string(argv[1])=="--engineering-trace"){tr.open(pre+".trace");assert(tr);}')
s=s.replace(' if(on){of<<ob.ticks',' if(tr.is_open()){tr.close();assert(tr);}\n if(on){of<<ob.ticks',1)
(d/"trace_variant.cpp").write_text(s)
r=(d/"replay.py").read_text()
old="exp=list(map(int,Path(pre+'.observer').read_text().split()))"
assert r.count(old)==1 and r.count("assert exp==")==1
r=r.replace(old,"observer=Path(pre+'.observer');exp=list(map(int,observer.read_text().split())) if observer.is_file() else None")
r=r.replace("assert exp==","if exp is not None: assert exp==")
r=r.replace("last=0;pos=0","last=0;pos=0;hh=1469598103934665603")
r=r.replace("slots[a]+=1;accepted+=1;", "for val in (tick,a,i,o,u,*y,*c):\n                hh=((hh^(val&255))*1099511628211)&((1<<64)-1)\n                for shift in (8,16,24,32,40,48,56): hh=((hh^((val>>shift)&255))*1099511628211)&((1<<64)-1)\n            slots[a]+=1;accepted+=1;")
r=r.replace("assert line[1]==pack","assert line[1]==pack and int(line[42])==hh")
(d/"replay_trace.py").write_text(r)
