"""Replay the original ABAC engine, including every graph choice. Run in a new directory."""
import json, csv
import numpy as np
import yuan
from multiprocessing import Pool
from pathlib import Path
from collections import Counter

DEMO=83162009  # selected to illustrate grow/grow/prune/recall, before the network rerun
def single(seed):
    out=[]
    for name in ['yuan','full','nomem','noedit','allnomem']:
        if seed<83200000 and name!='yuan':continue
        e=yuan.Experiment(seed)
        e.brain=yuan.Learner(grow=name!='noedit',rich=name in ('full','allnomem'),memory=name not in ('nomem','allnomem'))
        p=[];sz=[];active=[];cnt=Counter();demo=[]; edits=[];mx=0
        for k in range(480):
            row=e.step()['row']
            p.append(row['net'])
            b=e.brain
            sz.append(len(b.model.weights)+sum(len(m.weights) for _,m in b.bank))
            active.append(len(row['graph']))
            ev=row['update']
            if ev:
                cnt[ev['event']]+=1
                if ev['event'] in ('grow','prune','recall'):
                    edits.append([k+1,ev['event'],ev['slot'],row['graph'],ev['graph']])
            if seed==DEMO:
                demo.append(dict(t=k+1,chosen=row['pick'],net=row['net'],pre=row['graph'],post=list(b.model.graph),w=list(b.model.weights),bank=[n for n,w in b.bank],update=ev))
        if seed==DEMO:Path('trace.json').write_text(json.dumps(demo,ensure_ascii=False,indent=1))
        out.append([seed,name,sum(p),*[sum(p[a:a+120]) for a in range(0,480,120)],cnt['grow'],cnt['prune'],cnt['recall'],np.mean(active),np.mean(sz),max(sz),json.dumps(edits,separators=(',',':'))])
    return out

if __name__=='__main__':
    with Pool(5) as pool:
        vals=pool.map(single,[*range(83162001,83162193),*range(83241001,83241193)])
    rows=sum(vals,[])
    with open('struct.csv','w') as f:
        writer=csv.writer(f);writer.writerow('seed,method,net,A1,B,A2,C,grow,prune,recall,mean_active,mean_keep,peak_keep,events'.split(','));writer.writerows(rows)
    for group in [False,True]:
        for name in ['yuan','full','nomem','noedit','allnomem']:
            a=np.array([r[2:-1] for r in rows if (r[0]>83200000)==group and r[1]==name])
            if len(a):print(group,name,a.mean(0).round(3), 'all events',np.sum((a[:,5:8]>0).all(1)), 'peak',a[:,-1].max())
