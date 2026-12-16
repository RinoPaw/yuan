"""Static EQ lineage audit. Read only ZIP data; never execute any code from the ZIP.
No linear system, iterative solver, random draw or dynamics.
"""
import hashlib
import io
import json
import sys
import zipfile
from decimal import Decimal, localcontext
from pathlib import Path
import numpy as np
import scipy
import scipy.sparse as sp
from scipy.sparse.csgraph import connected_components

if not __debug__:
    raise RuntimeError("Assertions required")
sha = lambda data: hashlib.sha256(data).hexdigest()
blob = Path(sys.argv[1]).read_bytes()
assert sha(blob) == "f54941f7e84a7168190b9e7fbb9b4616ca3d7e9c89e5e35ee8d31ca8e75ced19"
z = zipfile.ZipFile(io.BytesIO(blob))
assert len(z.namelist()) == len(set(z.namelist()))
indexed = {}
for line in z.read("SHA256SUMS").decode().splitlines():
    d, k = line.split("  ", 1)
    assert k not in indexed and sha(z.read(k)) == d
    indexed[k] = d
assert set(z.namelist()) == set(indexed) | {"SHA256SUMS"}
print("ZIP", sha(blob), "manifest matches", len(indexed), "NumPy", np.__version__, "SciPy", scipy.__version__)
for name in ("0.eq.npy", "solve0.log", "0.result.json", "solve0_retry.log", "0.supplement.json", "0.drive.npy"):
    print(name, indexed[name], "zip_time_no_zone", *z.getinfo(name).date_time)

def get_log(name, tag):
    return json.loads(next(s for s in z.read(name).decode().splitlines()
                           if s.startswith(tag + " ") and "{" in s).split(" ", 2)[2])

def vec(name):
    return np.load(io.BytesIO(z.read(name)), allow_pickle=False)

def table(name):
    return np.loadtxt(io.BytesIO(z.read(name)), dtype=np.int64).T

def compare(a, b):
    assert set(a) == set(b)
    return {k: [a[k], b[k]] for k in a if a[k] != b[k]}

def metric(x, drive):
    work = np.where(bd, -20*dM+(24 if drive else 6)*dF+(-12 if drive else 6)*dW, 0)
    zeta = (dE-work)/20.+dK*np.log(2.)
    p = q/24192.*np.exp(-np.maximum(0., zeta))
    rev = q/24192.*np.exp(-np.maximum(0., -zeta))
    out = np.bincount(i, p, minlength=n)
    mat = (sp.coo_matrix((p, (j, i)), shape=(n, n)).tocsr()+sp.diags(1.-out)).tocsr()
    fm = x[i]*p
    micro = x/mult
    ep = np.dot(fm, np.log((micro[i]*p)/(micro[j]*rev)))
    power = np.dot(fm, work/20.)
    net, spont = np.dot(fm, C), np.dot(fm, S)
    xb = np.array([np.dot(fm, np.where(bd, d, 0)) for d in (dM, dF, dW)])
    drift = np.array([np.dot(fm, d) for d in (dM, dF, dW, dA, dB, dE, dK)])
    result = dict(residual_L1=float(np.linalg.norm(mat@x-x, 1)), entropy=float(ep),
                  boundary_power=float(power), entropy_minus_power=float(ep-power),
                  net_chemical=float(net), chemical_forward=float(np.dot(fm, np.maximum(C, 0))),
                  chemical_reverse=float(np.dot(fm, np.maximum(-C, 0))),
                  net_spontaneous=float(spont), boundary_MFW=xb.tolist(), drift_MFWABEK=drift.tolist(),
                  drift_max_MFWAB=float(np.max(np.abs(drift[:5]))),
                  ledger_error=float(np.max(np.abs(drift[:4]-np.r_[xb[0], xb[1]-net, xb[2]+net, net+spont]))),
                  min_micro_diag=float(np.min(1.-out)), min_p_micro=float(micro.min()),
                  row_sum_max=float(np.max(np.abs(np.asarray(mat.sum(axis=0)).ravel()-1.))),
                  matrix_nnz=int(mat.nnz))
    if drive:
        result.update(converged=bool(result["residual_L1"] <= 1e-11), mass_error=float(abs(x.sum()-1.)))
        return result
    project = lambda u: np.bincount(v, weights=u[h]*count/mult[h], minlength=len(macro))
    result.update(quotient_states=n, microscopic_states=int(mult.sum()), macro_states=len(gid),
                  rep_channels=len(i), strong_components=int(connected_components(
                      mat, directed=True, connection="strong", return_labels=False)),
                  projection_L1=float(np.linalg.norm(project(x)-macro, 1)),
                  micro_L1=float(np.linalg.norm(x-eq, 1)),
                  reference_projection_L1=float(np.linalg.norm(project(eq)-macro, 1)),
                  theoretical_steady_residual=float(np.linalg.norm(mat@eq-eq, 1)),
                  max_channel_DB=float(np.max(abs(eq[i]/mult[i]*p-eq[j]/mult[j]*rev))),
                  max_channel_log_DB=float(np.max(abs(np.log(eq[i]/mult[i]*p)-np.log(eq[j]/mult[j]*rev)))))
    assert abs(x.sum()-1) < 1e-12 and x.min() > 0 and result["min_micro_diag"] >= 0.5
    assert all(abs(result[k]) <= 1e-12 for k in ("max_channel_DB", "max_channel_log_DB",
               "projection_L1", "residual_L1", "net_chemical", "boundary_power", "entropy"))
    if m == 0:
        saved_db = abs(np.log(micro[i]*p)-np.log(micro[j]*rev))
        worst = int(saved_db.argmax())
        a, b = int(i[worst]), int(j[worst])
        print("Extra diagnostic using numerical EQ, not a new gate:",
              "max_abs", float(np.max(abs(micro[i]*p-micro[j]*rev))),
              "max_log", float(saved_db[worst]), "i,j,slot,q", a, b, int(slot[worst]), int(q[worst]))
        # Exact binary64 masses and real ideal rates (not rounded transition probabilities).
        with localcontext() as ctx:
            ctx.prec = 60
            def ideal_error(k):
                return ((Decimal.from_float(float(x[k]))/int(mult[k])).ln() +
                        Decimal(int(E[k]+20*M[k]-6*F[k]-6*W[k]))/20 +
                        int(K[k])*Decimal(2).ln())
            print("Same witness using ideal rates and saved masses", abs(ideal_error(a)-ideal_error(b)))
        print("Numerical divergence flag retained", bool(saved_db[worst] > 1e-12))
    return result

