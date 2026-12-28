from pressure import ARMS,CAPS
from check_results import check,diag
from analysis import report,ci
import numpy as np
import json

def read_pressure():
    with open('pressure.jsonl') as f: rep=[json.loads(line) for line in f]
    for cap in CAPS:
        rows=[r[str(cap)] for r in rep]
        check(rows,343000,48,cap,ARMS)
        yield rows

if __name__=='__main__':
    for rows in read_pressure():
        print('Pressure budget',rows[0]['cap'])
        report(rows,list(ARMS))
        diag(rows, ARMS)
        for k in ARMS:
            print('mean paid searches',k,round(10-np.mean([t['arms'][k]['skip'] for s in rows for t in s['tasks']]),3))
