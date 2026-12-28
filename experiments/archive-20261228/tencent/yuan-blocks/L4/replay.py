"""Re-run the first seed of every experiment and compare all non-timing fields."""
import run,replicate,pressure,fallback,json

def clean(z):
    if isinstance(z,dict):return {k:clean(v) for k,v in z.items() if k!='ms'}
    if isinstance(z,list):return [clean(v) for v in z]
    return z

for filename,fn,seed in [('first',run.run_seed,341000),('repeat',replicate.paired,342000),
                         ('pressure',pressure.paired,343000),('fallback',fallback.paired,344000)]:
    with open(filename+'.jsonl') as f:expected=json.loads(next(f))
    actual=json.loads(json.dumps(fn(seed),allow_nan=False))
    assert clean(actual)==clean(expected),filename
    print(filename,seed,'reproduced (excluding time)')
