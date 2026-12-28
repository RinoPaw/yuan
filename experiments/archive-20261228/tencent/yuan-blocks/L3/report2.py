from mixed import *
from report import ci
def summarize():
    rows=[json.loads(s) for s in open('mixed.jsonl')]
    assert [r['seed'] for r in rows]==list(range(332000,332096))
    print('libraries',Counter(str(r['library']) for r in rows))
    for task in TESTS:
        print(task,'early, late, exact, evaluations, medMs')
        group=[r['sets'][task] for r in rows]
        for arm in MODES:
            a=[r[arm] for r in group]
            print(arm,*[round(float(np.mean([r[k] for r in a])),6) for k in ('early','late')],sum(r['exact'] for r in a),
                round(np.mean([r['evals'] for r in a])),round(float(np.median([r['ms'] for r in a])),2))
        for left,right in [('anchor','empty'),('anchor','anchor_full'),('library','full')]:
            print(left,'minus',right,ci([r[left]['early']-r[right]['early'] for r in group]))
if __name__=='__main__':summarize()
