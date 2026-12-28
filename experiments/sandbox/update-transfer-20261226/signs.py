"""Diagnostic after first results. Observed last sign versus next misses, no learner."""
from analyse import *
import analyse
def check():
 kb,B=parse('new')
 rows=[];summ=[]
 for name,i,j in [('HS',2,4),('LP',5,7)]:
  for (s,k),block in zip(kb,B):
   start=int(k=='delay')*12
   h=clip(block[:,i]);v=clip(block[:,j]);y=block[:,0];o=block[:,1]
   wrong=(h*y<0)&(v*y<0)
   flag=(h*o<0)&(v*o<0)
   err=(np.clip(y,np.minimum(h,v),np.maximum(h,v))-y)**2
   t=np.arange(start,start+24); past=(t>0)&flag[t-1]
   # First step omitted only for the lag association table, equally for all cases.
   idx=t[1:];a=flag[idx-1];b=wrong[idx]
   rows.append(dict(pair=name,root=s,kind=k,count=24,wrong=int(wrong[t].sum()),all_sse=err[t].sum(),
     opp_sse=err[t][wrong[t]].sum(),first_sse=err[t[0]],first_opp_sse=err[t[0]]*wrong[t[0]],
     prev_sse=err[t][past].sum(),later_prev_sse=err[idx][a].sum(),later_opp_sse=err[idx][b].sum(),
     later_prev_opp_sse=err[idx][a&b].sum(),later=23,flag=a.sum(),tp=(a&b).sum(),miss=(~a&b).sum(),
     fp=(a&~b).sum(),tn=(~a&~b).sum(),noisy_match=(flag[t]&wrong[t]).sum(),noisy_total=flag[t].sum()))
  for group in TAGS+['all']:
   subset=[r for r in rows if r['pair']==name and (r['kind']==group or group=='all')]
   d={k:sum(r[k] for r in subset) for k in list(subset[0])[3:]}
   summ.append(dict(pair=name,group=group,**d))
   if group in ['all','flip','patch','delay']:
    print(name, group, d['wrong'],d['count'],'first%/opp',round(d['first_opp_sse']/d['opp_sse']*100,1),
      'later recall%',round(100*d['tp']/(d['tp']+d['miss']),1),'precision%',round(100*d['tp']/d['flag'],1),
      'fraction later opp SSE prior flag%',round(100*d['later_prev_opp_sse']/d['later_opp_sse'],1))
 save('signs_by_root.csv',rows);save('signs.csv',summ)
if __name__=='__main__':
 analyse.OUT=Path(sys.argv[1]);analyse.OUT.mkdir(mode=0o700,exist_ok=False)
 check()
