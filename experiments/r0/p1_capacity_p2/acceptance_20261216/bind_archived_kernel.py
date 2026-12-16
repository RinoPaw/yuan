"""Bind already-exported native L2 streams to archived numerical inputs. No RNG."""
from pathlib import Path
import hashlib, subprocess as sp, sys, tempfile, zipfile, os
if not __debug__:
    raise RuntimeError('assertions required')
def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()
def unpack(path, expected, folder, selected):
    assert sha(path)==expected, path
    with zipfile.ZipFile(path) as z:
        for item in selected:
            p=folder/item
            p.parent.mkdir(parents=True,exist_ok=True)
            p.write_bytes(z.read(item))
def hashes(path):
    return {row.split()[1]:row.split()[0] for row in path.read_text().splitlines() if row.strip()}
if len(sys.argv)!=4:
    sys.exit('python3 bind_archived_kernel.py NATIVE_DIR P2-2_L2_reference_raw.zip P2-CAL_v04_reference_raw.zip')
nat,eqzip,calzip=map(lambda f:Path(f).resolve(),sys.argv[1:])
here=Path(__file__).resolve().parent
raw=['302a7d571eb1209c0c5d68e465c821c003ce3961f14da1bab3c4dad559f14b2a','fa733021ef8879c2ced1b12967bf80ce7078e34d5b1e6126f8ac946317a4e993','8a4b4fbf3dd36a878d5425697a45cccf8f04907386b1e52878e1688bf945e2fd']
with tempfile.TemporaryDirectory(prefix='p2-static-bind-') as scratch:
    tmp=Path(scratch); eq=tmp/'eq';cal=tmp/'calibration'
    unpack(eqzip,'f54941f7e84a7168190b9e7fbb9b4616ca3d7e9c89e5e35ee8d31ca8e75ced19',eq,
           ['quotient.cpp','solve.py']+[f'{i}.{k}' for i in range(3) for k in ('states','macro','events','projection')])
    unpack(calzip,'92f649d522c1085c76ec3f3090df7881be8170dd3d770a1f59fecc40b504191f',tmp,
           ['calibration/'+s for s in (['quotient.cpp','cal_sampler.cpp','MATRIX_SHA256SUMS']+[f'{i}.{k}' for i in range(3) for k in ('keys','logw')])])
    assert (eq/'quotient.cpp').read_bytes()==(cal/'quotient.cpp').read_bytes()
    print('shared quotient.cpp SHA256',sha(eq/'quotient.cpp'),'cal_sampler.cpp SHA256',sha(cal/'cal_sampler.cpp'),flush=True)
    # Take only representation, canonical map, pure one-key rule and key menu.
    # No archived main, sampling loop, calibration driver or PRNG call is compiled.
    rep=(cal/'quotient.cpp').read_text().split('template<class F> void enumerate')[0]
    unit=(cal/'cal_sampler.cpp').read_text().split('struct Key{',1)[1].split('int audit(int m)')[0]
    (tmp/'static_contract.hpp').write_text(rep+'\nstruct Key{'+unit)
    sp.run(['g++','-O3','-std=c++17','-I',str(tmp),str(here/'bind_archived_kernel.cpp'),'-o',str(tmp/'verify')],check=True)
    H=hashes(cal/'MATRIX_SHA256SUMS');assert len(H)==15
    os.chdir(tmp)
    for i,tag in enumerate(('A','A2','A3')):
        path=nat/(tag+'.records.zst')
        with sp.Popen(['zstd','-dc',str(path)],stdout=sp.PIPE) as z:
            assert hashlib.file_digest(z.stdout,'sha256').hexdigest()==raw[i]
            assert z.wait()==0
        with sp.Popen(['zstd','-dc',str(path)],stdout=sp.PIPE) as z:
            sp.run([str(tmp/'verify'),str(i),str(eq),str(cal),str(nat/tag)],stdin=z.stdout,check=True)
            assert z.wait()==0
        for k in ('keys','logw','indptr','indices','values'):
            name=f'{i}.{k}'
            p=cal/name if k in ('keys','logw') else tmp/name
            assert sha(p)==H[name], name
            print(name,H[name],'MATCH',flush=True)
            if p.parent==tmp:p.unlink()
    print('STATIC_BIND_OK; no sampling, dynamics, eigensolve or protocol reclassification')
