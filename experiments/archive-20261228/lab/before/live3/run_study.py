"""Generate a preview and a separate, seed-level evaluation in a fresh directory."""
import json, random, csv, argparse, hashlib
from pathlib import Path
from statistics import mean
from model import DEFAULT, GEN, MODES, SEEDS, histories, run, score, testing

HERE=Path(__file__).resolve().parent


def one(seed):
    trials=testing(seed,8)
    row={'seed':seed}
    for key in MODES:
        final=list(histories(seed,key))[-1]['genes']
        normal=score(final,trials)
        row[key]=normal['accuracy']
        if key=='tides':
            # Exploratory follow-up. Keep the evolved rule but start all cues at 50%.
            neutral = [(0.,)*4 + g[4:] for g in final]
            row['neutral'] = score(neutral, trials)['accuracy']
            row.update(first=normal['first'],last=normal['last'],
                       frozen=score(final,trials,'frozen')['accuracy'],
                       silent=score(final,trials,'silent')['accuracy'],
                       reversal=score(final,trials,reverse=True)['accuracy'])
        if key=='stable':
            row['stable_home']=score(final,trials[::6])['accuracy']
    ref=[(1.,1.,1.,1.,0.,0.,4.,0.)]
    row['hand']=score(ref,trials)['accuracy']
    assert row['silent']==row['frozen']==row['first']==.5
    return row


def summary(rows):
    names=list(rows[0])[1:]
    mu={k:mean(r[k] for r in rows) for k in names}
    rng=random.Random(241224)
    gap=[r['tides']-r['frozen'] for r in rows]
    boot=sorted(mean(rng.choices(gap,k=len(rows))) for _ in range(10000))
    return {'n':len(rows),'mean':mu,'gain':mean(gap),'interval':[boot[249],boot[9749]],
            'wins':sum(x>0 for x in gap),'scores':rows,'generations':GEN,
            'model_sha256':hashlib.sha256((HERE/'model.py').read_bytes()).hexdigest()}


def export(folder):
    folder.mkdir(parents=True,exist_ok=True)
    if any((folder/f).exists() for f in ['preview.json','study.json','seeds.csv']):
        raise SystemExit('该目录已包含实验。请指定新的输出目录。')
    rows=[]
    for i,s in enumerate(SEEDS):
        rows.append(one(s))
        print(i+1,'/',len(SEEDS),s,round(rows[-1]['tides'],4),flush=True)
    report=summary(rows)
    with (folder/'seeds.csv').open('x',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader();w.writerows(rows)
    for name,value in [('study',report),('preview',run(DEFAULT))]:
        (folder/(name+'.json')).write_text(json.dumps(value,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k!='scores'},indent=2))


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('out',type=Path)
    export(ap.parse_args().out)
