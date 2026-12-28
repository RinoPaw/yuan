"""Exploratory paired differences for reporting and transfer overhead."""
import json,csv,statistics,math
from collections import defaultdict
from pathlib import Path
out={}
for folder,combos,n in [
 ('out',[('none','hybrid')],384),
 ('second',[('both','hybrid'),('both','birth'),('rank','blind'),('rank','one')],480),
 ('third',[('both','hybrid'),('both','birth'),('light','clean'),('light','birth'),('light','quarter'),('light','both'),('clean','birth'),('clean','sample')],480)]:
    subset={}
    v=defaultdict(lambda:[0]*n)
    with (Path(folder)/'cases.csv').open() as f:
        for row in csv.DictReader(f):
            if row['schedule'] in ('010','101'): v[row['arm']][int(row['i'])]+=int(row['joint'])
    for a,b in combos:
        dif=[50*(x-y) for x,y in zip(v[a],v[b])]
        avg=statistics.mean(dif)
        se=statistics.stdev(dif)/math.sqrt(n)
        subset[a+'_'+b]=[round(x,3) for x in (avg,se,avg-1.96*se,avg+1.96*se)]
    out[folder]=subset
print(json.dumps(out))
