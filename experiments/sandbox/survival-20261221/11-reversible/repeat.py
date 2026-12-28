import run,inspect,time,gzip,resource
src=inspect.getsource(run.single)
assert src.count('seed=61241001')==1
src=src.replace('seed=61241001','seed=61242001').replace('trigger<0 and start<=j<start+60','False')
exec(src,run.__dict__)
with gzip.open('new.jsonl.gz','xt',compresslevel=1) as f:
    for i in range(48):
        run.single(i,f)
        if i%8==0:print(i,time.ctime(),flush=True)
print('done',time.process_time(),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
