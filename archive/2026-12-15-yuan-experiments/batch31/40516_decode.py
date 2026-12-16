import numpy as np,json
from engine import O,save
rows=[]
for mode in (0,5,12,13):
 a,b=[np.array(json.loads((O/'history'/f'{mode}_{s}'/'probe.json').read_text())['features']) for s in (4051501,4051502)]
 # Predefined paired linear contrast, two held-out seed blocks evaluated separately.
 d=a[:,0]-a[:,1];e=b[:,0]-b[:,1]
 rng=np.random.default_rng(4051600+mode)
 for train,test,label in ((d,e,'seed2'),(e,d,'seed1')):
  w=train.mean(0);scores=test@w;acc=float(np.mean(scores>0)+.5*np.mean(scores==0))
  null=[]
  for _ in range(499):
   w=(train*rng.choice([-1,1],size=(len(train),1))).mean(0);s=test@w
   null.append(float(np.mean(s>0)+.5*np.mean(s==0)))
  rows.append(dict(mode=mode,holdout=label,paired_accuracy=acc,null_mean=float(np.mean(null)),null_p=(1+sum(x>=acc for x in null))/500))
save(O/'40516_history_decode.json',rows)
print(json.dumps(rows))

