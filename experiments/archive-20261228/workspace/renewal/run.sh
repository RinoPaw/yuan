#!/bin/sh
set -eu
g++ -std=c++17 -O3 channel.cpp -o channel
for n in 32_S 32_C 32_J 64_S 64_C 64_J;do
 ./channel "$n" > "$n.delta" 2> "$n.records"
 wc -l "$n.records" "$n.delta"
done
