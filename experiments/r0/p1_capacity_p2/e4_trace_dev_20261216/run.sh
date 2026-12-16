#!/usr/bin/env bash
set -euo pipefail
d=$1
python3 -B "$(dirname "$0")/prepare.py" "$d"
cd "$d"
ulimit -c 0
g++ -std=c++17 -O3 -I . trace_variant.cpp -o l8_trace
./l8_trace --engineering-approved 0 1 2026121674 100000 0 e3off >e3off.log 2>&1
./l8_trace --engineering-approved 0 1 2026121674 100000 1 e3on >e3on.log 2>&1
cmp e3off.physical e3on.physical
cmp e3off.trace e3on.trace
python3 -B replay_trace.py e3on 0 1
echo E3_DEV_PAIR_PASS
./l8_trace --engineering-approved 0 1 2026121633 1000000 0 plain >plain.log 2>&1
./l8_trace --engineering-trace 0 1 2026121633 1000000 0 traced >traced.log 2>&1
cmp plain.physical traced.physical
cmp plain.log traced.log
python3 -B replay_trace.py traced 0 1
sha256sum plain.physical traced.physical traced.trace
echo E4_DEV_TRACE_PASS
