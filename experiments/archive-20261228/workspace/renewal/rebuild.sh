#!/bin/sh
set -eu
base=$PWD
repo=$(realpath "$1")
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp *.py *.cpp inputs.json sources.json cohort.json run.sh "$tmp/"
cd "$tmp"
mkdir -p raw/runs
python3 -B - "$repo" <<'PY'
from pathlib import Path
import sys,json,hashlib
for p,b,sha in json.loads(Path('sources.json').read_text()):
 data=(Path(sys.argv[1])/p).read_bytes()
 assert hashlib.sha256(data).hexdigest()==sha
 (Path('raw')/Path(p).name).write_bytes(data)
PY
python3 -B raw/build_context.py raw/scale.cpp raw/context.cpp
echo 'c839a8116bbbac432b0a38ff9166d892243c1a2bb02f20cd7dce6858dd80344c  raw/context.cpp' | sha256sum -c -
for f in raw/context perturb verifychannel mechanism detail directed access fixed types match;do g++ -O3 -std=c++17 "$f.cpp" -o "$f"; done
python3 -B raw/run_context.py
python3 -B scan.py > scan.log
python3 -B makejobs.py > jobs.txt
./perturb < jobs.txt > trace.txt
python3 -B parse.py
sh run.sh
python3 -B analyze.py
python3 -B tasks.py > tasks.txt
./verifychannel < tasks.txt
python3 -B compare.py
./mechanism > mechanism.txt
./detail > detail.csv
./directed > directed.csv
./access > access.csv
python3 -B extract.py
python3 -B second.py
python3 -B fixed.py
./types > types.csv
./match > match.csv
python3 -B verify.py
for f in *.csv *.delta *.records *.txt scan.json results.json chains.json case.json case2.json summary.json;do
 cmp "$f" "$base/$f"
done
echo "Matched all regenerated results."
