import yuan as y
from collections import Counter
from multiprocessing import Pool
def build(i):
 e=y.Experiment(i)
 times=[]; gain=0
 for k in range(480):
  a=e.step()['row']
  if (v:=a['update']) and v['event'] in ['grow','prune','recall']:
   times.append((a['t'],v['event'],''.join(map(str,v['graph'][3:])),v['slot']))
  gain+=a['net']
 return i,times,gain
if __name__=='__main__':
 with Pool(5) as p: out=p.map(build,range(83162001,83162193))
 print(Counter(x[1] for s,t,_ in out for x in t))
 print(Counter(tuple(sorted(set(x[1] for x in t))) for s,t,_ in out))
 print(sum(g for i,t,g in out)/len(out))
 for s,t,g in out[:7]:print(s,round(g,1),t)
 for s,t,g in out:
  if all(k in [r[1] for r in t] for k in ['grow','prune','recall']) and any(r[0] in range(241,310) and r[1]=='recall' and r[2]=='3' for r in t):
   print('demo',s,round(g,1),t)
