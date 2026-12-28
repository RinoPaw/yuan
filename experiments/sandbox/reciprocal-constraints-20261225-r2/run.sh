#!/bin/sh
set -eu
umask 077
test ! -e results && test ! -e events || exit 17
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
sha256sum -c PRERUN_SHA256SUMS
date -Is
python3 -B -u ode.py
date -Is
python3 -B -u particles.py
date -Is
python3 -B -u audit.py
date -Is
sha256sum -c PRERUN_SHA256SUMS
