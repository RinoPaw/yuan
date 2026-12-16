"""A/EQ LU *candidate*: static contractions only; no solver/iteration/RNG or execution of ZIP code.
The 27 binary64 formulas follow e42f0f9 eq_lineage_20261216/audit_saved_eq.py.
An independent rational enclosure checks projection of the saved masses against ideal Gibbs.
"""
import argparse
import hashlib
import io
import json
import math
import zipfile
from collections import Counter
from decimal import Decimal, localcontext
from fractions import Fraction
from functools import cache
from pathlib import Path

import numpy as np
import scipy.sparse as sp
from scipy.sparse.csgraph import connected_components


if not __debug__:
    raise RuntimeError("Assertions required")
args = argparse.ArgumentParser(description=__doc__)
args.add_argument("raw", type=Path)
args.add_argument("--pack", type=Path, help="create an optional NEW private derived ZIP (never commit)")
opt = args.parse_args()


def digest(data):
    return hashlib.sha256(data).hexdigest()


blob = opt.raw.read_bytes()
assert digest(blob) == "f54941f7e84a7168190b9e7fbb9b4616ca3d7e9c89e5e35ee8d31ca8e75ced19"
z = zipfile.ZipFile(io.BytesIO(blob))
assert len(z.namelist()) == len(set(z.namelist()))
files = {}
for line in z.read("SHA256SUMS").decode().splitlines():
    d, key = line.split("  ", 1)
    assert key not in files and digest(z.read(key)) == d
    files[key] = d
assert len(files) == 37 and set(z.namelist()) == set(files) | {"SHA256SUMS"}


def eq_log(key):
    lines = [line[5:] for line in z.read(key).decode().splitlines() if line.startswith("EQ 0 {")]
    assert len(lines) == 1
    return json.loads(lines[0])


def table(suffix):
    return np.loadtxt(io.BytesIO(z.read("0."+suffix)), dtype=np.int64).T


ids, mult, E, K, M, F, W, A, B = table("states")
gid, g, me, mk, mm, mf, mw, ma, mb = table("macro")
h, v, count = table("projection")
i, j, slot, q = table("events")
x = np.load(io.BytesIO(z.read("0.eq.npy")), allow_pickle=False)
n = len(ids)
assert x.dtype.str == "<f8" and x.shape == (n,) and np.all(x > 0) and abs(x.sum()-1) < 1e-12
assert (n, int(mult.sum()), len(gid), len(i)) == (15284, 679127, 43553, 347490)
assert np.array_equal(ids, np.arange(n)) and np.all(mult > 0)
assert np.all(np.diff(gid) > 0) and np.all(count > 0)
idx = np.searchsorted(gid, v)
assert np.array_equal(gid[idx], v)
assert np.array_equal(np.bincount(h, weights=count), mult)
assert np.array_equal(np.bincount(idx, weights=count), g)
for orbit_col, macro_col in zip((E,K,M,F,W,A,B), (me,mk,mm,mf,mw,ma,mb)):
    assert np.array_equal(orbit_col[h], macro_col[idx])
dM, dF, dW, dA, dB, dE, dK = [t[j]-t[i] for t in (M, F, W, A, B, E, K)]
bd = slot == 4
C, S = np.where((slot == 3)|(slot == 5), dW, 0), np.where(slot == 2, dA, 0)
work = np.where(bd, -20*dM+6*dF+6*dW, 0)
assert np.array_equal(work, -20*dM+6*dF+6*dW)
assert set(slot) == set(range(7)) and np.array_equal(q, np.array([189,189,756,189,108,63,21])[slot])
for k in range(7):
    use = slot == k
    Q = sp.coo_matrix((q[use]*mult[i[use]], (i[use],j[use])), shape=(n,n)).tocsr()
    assert (Q-Q.T).nnz == 0  # Integer symmetry by orbit/slot, not per-key regeneration.
