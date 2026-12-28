import numpy as np,csv,sys
from pathlib import Path
from inputs import TAGS,CASES
def load(file):
 with (src/file).open() as f:return list(csv.DictReader(f))
def write(file,rows):
 with (out/file).open('x',newline='') as f:
  w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
def paired(x,sgn):
 n=len(x);assert n in (48,256)
 hw=x.std(ddof=1)/np.sqrt(n)*(2.011741 if n==48 else 1.969311)
 return dict(n=n,mean=x.mean(),lo=x.mean()-hw,hi=x.mean()+hw,w=(sgn*x>1e-10).sum(),tie=(abs(x)<=1e-10).sum(),l=(sgn*x< -1.e-10).sum())
def compare(task,rows,groups,metrics,show,sgn):
 lookup={(v['kind'],v['method'],int(v['seed'])):v for v in rows}
 assert len(lookup)==len(rows)
 roots=sorted(set(s for k,m,s in lookup));methods=list(dict.fromkeys(v['method'] for v in rows))
 for g,tags in groups.items():
  for k in metrics:
   val={m:np.array([[float(lookup[tag,m,r][k]) for tag in tags] for r in roots]).mean(1) for m in methods}
   if (g,k) in show:print(task,g,k,' | '.join(m+' %.6f'%v.mean() for m,v in val.items()))
   for m,v in val.items():
    sums.append(dict(task=task,group=g,metric=k,method=m,value=v.mean()))
    if m!='learn':
     a=paired(val['learn']-v,sgn)
     deltas.append(dict(task=task,group=g,metric=k,ref=m,**a))
     if show.get((g,k))==1 and m in ('base','last','joint','shared','shuffle','five','shelf','old','clear_rules','clear_examples','clear_both','quad'):
      print(' vs',m,'%.6f [%.6f,%.6f] %d/%d/%d'%(a['mean'],a['lo'],a['hi'],a['w'],a['tie'],a['l']))
def by_kind(K):return {k:[k] for k in K}
if __name__=='__main__':
 src=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(mode=0o700)
 sums=[];deltas=[];part=[];data=load('passive.csv')
 for h in (12,24,48,108):
  D=[r for r in data if int(r['h'])==h]
  compare('11B-'+str(h),D,dict(by_kind(TAGS),all=TAGS,local=TAGS[-2:]),['mse'],{('local','mse'):1,('all','mse'):2} if h==24 else {},-1)
  local=[r for r in D if r['kind'] in TAGS[-2:]]
  a=np.array([float(r['axis_gap']) for r in local if r['method']=='learn']).reshape(48,2).mean(1)
  print('axis',h,paired(a,1))
  for m in sorted(set(r['method'] for r in D)):
   row=dict(method=m,h=h)
   for key,items in [('wrong',D),('changed',local),('kept',local)]:
    loss=sum(float(r[key+'_sum']) for r in items if r['method']==m)
    n=sum(int(r[key+'_n']) for r in items if r['method']==m)
    row[key+'_n']=n;row[key+'_mse']=loss/n
   part.append(row)
 compare('11C',load('mine.csv'),dict(by_kind(CASES),all=CASES),['net','first24','first48','survive','disagreement','sealed','fail'],{('all','net'):1,('all','survive'):2},1)
 compare('17C',load('fruit.csv'),by_kind(['roll','common']),['meal','go_rate','n_go','n_disagree','first48','last48'],{('roll','meal'):1,('common','meal'):2,('roll','go_rate'):2},1)
 write('means.csv',sums);write('deltas.csv',deltas);write('subsets.csv',part)
