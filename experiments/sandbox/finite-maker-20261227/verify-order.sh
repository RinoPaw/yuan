#!/bin/sh
set -eu
cd "$(dirname "$0")"
umask 077
sha256sum -c --status ORDER_LOCK.sha256
sha256sum -c --status ORDER_OUTPUT.sha256
tmp="$(mktemp -d ./recheck.XXXXXXXX)"
trap 'rm -rf "$tmp"' EXIT
python3 -B order.py "$tmp/replay" >/dev/null
cmp order/cases.csv "$tmp/replay/cases.csv"
cmp order/summary.json "$tmp/replay/summary.json"
python3 -B - "$tmp/replay" <<'PY'
from pathlib import Path
import gzip,json,sys,hashlib
p=Path('order/events.jsonl.gz')
def digest(p):
    with gzip.open(p,'rb') as f: return hashlib.file_digest(f,'sha256').digest()
assert digest(p)==digest(Path(sys.argv[1])/p.name)
checks=0
with gzip.open(p,'rt') as f:
    for line in f:
        branch,world,rows,x=json.loads(line)
        if branch in ('skip7','limit13') and x:
            assert rows[-1][15]==world
            assert x[0][2:4]==[7,0] and x[0][4]==1
            if branch=='skip7':
                assert x[0][9:11]==[None,None] and x[1][2:4]==[7,0]
            else:
                assert x[0][9].endswith('W7') and x[0][10]==0 and x[1][2:4]==[0,1]
            checks+=1
assert checks==1200
print('Reproduced all 3200 branches. Checked 1200 matched reversal traces.')
PY