eq = mult*np.exp(-(E/20.+K*np.log(2.))+(-20*M+6*F+6*W)/20.)
eq /= eq.sum()
macro = np.zeros(int(gid.max())+1)
macro[gid] = g*np.exp(-me/20.-mk*np.log(2.)+(-20*mm+6*mf+6*mw)/20.)
macro /= macro.sum()


def metrics(x):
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
    delta = abs(np.log(micro[i]*p)-np.log(micro[j]*rev))
    worst = int(delta.argmax())
    a, b = int(i[worst]), int(j[worst])
    with localcontext() as ctx:
        ctx.prec = 60
        def ideal_error(k):
            return ((Decimal.from_float(float(x[k]))/int(mult[k])).ln() +
                    Decimal(int(E[k]+20*M[k]-6*F[k]-6*W[k]))/20 + int(K[k])*Decimal(2).ln())
        witness = str(abs(ideal_error(a)-ideal_error(b)))
    diagnostic = dict(max_abs=float(np.max(abs(micro[i]*p-micro[j]*rev))),
                      max_log=float(delta[worst]), orbit_pair_slot_q=[a,b,int(slot[worst]),int(q[worst])],
                      same_pair_log_ideal_rates_60digits=witness, saved_log_above_1e_12=bool(delta[worst]>1e-12))
    return result, diagnostic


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


@cache
def exp_bounds(d):
    # Rational enclosure of exp(d/20); next positive term and a geometric tail.
    t = Fraction(abs(d), 20)
    term = partial = Fraction(1)
    for k in range(1, 81):
        term *= t/k
        partial += term
    assert t < 82
    upper = partial + (term*t/81)/(1-t/82)
    lo, hi = (partial, upper) if d >= 0 else (1/upper, 1/partial)
    return math.floor(lo*(1<<180)), math.ceil(hi*(1<<180))


