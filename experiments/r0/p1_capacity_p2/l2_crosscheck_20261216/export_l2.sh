#!/usr/bin/env bash
set -euo pipefail
# Usage: bash export_l2.sh /path/to/p1_capacity_p2/lhidden /path/to/empty-output
src="$(cd -- "$(dirname -- "$0")" && pwd)"
inc="$(cd -- "$1" && pwd)"
(
    cd -- "$inc"
    sha256sum --check --status <<'HASHES'
043782ad985759c85334c4a5fbbc4db20615221a90b7f7a7fdffe0c240f424d8  events01.hpp
d7711b6306c198f6be986bd6c502ba0ef75eef4492688dd99ea6369120f71e82  events25.hpp
3b92b494ae9380a8abda29b4bca1b9eb8af5470e42b6fa5b9eba4d83e01737c9  events6.hpp
HASHES
) || { echo "Pinned kernel SHA-256 mismatch" >&2; exit 1; }
mkdir -p -- "$2"
cd -- "$2"
for f in export_l2 {A,A2,A3}.{records.zst,records.zst.tmp,keys,states,native.log}; do
    [[ ! -e "$f" ]] || { echo "Use an empty output directory" >&2; exit 1; }
done
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
g++ -std=c++17 -O3 -Wall -Wextra -Werror -pedantic -I"$inc" "$src/export_l2.cpp" -o export_l2
workers=()
for m in A2 A A3; do
    (
        ./export_l2 "$m" 2>"$m.native.log" | zstd -q -1 -T1 -c >"$m.records.zst.tmp"
        zstd -q -t "$m.records.zst.tmp"
        grep -qx NATIVE_INTERNAL_PASS "$m.native.log"
        mv "$m.records.zst.tmp" "$m.records.zst"
        cat "$m.native.log"
    ) &
    workers+=("$!")
done
failed=0
for pid in "${workers[@]}"; do wait "$pid" || failed=1; done
exit "$failed"
