#!/bin/bash
set -euo pipefail
mkdir -p e3 e4
for a in {0..5}; do for on in 0 1; do echo "$a $on"; done; done | xargs -P 5 -n 2 bash -c '
 a=$0; on=$1; m=$((a/2)); d=$((a%2)); p=e3/a${a}_${on}; ./l8_run --engineering-approved "$m" "$d" "$((2026121673+a))" 100000 "$on" "$p" >"$p.log" 2>"$p.err"
'
for a in {0..5}; do
 cmp "e3/a${a}_0.physical" "e3/a${a}_1.physical"
 cmp "e3/a${a}_0.trace" "e3/a${a}_1.trace"
 echo "E3 pair $a byte-identical physical and accepted trace"
done
seq 0 5 | xargs -P 5 -n 1 bash -c 'a=$0; python replay.py "e3/a${a}_1" "$((a/2))" "$((a%2))" >"e3/replay_${a}.log" 2>"e3/replay_${a}.err"'
cat e3/replay_*.log
echo E3_REFERENCE_PASS
for a in {0..5}; do for k in {0..7}; do echo "$a $k"; done; done | xargs -P 5 -n 2 bash -c '
 a=$0; k=$1; m=$((a/2)); d=$((a%2)); p=e4/a${a}_${k}; ./l8_run --engineering-approved "$m" "$d" "$((2026121625+8*a+k))" 1000000 0 "$p" >"$p.log" 2>"$p.err"
'
echo E4_REFERENCE_PASS