def ideal_projections():
    # Saved binary64 orbit masses are exact inputs, not renormalized.
    pairs = [float(y).as_integer_ratio() for y in x]
    D = math.lcm(*(den*m for (_,den),m in zip(pairs,mult.tolist())))
    per = [num*(D//(den*m)) for (num,den),m in zip(pairs,mult.tolist())]
    observed = Counter()
    for a,b,c in zip(h.tolist(), v.tolist(), count.tolist()):
        observed[b] += per[a]*c
    assert set(observed) == set(gid.tolist())
    assert sum(observed.values()) == sum(o*m for o,m in zip(per,mult.tolist()))
    lo, hi = {}, {}
    assert mk.min() >= 0 and mk.max() == 4
    for key,deg,d,k in zip(gid.tolist(),g.tolist(),(-me-20*mm+6*mf+6*mw).tolist(),mk.tolist()):
        a,b = exp_bounds(d)
        lo[key],hi[key] = a*deg*(1<<(4-k)),b*deg*(1<<(4-k))
    Zlo,Zhi = sum(lo.values()),sum(hi.values())
    assert 0 < Zlo <= Zhi

    def bounds(divisor):
        def group(mapping):
            bins = Counter()
            for k,u in mapping.items():
                bins[k//divisor] += u
            return bins
        obs,lc,hc = map(group, (observed,lo,hi))
        assert len(obs) == (43553 if divisor == 1 else 14641)
        # Distance of each X/D from [lc/Zhi, hc/Zlo], with one integer denominator.
        lower = upper = 0
        for k,value in obs.items():
            t = value*Zlo*Zhi
            left, right = t-lc[k]*D*Zlo, t-hc[k]*D*Zhi
            assert right <= left
            lower += max(0, right, -left)
            upper += max(abs(left), abs(right))
        den = D*Zlo*Zhi
        # Return decimal *outward* bounds at 36 places.
        a, b = lower*10**36//den, -((-upper*10**36)//den)
        assert 0 < a <= b < 10**24 and b-a <= 2
        return ["0.%036d" % v for v in (a,b)]
    return dict(macro_L1=bounds(1), grid_L1=bounds(16))


actual, extra = metrics(x)
lu = eq_log("solve0.log")
cg = eq_log("solve0_retry.log")
assert cg == json.loads(z.read("0.result.json"))["EQ"]
assert len(lu) == 27 and set(actual) == set(lu) == set(cg)
assert actual == lu and sum(actual[k] != cg[k] for k in actual) == 15
fixed = {"quotient_states","microscopic_states","macro_states","rep_channels","matrix_nnz",
         "strong_components","min_micro_diag","row_sum_max","reference_projection_L1",
         "theoretical_steady_residual","max_channel_DB","max_channel_log_DB"}
assert {k for k in actual if actual[k] == cg[k]} == fixed
sup = supplement(x)
old = json.loads(z.read("0.supplement.json"))
assert set(sup) == set(old) and [k for k in sup if sup[k] != old[k]] == ["grid_L1"]
bounds = ideal_projections()
assert Decimal.from_float(old["grid_L1"]) < Decimal(bounds["grid_L1"][0])
assert extra["saved_log_above_1e_12"] and Decimal(extra["same_pair_log_ideal_rates_60digits"]) > Decimal("1e-12")
assert all(abs(actual[k]) <= 1e-12 for k in ("max_channel_DB","max_channel_log_DB","projection_L1",
                                           "residual_L1","net_chemical","boundary_power","entropy"))
paired = ["0.eq.npy","solve0.log","0.states","0.macro","0.projection","0.events"]
separate = ["0.result.json","solve0_retry.log","0.supplement.json"]
context = ["solve_lu_initial.py","solve.py","audit_eq.py","README.txt","PROTOCOL.md"]
report = dict(
    status="A/EQ LU candidate only. HOLD. CG vector absent; historical supplement provenance unknown.",
    raw_sha256=digest(blob), manifest_matches=len(files),
    paired_sha256={k:files[k] for k in paired},
    unpaired_sha256={k:files[k] for k in separate},
    context_only_sha256={k:files[k] for k in context},
    columns=["field","depends_on_saved_x","static_recalculation","initial_EQ_log","retry_EQ_log_and_JSON",
             "equal_initial","equal_retry"],
    rows=[[k,k not in fixed,actual[k],lu[k],cg[k],actual[k]==lu[k],actual[k]==cg[k]] for k in lu],
    supplement_columns=["field","depends_on_saved_x","derived_now","old_unpaired","equal_old"],
    supplement_rows=[[k,k=="grid_L1",sup[k],old[k],sup[k]==old[k]] for k in sup],
    ideal_gibbs_outward_intervals=bounds, saved_mass_DB_diagnostic_only=extra)
# Keep each field tuple on one line, and produce stable content independent of ZIP path.
def encode(obj):
    return json.dumps(obj, ensure_ascii=True, allow_nan=False)
lines = []
for key, value in report.items():
    text = ("[\n    "+",\n    ".join(map(encode,value))+"\n  ]" if key.endswith("rows")
            else json.dumps(value, indent=2, allow_nan=False).replace("\n","\n  "))
    lines.append("  "+encode(key)+": "+text)
body = ("{\n"+",\n".join(lines)+"\n}\n").encode()
assert json.loads(body) == report
if opt.pack:
    # Do not include unpaired files as inputs in the derivative. Their hashes and comparisons remain.
    data = {"raw/"+k:z.read(k) for k in paired}
    data["pair.json"] = body
    data["pair_lu.py"] = Path(__file__).read_bytes()
    data["SHA256SUMS"] = "".join(digest(data[k])+"  "+k+"\n" for k in sorted(data)).encode()
    with zipfile.ZipFile(opt.pack,"x") as out:
        for k in sorted(data):
            out.writestr(zipfile.ZipInfo(k), data[k])
    with zipfile.ZipFile(opt.pack) as check:
        assert sorted(check.namelist()) == sorted(data)
        assert all(check.read(k) == data[k] for k in data)
print(body.decode(), end="")
