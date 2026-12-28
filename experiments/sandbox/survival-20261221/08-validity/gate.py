"""Source 480-step diagnostic. Each arm has the same stream of encounters."""
from summary import *
from lean import Lean
import time, gzip, json,yuan as y
ref={(r['name'],int(r['seed'])):r for r in table('audit') if r['env']=='source'}
S=Study(192);out=[]
with gzip.open('gate.jsonl.gz','xt',compresslevel=2) as f:
    for i in range(83162001,83162193):
        for arm in ['Lean','noGate','originalNoGate']:
            q=y.Experiment(i)
            if arm!='originalNoGate':q.brain=Lean('lean')
            if arm!='Lean':q.skills.ready=lambda:True
            L=[]
            for _ in range(480):
                r=q.step()['row']
                L.append([r['pick'],r['net'],int(r['y'] is None)])
            f.write(json.dumps([i,arm,L],separators=(',',':'))+'\n')
            U=[v[1] for v in L]
            def survive(V):return int((np.cumsum(V)-np.arange(1,len(V)+1)*5.25+24).min()>0)
            out.append(dict(seed=i,name=arm,total=sum(U),net=sum(U[240:360]),survive=survive(U),back=survive(U[240:360])))
            ref[arm,i]=out[-1]
        if i%16==0:print(i,time.ctime(),flush=True)
export('gate',out)
D={}
for m in ['Yuan','last','Lean','noGate','originalNoGate','blind','clock']:
    D[m]=S.vector([ref[m,i] for i in range(83162001,83162193)],m,'total net survive back'.split())
for x,z in [('Lean','Yuan'),('Lean','last'),('noGate','Lean'),('originalNoGate','Yuan')]:
    for c in ['total','survive','back']:
        S.compare(x+'-'+z,D[x][c],D[z][c],c)
export('gate-means',S.desc);export('gate-effects',S.pairs)
