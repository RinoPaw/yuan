import numpy as np, csv, json, glob
from collections import defaultdict
from pathlib import Path
def collect():
    rows=defaultdict(dict)
    for file in ['struct.csv','groupstruct.csv']+sorted(glob.glob('network-*.csv')):
        if not Path(file).exists():continue
        for r in csv.DictReader(open(file)):
            key=int(r['seed'])
            block='archived' if key<83200000 else 'live' if key<83250000 else 'batch'
            rows[block,r['method']][key]=[float(r[k]) for k in ['net','A1','B','A2','C']]
    summary={}
    for (b,name),r in rows.items():
        base=rows[b,'yuan']
        assert sorted(r)==sorted(base) and len(base)==192
        y=np.array([base[i] for i in sorted(base)])
        z=np.array([r[i] for i in sorted(base)])
        assert np.allclose(z[:,0],z[:,1:].sum(1))
        d=y-z
        idx=np.random.default_rng(900956).integers(0,len(d),(20000,len(d)))
        low,high=np.quantile(d[:,0][idx].mean(axis=1),[.025,.975])
        rec=dict(mean=z.mean(0).tolist(),difference=d.mean(0).tolist(),wins=(d>1e-7).sum(0).tolist(),losses=(d< -1e-7).sum(0).tolist(),ci95=[low,high])
        summary.setdefault(b,{})[name]=rec
        print(b,name,z.mean(0).round(2),d.mean(0).round(2),np.round([low,high],2),rec['wins'])
    Path('summary.json').write_text(json.dumps(summary,indent=2))
if __name__=='__main__':collect()
