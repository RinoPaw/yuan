import json
from pathlib import Path
j=json.loads(Path('scan.json').read_text())
for k,r in j.items():
 for h in r['cases']:
    a,x,y,z=h['identity'];e1,e2=h['links'];N=int(k[:2]);m={'S':2,'C':1,'J':3}[k[-1]]
    jobs=[('original',[])]
    def one(e):return [e['activation'],e['src'],e['actsite'],e['k']]
    jobs.extend([('cut1',[one(e1)]),('cut2',[one(e2)])])
    for i,t in enumerate(h['controls']):
        if t!=None:
            n,s,d,c,b=h['control_data'][i]
            jobs.append((['other1','site1','other2','site2'][i],[[t,b,d,c]]))
    print(k,N,m,a[0],a[3],x[1],y[1],y[3],y[6],z[1],z[3],z[6],h['end'],len(jobs))
    for name,rr in jobs:print(name,len(rr),*(v for line in rr for v in line))
