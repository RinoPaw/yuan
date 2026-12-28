#!/bin/sh
set -eu
umask 077
test ! -e results || exit 17
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
sha256sum -c PRERUN_SHA256SUMS
date -Is
python3 -B -u passage.py
date -Is
python3 -B -u stress.py
date -Is
python3 -B -u score.py
date -Is
sha256sum -c PRERUN_SHA256SUMS
