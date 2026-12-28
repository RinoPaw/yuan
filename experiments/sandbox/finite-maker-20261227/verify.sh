#!/bin/sh
set -eu
cd "$(dirname "$0")"
umask 077
for record in LOCK.sha256 OUTPUT.sha256 QUOTA_LOCK.sha256 QUOTA_OUTPUT.sha256; do
    sha256sum --check --status "$record"
done
(cd ../learn-three-20261227 && sha256sum -c --status OUTPUT.sha256)
python3 -B - <<'PY'
import json,csv
a=json.load(open('out/audit.json'))
b=json.load(open('quota/audit.json'))
assert a['n']==13600 and b['n']==24800
assert len(a['errors'])==800 and all(e[0]=='aid' and e[2]=='positive controls' for e in a['errors'])
assert not b['errors']
assert b['rescue']==dict(n=800,restored=800,three_valid=800,primary=0)
rows=list(csv.DictReader(open('quota/cases.csv')))
assert len(rows)==24800
for r in rows:
    if r['branch']=='hold':
        if r['k']=='12': assert r['valid97']==r['last8']=='0' and r['GH113']==r['first8']=='1'
        if r['k']=='13': assert r['valid97']==r['last8']==r['full']=='1'
    if r['k']=='4':
        assert r['debit97']==r['lost97']=='0'
        assert r['full']==str(int(r['branch']=='take'))
        assert r['EF77']==str(int(r['branch']!='noWrite'))
print("Integrity and paired endpoint checks passed. Original rescue failures retained.")
PY
if [ "${1:-}" = "--reproduce" ]; then
    base="$PWD"
    tmp="$(mktemp -d "$base/../.maker-verify.XXXXXXXX")"
    trap 'rm -rf "$tmp"' EXIT
    cp -r trial.py check.py quota.py source "$tmp/"
    cd "$tmp"
    python3 -B trial.py out
    python3 -B check.py out
    python3 -B quota.py quota
    for file in out/* quota/*; do
        case "$file" in
          *.gz) python3 -B -c 'import hashlib,gzip,sys; digest=lambda p:hashlib.file_digest(gzip.open(p,"rb"),"sha256").digest(); assert digest(sys.argv[1])==digest(sys.argv[2])' "$file" "$base/$file" ;;
          *) cmp "$file" "$base/$file" ;;
        esac
    done
    echo 'All outputs reproduced. Gzip event streams compared after decompression.'
fi
