from pathlib import Path
import gzip,hashlib,json,math
P=Path(__file__).resolve().parent
rawpath=P/'pairs-full.jsonl.gz'
text=gzip.decompress(rawpath.read_bytes()) if rawpath.exists() else (P/'pairs.jsonl').read_bytes()
assert hashlib.sha256(text).hexdigest()=='ecd15814c4693aff0c003b47cde97b1a38c53d12de6dd2c42e2660540ce41dcd'
rows=list(map(json.loads,text.splitlines()))
assert len(rows)==32
assert [r['pair'] for r in rows]==list(range(1,33))
for r in rows:
    assert r['tape_sha256']==hashlib.sha256(json.dumps(r['tape'],separators=(',',':')).encode()).hexdigest()
    assert len(r['trials'])==12
    for t in r['trials'].values():
        assert t['survey_n']==24 and t['survey_cost']==.72 and t['ops']<=40
        for e,x in t['reserves'].items():
            tr=x['trace']
            assert abs(sum(v for a,v,b in tr)-.72-x['net'])<1e-10
            assert all(b>0 for a,v,b in tr[:-1])
            assert bool(tr[-1][2]<=0)==x['death']
            assert len(tr)==x['steps'] and (len(tr)==96 or x['death'])
            reserve=float(e)-.72
            for a,v,after in tr:
                assert a in (0,1,2)
                reserve+=v
                assert math.isclose(reserve,after,abs_tol=1e-12)
print('AUDIT PASS roots=32 endpoints=768 common tape digest, paid survey, absorbing ruin and signed terminal conservation')
