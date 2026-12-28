#!/bin/sh
set -eu
sha256sum -c SHA256SUMS
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
base=$PWD
cp *.json *.py *.cpp "$tmp/"
cd "$tmp"
g++ -std=c++17 -O2 draws.cpp -o draws
./draws > draws.bin
echo '37868637f74410a35751862b356d7c456aad6fca5b33db2dd8189a7d7260b3a6  draws.bin' | sha256sum -c -
python3 -B path.py > path.json
python3 -B refine.py
python3 -B focus.py > focus.json
python3 -B verify.py
for n in path.json refined.json focus.json cases.csv; do cmp "$n" "$base/$n"; done
echo 'Four outputs match.'
