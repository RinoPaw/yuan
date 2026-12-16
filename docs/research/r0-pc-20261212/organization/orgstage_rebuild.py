"""Rebuild into an existing, extracted working copy. Replaces the copy's simulation output."""
from pathlib import Path
from shutil import which
import subprocess, sys, os
base=Path(__file__).resolve().parent
assert __debug__ and sys.flags.optimize==0
assert (base/'orgstage_prior.csv').exists()
gcc=Path(sys.argv[1] if len(sys.argv)>1 else which("g++") or "g++").resolve()
if not gcc.is_file():raise SystemExit('Supply the full g++ executable path as the first argument.')
env=dict(os.environ)
env['PATH']=str(gcc.parent)+os.pathsep+env.get('PATH','')
for suffix in ('_pilot','','_e','_preflight_f','_f','_g','_g2','_h'):
    name='orgstage'+suffix
    exe=base/(name+'.exe')
    print(name,flush=True)
    subprocess.run([str(gcc),'-std=c++17','-O3','-Wall','-Wextra','-fopenmp',str(base/(name+'.cpp')),'-o',str(exe)],env=env,check=True)
    p=subprocess.run([str(exe),str(base/'orgstage_')],env=env,check=True,stdout=subprocess.PIPE)
    if suffix=='_preflight_f':
        records=p.stdout.decode('ascii').splitlines()
        assert len(records)==64
        head='seed,bath,reverse,eligible,interior,single,hash'
        (base/'orgstage_preflight_f.csv').write_bytes(('\n'.join([head]+sorted(records))+'\n').encode('ascii'))
    else:print(p.stdout.decode('ascii').strip())
for action in ('test','report'):
    subprocess.run([sys.executable,'-B',str(base/f'orgstage_{action}.py')],check=True)

