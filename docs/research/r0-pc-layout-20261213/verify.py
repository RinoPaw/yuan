"""Replay and verify in a fresh, drive-qualified workspace outside the checkout."""
from pathlib import Path
import argparse,subprocess,sys,os,re
from concurrent.futures import ThreadPoolExecutor
base=Path(__file__).resolve().parent
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--build',type=Path,help='New absolute directory for full simulation')
    parser.add_argument('--gcc',type=Path,help='Absolute g++ path')
    args=parser.parse_args()
    env=os.environ.copy()
    def run(*cmd):
        subprocess.run(list(map(str,cmd)),env=env,check=True,cwd=base)
    def py(name,*args):run(sys.executable,'-B',base/(name+'.py'),*args)
    if args.build:
        d=args.build
        assert d.is_absolute() and d.resolve()==d and not d.exists() and d.parent.is_dir()
        assert not re.match(r'^[a-zA-Z]:/[a-zA-Z]/',d.as_posix())
        cc=args.gcc
        assert cc.is_absolute() and cc.is_file()
        env['PATH']=str(cc.parent)+os.pathsep+env.get('PATH','')
        d.mkdir()
        def compile_one(name):
            run(cc,'-std=c++17','-O3','-Wall','-Wextra','-fopenmp',base/(name+'.cpp'),'-o',d/(name+'.exe'))
        with ThreadPoolExecutor(2) as pool:list(pool.map(compile_one,['layout','resource']))
        run(d/'layout.exe',d/'smoke.csv',2,3)
        run(d/'layout.exe',d/'Q.csv',64,96)
        with (d/'Q.csv').open('rb') as f:
            head=f.readline()
            sample={l for l in f if int(l.split(b',')[0])<=12645002 and int(l.split(b',')[2])<3}
        with (d/'smoke.csv').open('rb') as f:
            assert f.readline()==head and set(f)==sample
        py('analyze',d/'Q.csv')
        py('prepare',d/'R.in')
        run(d/'resource.exe',d/'R.in',d/'R.csv')
        py('resources',d/'R.csv')
    jobs=['timing','replay','trace']
    if not args.build:jobs+=['analyze','resources']
    with ThreadPoolExecutor(len(jobs)) as pool:list(pool.map(py,jobs))
    print('PASS', 'full simulation and verification' if args.build else 'archive analysis and Python replays')
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    main()
