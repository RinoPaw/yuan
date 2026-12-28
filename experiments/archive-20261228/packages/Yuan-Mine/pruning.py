"""Additional diagnostic, same ABAC group seeds. Recalling old graphs remains available."""
import yuan as y
import csv, numpy as np
from multiprocessing import Pool
edits=y.edits
def keep_additions(g):
    for name,graph in edits(g):
        if name!='prune':yield name,graph
def run(seed):
    out=[]
    for opt in ['no_prune','oracle5']:
        y.edits=keep_additions if opt=='no_prune' else edits
        e=y.Experiment(seed)
        if opt=='oracle5':
            e.brain=y.Learner(grow=False)
            e.brain.model=y.Model((0,1,2,3,4),(0.,)*5)
        r=np.array([e.step()['row']['net'] for i in range(480)])
        out.append([seed,opt,r.sum(),*r.reshape(4,120).sum(1)])
    return out
if __name__=='__main__':
    with Pool(4) as p:rows=sum(p.map(run,range(83250001,83250193)),[])
    with open('network-ablations.csv','w') as f:
        w=csv.writer(f);w.writerow(['seed','method','net','A1','B','A2','C']);w.writerows(rows)
