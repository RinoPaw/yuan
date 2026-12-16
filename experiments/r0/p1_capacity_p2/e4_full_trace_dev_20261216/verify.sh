#!/bin/bash
set -eu
g++ -std=c++17 -O3 -Wall -Wextra -pedantic replay.cpp -o replay
# First check the replay on the six prior E3 ON traces. E3DIR contains e3_a{a}_1.*.
for a in 0 1 2 3 4 5; do
  p="$E3DIR/e3_a${a}_1"
  row=$(./replay "$p" "$((a/2))" "$((a%2))" 100000)
  echo "$row"
  read -r _ _ _ legal born _ < "$p.observer"
  set -- $row
  test "$8" = "$legal" && test "$6" = "$born" || exit 1
done > regression.log
test "$(tail -1 run.log)" = "END 48/48"
for a in 0 1 2 3 4 5; do
  for k in 0 1 2 3 4 5 6 7; do
    ./replay "e4/a${a}_${k}" "$((a/2))" "$((a%2))" 1000000
  done
done > replay.log
