#!/bin/sh
set -eu
cd "$(dirname "$0")"
sha256sum -c LOCK.sha256
sha256sum -c TIMING_LOCK.sha256
sha256sum -c PRIMARY.sha256
sha256sum -c SUPPLEMENT.sha256
root="$PWD"
temp="$(mktemp -d)"
trap 'rm -rf "$temp"' EXIT
cp machine.py run.py audit.py timing.py "$temp"/
cd "$temp"
python3 -B run.py out
python3 -B audit.py out
python3 -B timing.py timing
for item in out/* timing/*; do
    cmp "$root/$item" "$item"
done
echo "Exact reproduction of all five output files."
