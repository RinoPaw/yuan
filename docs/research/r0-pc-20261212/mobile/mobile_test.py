"""Use on an extracted working copy. With --simulate and an absolute path to GCC, also reruns the C++ simulations."""
import hashlib,os,sys,subprocess,concurrent.futures,ast,csv
from pathlib import Path
base=Path(__file__).resolve().parent
assert __debug__ and sys.flags.optimize==0
for source in base.glob('mobile_*.py'):ast.parse(source.read_text(encoding='utf-8-sig'))
def get_hash(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest():
    return {p.name:get_hash(p) for p in base.glob('mobile_*summary.csv')}
def runjob(x):
    p=subprocess.run([sys.executable,'-B',str(base/f'mobile_{x}.py')],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,cwd=base)
    log=p.stdout.decode('utf8',errors='replace').replace('\r','')
    assert not p.returncode,(x,log[-850:])
    print('PASS',x,flush=True)
    return '## '+x+'\n'+log
old=digest()
if '--simulate' in sys.argv:
    gcc=Path(sys.argv[sys.argv.index('--simulate')+1])
    assert gcc.is_absolute() and gcc.is_file()
    env=os.environ.copy();env['PATH']=str(gcc.parent)+os.pathsep+env.get('PATH','')
    for k in ['n','o','p']:
        exe=base/f'mobile_{k}.exe'
        subprocess.run([str(gcc),'-std=c++17','-O3','-Wall','-Wextra','-fopenmp',str(exe.with_suffix('.cpp')),'-o',str(exe)],env=env,check=True)
        subprocess.run([str(exe),str(base/'mobile_')],env=env,check=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
    logs=list(ex.map(runjob,['stats','stats_p','check']))
    logs+=list(ex.map(runjob,['stats_o','check_o','check_p']))
    logs.append(runjob('trace'))
now=digest()
assert len(now)==6 and (not old or now==old)
logs+=['SHA256\n'+'\n'.join(v+'  '+k for k,v in sorted(now.items()))]
(base/'mobile_audit.txt').write_text('\n'.join(logs),encoding='utf8')
print('PASS six summary hashes and 7 analysis and verification tasks')
if (base/'mobile_report.py').is_file():print(runjob('report'))

