import json,time
import bench_seconds as bs
from contextlib import redirect_stdout
from io import StringIO
def run(dim,T,L,s):
    with redirect_stdout(StringIO()):
        x=bs.run_scale_bench(dim,T,L,True,s)
    print(json.dumps(dict(d=dim,n=T,interval=L,seed=s,result=x)),flush=True)
if __name__=="__main__":
    run(32,4800,300,4003)
    run(32,12000,400,4004)
