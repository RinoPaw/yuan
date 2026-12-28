#!/bin/sh
set -eu
umask 077
cd "$(dirname "$0")"
for lock in LOCK.sha256 OUTPUT.sha256 HANDOFF_LOCK.sha256 FIX_LOCK.sha256 HANDOFF_OUTPUT.sha256; do
 sha256sum --check --status "$lock"
done
(cd ../learn-twice-20261226 && sha256sum --check --status LOCK.sha256 && sha256sum --check --status PRIMARY.sha256)
python3 -B - <<'PY'
import json,csv,gzip,collections
from pathlib import Path
a=json.loads(Path('out/audit.json').read_text())
b=json.loads(Path('handoff_v2/audit.json').read_text())
assert not a['issues'] and not b['issues']
with open('out/metrics.csv') as f:
    rows=list(csv.DictReader(f))
assert len(rows)==66400
for arm in ('live','cut','w7','sham','rescue','resident'):
    ds=[r for r in rows if r['arm']==arm]
    assert len(ds)==400
    assert all(r['old'] in ('0','4') and r['learn']==str(int(arm!='cut')) for r in ds)
    assert all(r['six83'][2:]==r['uv']+r['cd'] and r['no_read']==r['zero_e']=='0' for r in ds)
    if arm=='live': assert all(r['complete']=='1' and r['made']=='12' for r in ds)
narrow=[r for r in rows if r['old']=='4' and set(r['cd'])<=set('34') and r['arm']=='cycle2_34']
assert len(narrow)==32 and all(r['learn']=='1' for r in narrow)
wide=[r for r in rows if r['old']=='0' and r['arm']=='live']
assert len(wide)==200 and all(r['cd_used']=='11' for r in wide)
with open('handoff_v2/metrics.csv') as f:
    long=list(csv.DictReader(f))
assert len(long)==10400
for r in long:
    mode=r['mode']
    assert int(r['min_e'])>0 and r['read86']==r['ef'] and r['read87']==r['first']
    if mode=='share' or mode.startswith('scan'):
        assert r['first']==r['repeat']==r['ef']
    elif mode=='wrong': assert r['first']==r['ef'][::-1]
    else:
        assert r['first']=='66' and r['repeat']==('66' if r['block']=='1' else r['ef'])
    if mode in ('share','wrong','sham'): assert int(r['paid64_87'])==r['ef'].count('7')
    if mode.startswith('scan'): assert int(r['paid64_87'])==24
print('All hashes and outputs checked')
PY
if [ "${1:-}" = "--reproduce" ]; then
 tmp=$(mktemp -d "$PWD/../.learn-three-check.XXXXXXXX")
 trap 'rm -rf "$tmp"' EXIT
 cp -r source experiment.py audit.py handoff_v2.py "$tmp/"
 base="$PWD"
 cd "$tmp"
 python3 -B experiment.py out
 python3 -B audit.py out
 python3 -B handoff_v2.py handoff_v2
 for file in out/* handoff_v2/*; do
    case "$file" in
      *.gz) python3 -B -c 'import gzip,sys,hashlib; d=lambda p:hashlib.file_digest(gzip.open(p,"rb"),"sha256").digest(); assert d(sys.argv[1])==d(sys.argv[2])' "$file" "$base/$file" ;;
      *) cmp "$file" "$base/$file" ;;
    esac
 done
 echo 'All records reproduced'
fi
