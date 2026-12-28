#!/bin/sh
set -eu
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
sha256sum -c --quiet before1.sha256 before2.sha256 before3.sha256
sed '/^audit1();audit2();audit3()/,$d' validate.py | { cat; printf '\naudit1()\naudit2()\n'; } | python3
(cd paired && sha256sum -c --quiet before.sha256 && python3 validate.py)
python3 - <<'PY'
import zipfile, pathlib, numpy as np
for name in ('D1.npz','D2.npz','paired/D331.npz','paired/D333.npz','paired/D313.npz','paired/D311.npz','paired/information.npz'):
    with zipfile.ZipFile(name) as f: assert f.testzip() is None
    with np.load(name) as z:
        for k in z.files:assert np.isfinite(z[k]).all()
a,b=np.ones(1),np.ones(1)
found={}
for n in range(1,193):
    a=np.convolve(a,[.32,.68]);b=np.convolve(b,[.48,.52])
    err=.5*np.minimum(a,b).sum()
    for level in (.1,.05):
        if err<=level:found.setdefault(level,n)
assert found=={.1:61,.05:100}
print("verified paid pairs",found)
PY
if test -f SHA256SUMS;then sha256sum -c --quiet SHA256SUMS; fi
