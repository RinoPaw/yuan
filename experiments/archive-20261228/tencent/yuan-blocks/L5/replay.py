"""Recompute the first full stream of each batch. Ignore wall times."""
import gzip,json,math
from run import batch
from stop import rerun
from validate import run3
def main():
    for path,proc in [('main',batch),('stop',rerun),('valid',run3)]:
        with gzip.open(path+'.jsonl.gz','rt') as f:old=json.loads(next(f))
        new=json.loads(json.dumps(proc(old[0])))
        assert new[:-1]==old[:-1] and len(new[-1])==len(old[-1])==36
        biggest=0.
        for a,b in zip(new[-1],old[-1]):
            assert a[:-1]==b[:-1] and a[-1].keys()==b[-1].keys()
            for k,log in a[-1].items():
                prev=b[-1][k]
                assert log[2:5]==prev[2:5],(path,k,a[:4],log,prev)
                for x,y in zip(log[:2],prev[:2]):
                    biggest=max(biggest,abs(x-y))
                    assert math.isclose(x,y,abs_tol=1e-9,rel_tol=1e-9)
        print(path,new[0],'OK. Max MSE delta',biggest,flush=True)
if __name__=='__main__':main()
