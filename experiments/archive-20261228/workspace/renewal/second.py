from scan import *
ids={38256,38376,40117,43340,38976,36658}
data={}
for fn,n in [('lineage',8),('events',8),('flux',10)]:
 data[fn]=[[i,*r] for i,r in enumerate(load('64_S',fn,n),1) if r[{'lineage':2,'events':5,'flux':6}[fn]] in ids]
save('case2',data)
