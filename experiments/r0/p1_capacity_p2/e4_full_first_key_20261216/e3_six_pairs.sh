#!/usr/bin/env bash
set -euo pipefail
d=$1
cd "$d"
python3 -B prepare.py "$d"
ulimit -c 0
g++ -std=c++17 -O3 -I . trace_variant.cpp -o l8_trace
for arm in 0 1 2 3 4 5; do
 m=$((arm/2)); bath=$((arm%2)); dev=$((2026121673+arm))
 for on in 0 1; do
  p=e3_a${arm}_${on}
  ./l8_trace --engineering-approved "$m" "$bath" "$dev" 100000 "$on" "$p" >"$p.log" 2>&1
 done
 cmp "e3_a${arm}_0.physical" "e3_a${arm}_1.physical"
 cmp "e3_a${arm}_0.trace" "e3_a${arm}_1.trace"
 python3 -B replay_trace.py "e3_a${arm}_1" "$m" "$bath"
 echo "E3 development pair $arm passed"
done
echo E3_DEV_SIX_PAIRS_COMPLETE
