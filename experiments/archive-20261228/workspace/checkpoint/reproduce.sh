#!/bin/sh
set -eu
base=$PWD
repo=$(realpath "$1")
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
sha256sum -c SHA256SUMS
cp *.py *.cpp *.json "$tmp/"
cd "$tmp"
mkdir -p raw/runs
python3 -B - "$repo" <<'PY'
from pathlib import Path
import sys,json,hashlib
for p,blob,sha in json.loads(Path('sources.json').read_text()):
 src=Path(sys.argv[1])/p
 b=src.read_bytes()
 assert hashlib.sha256(b).hexdigest()==sha
 (Path('raw')/src.name).write_bytes(b)
PY
python3 -B raw/build_context.py raw/scale.cpp raw/context.cpp
echo 'c839a8116bbbac432b0a38ff9166d892243c1a2bb02f20cd7dce6858dd80344c  raw/context.cpp' | sha256sum -c -
for name in draws raw/context intervention mediate side all; do g++ -std=c++17 -O3 "$name.cpp" -o "$name"; done
./draws > draws.bin
python3 -B raw/run_context.py > runner.json
python3 -B compare.py raw > match.json
python3 -B follow.py raw > follow.json
python3 -B double.py > double.json
python3 -B test.py
python3 -B mediate.py
python3 -B origin.py
./side > side.csv
python3 -B variants.py | ./all > all.csv
python3 -B verify.py
for f in match.json runner.json follow.json double.json probe.txt observed.txt result.json mediation.txt mediation.csv origin.csv origin-events.json side.csv all.csv; do
 cmp "$f" "$base/$f"
done
echo 'All 13 regenerated files match.'
python3 -B returns.py > returns.log
python3 -B tailcheck.py > tail.json
for f in returns.csv returns.log tail.json; do cmp "$f" "$base/$f"; done
echo "Additional follow-up verified."
