#!/usr/bin/env bash
# Usage: bash reproduce_native_engineering.sh [--static-only|--engineering]
set -euo pipefail
mode=--static-only
if (( $# > 0 )); then mode=$1; fi
[[ $# -le 1 && ( "$mode" == --static-only || "$mode" == --engineering ) ]] || {
  echo "Usage: $0 [--static-only|--engineering]" >&2; exit 2;
}
here=$(cd -- "$(dirname -- "$0")" && pwd -P)
base=$(dirname -- "$here")
stage=$(mktemp -d)
printf 'Output workspace is %s\n' "$stage"
mkdir -p "$stage/lhidden"
cp -- "$base"/lhidden/{events01,events25,events6}.hpp "$stage/lhidden/"
for f in replay.py audit_snapshots.py run_native_engineering.sh test_bound_neighbor.cpp; do
  cp -- "$here/$f" "$stage/"
done
for f in native_l8_run.cpp l8_reference.hpp SOURCE_SHA256SUMS RAW_OUTPUT_SHA256SUMS; do
  cp -- "$here/v2/$f" "$stage/"
done
cd -- "$stage"
# The archived cloud headers had one formatting-only final LF added during copying.
# Permit exactly that transform, only when it gives the recorded v2 byte hash.
python3 - <<'PY'
from pathlib import Path
from hashlib import sha256
for line in Path('SOURCE_SHA256SUMS').read_text().splitlines():
    expected, name = line.split(maxsplit=1)
    p = Path(name.strip())
    if not p.parts or p.parts[0] != 'lhidden':
        continue
    raw = p.read_bytes()
    if sha256(raw).hexdigest() != expected:
        assert sha256(raw+b'\n').hexdigest() == expected, f'header differs: {p}'
        p.write_bytes(raw+b'\n')
PY
sha256sum --strict -c SOURCE_SHA256SUMS
g++ -std=c++17 -O3 test_bound_neighbor.cpp -o test_bound_neighbor
./test_bound_neighbor
if [[ "$mode" == --engineering ]]; then
  g++ -std=c++17 -O3 native_l8_run.cpp -o l8_run
  bash run_native_engineering.sh | tee ENGINEERING.repro.log
  python3 audit_snapshots.py | tee audit.repro.log
  sha256sum --strict -c RAW_OUTPUT_SHA256SUMS
  diff -u <(awk "{print \$2}" RAW_OUTPUT_SHA256SUMS | sort) <(find e3 e4 -type f \( -name "*.physical" -o -name "*.trace" -o -name "*.observer" \) | sort)
  cmp audit.repro.log "$here/v2/audit.log"
  test "$(find e3 e4 -name "*.err" -size +0 | wc -l)" = 0
  cmp e4_totals.json "$here/e4_totals.json"
  echo 'Native v2 engineering outputs and aggregate match the archive.'
fi
