"""Mutate copies of one short, preexisting trace. Never modify or resample raw data."""
from pathlib import Path
from tempfile import TemporaryDirectory
from subprocess import run
import sys

inp = Path(sys.argv[1])/'e3_a0_1'
with TemporaryDirectory() as d:
    p = Path(d)/'test'
    original = {ext:inp.with_suffix(ext).read_text().splitlines() for ext in ('.trace','.physical')}
    for case in ('control','late-first','missing-suffix','truncated-tick','wrong-work','extra-checkpoint','outside-port'):
        data = {k:v[:] for k,v in original.items()}
        tr,sn = data['.trace'],data['.physical']
        def change(rows,ix,field,new):
            f=rows[ix].split()
            f[field]=str(new(int(f[field])))
            rows[ix]=' '.join(f)
        if case=='late-first': change(tr,0,0,lambda v:v+1)
        if case=='missing-suffix': tr.pop()
        if case=='truncated-tick': sn.pop()
        if case=='wrong-work': change(sn,1,19,lambda v:v+1)
        if case=='extra-checkpoint': sn.append(sn[-1])
        if case=='outside-port': change(tr,0,4,lambda v:9)
        for ext,lines in data.items():
            p.with_suffix(ext).write_text('\n'.join(lines)+'\n')
        ret = run(['./replay',str(p),'0','0','100000'],capture_output=True,text=True)
        if ret.returncode != (0 if case=='control' else 1):
            raise ValueError((case,ret.returncode))
        print(case, "accepted" if case=='control' else "rejected", ret.stderr.replace(str(p),'').strip())
