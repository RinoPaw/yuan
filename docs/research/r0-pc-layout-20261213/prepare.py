"""Generate R input from the archived K snapshots, retaining the initial ID cutoff."""
import sys
from analyze import rows
from pathlib import Path
def inputs():
    for x in rows():
        if x['KbestX'] in ('','-1'):continue
        yield x
if __name__=='__main__':
    assert Path(sys.argv[1]).is_absolute()
    with open(sys.argv[1],'x',encoding='ascii') as f:
        for x in inputs():
            print(*(x[n] for n in 'seed bath win c serial KbestX KbestY z Kfinal Kids'.split()),file=f)