def supplement(x):
    L = (-E-20*M+6*F+6*W)/20.-K*np.log(2.)
    pi = mult*np.exp(L)
    pi /= pi.sum()
    zeta = (dE-(-20*dM+6*dF+6*dW))/20.+dK*np.log(2.)
    p = q/24192.*np.exp(-np.maximum(zeta, 0))
    rev = q/24192.*np.exp(-np.maximum(-zeta, 0))
    Q = sp.coo_matrix((p, (j, i)), shape=(n, n)).tocsr()
    sm = sp.diags(1/np.sqrt(pi))@Q@sp.diags(np.sqrt(pi))
    grid = np.bincount(v//16, weights=x[h]*count/mult[h], minlength=14641)
    ref = g*np.exp((-me-20*mm+6*mf+6*mw)/20.-mk*np.log(2.))
    ref /= ref.sum()
    grid_ref = np.bincount(gid//16, weights=ref, minlength=14641)
    return dict(grid_L1=float(abs(grid-grid_ref).sum()),
                orbit_similarity_antisym_max=float(np.max(abs((sm-sm.T).data), initial=0)),
                micro_channel_similarity_antisym_max=float(np.max(abs(p*np.exp((L[i]-L[j])/2)-
                                                                      rev*np.exp((L[j]-L[i])/2)))))

for m in range(3):
    b = str(m)+"."
    ids, mult, E, K, M, F, W, A, B = table(b+"states")
    gid, g, me, mk, mm, mf, mw, ma, mb = table(b+"macro")
    h, v, count = table(b+"projection")
    i, j, slot, q = table(b+"events")
    n = len(ids)
    dM, dF, dW, dA, dB, dE, dK = [t[j]-t[i] for t in (M, F, W, A, B, E, K)]
    bd = slot == 4
    C, S = np.where((slot == 3)|(slot == 5), dW, 0), np.where(slot == 2, dA, 0)
    eq = mult*np.exp(-(E/20.+K*np.log(2.))+(-20*M+6*F+6*W)/20.)
    eq /= eq.sum()
    macro = np.zeros(int(gid.max())+1)
    macro[gid] = g*np.exp(-me/20.-mk*np.log(2.)+(-20*mm+6*mf+6*mw)/20.)
    macro /= macro.sum()
    saved = vec(b+"eq.npy")
    eqm = metric(saved, False)
    drm = metric(vec(b+"drive.npy"), True)
    sup = supplement(saved)
    lu = get_log("solve%d.log" % m, "EQ")
    base = json.loads(z.read(b+"result.json"))
    original = json.loads(z.read(b+"supplement.json"))
    ref_drive = {k:w for k,w in base["DRIVE"].items() if k not in ("seconds","iterations")}
    assert set(drm) == set(ref_drive)
    log = "solve0_retry.log" if m == 0 else "solve%d.log" % m
    assert get_log(log, "DRIVE") == base["DRIVE"] and get_log(log, "EQ") == base["EQ"]
    print("MODEL", m, "EQ_fields", len(eqm), "vs_EQ_log_diff", sorted(compare(eqm, lu)),
          "vs_EQ_JSON_diff", sorted(compare(eqm, base["EQ"])), "DRIVE_recomputable", len(drm),
          "vs_DRIVE_JSON_diff", sorted(compare(drm, ref_drive)), "supplement", len(sup),
          "vs_supplement_diff", sorted(compare(sup, original)))
    if m == 0:
        print("A_EQ_recomputed", json.dumps(eqm, sort_keys=True))
        print("A_EQ_log_differences", json.dumps(compare(eqm, lu), sort_keys=True))
        print("A_DRIVE_recomputed", json.dumps(drm, sort_keys=True))
        print("A_supplement_recomputed", json.dumps(sup, sort_keys=True))
        print("A_supplement_archive", json.dumps(original, sort_keys=True))
        print("A_EQ_or_supplement_differences=[recomputed,archived]",
              json.dumps({**compare(eqm, base["EQ"]), **compare(sup, original)}, sort_keys=True))
    assert not compare(eqm, lu) and not compare(drm, ref_drive)
    assert (m == 0) == bool(compare(eqm, base["EQ"]))
    assert set(compare(sup, original)) == ({"grid_L1"} if m == 0 else set())
print("Archive mismatch reproduced, no reclassification; no solver, iteration, RNG or archived code executed.")
