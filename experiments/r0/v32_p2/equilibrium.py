"""L2 V3.2 reference kernels, stationary currents and conditional EQ calibration.

Run after reference.py. Rates and currents use one proposal as the time unit.
All channels retain their individual reverse indices for entropy accounting.
"""
import os
for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
                 "BLIS_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[variable] = "1"

import json
import math
from pathlib import Path
import sys

import numpy as np
import scipy
from scipy.sparse import csr_matrix, diags
from scipy.sparse.linalg import eigsh


DENOM = 8 * 4 * 84
STRIDE = 50_000
RETAINED = 8_000


def require(condition, label):
    if not condition:
        raise ValueError(label)


def load_vectors(path):
    with np.load(path, allow_pickle=False) as f:
        # Promote small signed and unsigned integer types before taking differences.
        return {k: v.astype(np.int64, copy=False) if v.dtype.kind in "iu" else v
                for k, v in f.items()}


def normalized(log_weights):
    masses = np.exp(log_weights - log_weights.max())
    return masses / masses.sum()


def gibbs(s, report):
    n = s["n"]
    zero = np.flatnonzero(s["mask"] == 0)
    require(len(n) == 43553 and np.array_equal(n[zero], np.arange(14641)),
            "lifted state coverage")
    log_site = (-s["E"] - 20*s["M"] + 6*(s["F"] + s["W"])) / 20
    site = normalized(log_site[zero])
    # Every eligible contact admits two labels. The +K log(2) in H cancels
    # this multiplicity in the projection, irrespective of the kinetic law.
    pi = normalized(log_site - s["K"] * math.log(2))
    err = np.abs(np.bincount(n, weights=pi) - site)
    report.update(states=len(pi), pi_min=float(pi.min()),
                  projection_max=float(err.max()), projection_L1=float(err.sum()))
    require(err.max() <= 1e-12 and err.sum() <= 1e-12, "Gibbs projection")
    return pi, site


def kernel(size, src, dst, rates):
    mass = np.bincount(src, weights=rates, minlength=size)
    require(mass.max() <= 1 and rates.min() > 0, "invalid rate support")
    p = csr_matrix((rates, (src, dst)), shape=(size, size)) + diags(1 - mass)
    require(np.max(np.abs(np.asarray(p.sum(axis=1)) - 1)) <= 1e-12,
            "transition row sums")
    return p.tocsr()


def stationary(p, initial, report):
    pt = p.T.tocsr()
    x = initial.copy()
    for it in range(100, 100_001, 100):
        for _ in range(100):
            x = pt @ x
        x /= x.sum()
        residual = float(np.abs(pt @ x - x).sum())
        report.update(iterations=it, stationary_L1=residual)
        if residual <= 1e-11:
            require(x.min() > 0, "DRIVE stationary support")
            return x
    raise ValueError("DRIVE stationary solve did not converge")


def calibrate(p, pi, report):
    residual = float(np.abs(p.T @ pi - pi).sum())
    root = np.sqrt(pi)
    sim = diags(root) @ p @ diags(1 / root)
    asymmetry = float(np.max(np.abs((sim - sim.T).data), initial=0))
    minimum = float(p.diagonal().min())
    report.update(stationary_L1=residual, min_diagonal=minimum,
                  similarity_asymmetry=asymmetry)
    require(residual <= 1e-12 and asymmetry <= 1e-12 and minimum >= .5,
            "EQ stationary/reversibility/laziness")
    # A deterministic non-symmetric start avoids accidental orthogonality
    # to a slow spatial mode. This vector never enters any physical run.
    start = np.random.default_rng(3200).standard_normal(len(pi))
    eig, vec = eigsh((sim + sim.T) * .5, k=2, which="LA", v0=start,
                     ncv=40, tol=1e-12, maxiter=10000)
    error = float(np.linalg.norm(sim @ vec - vec * eig, axis=0).max())
    gap = 1 - float(eig.min())
    report.update(eigenvalues=eig.tolist(), max_eigen_residual=error, gap=gap)
    require(abs(eig.max() - 1) < 1e-9 and 0 < gap <= 1 and error < 1e-9,
            "EQ eigenpairs")
    # Numerical half-gap envelope only, not a certified gap lower bound.
    tv = .5 / math.sqrt(float(pi.min())) * math.exp(STRIDE * math.log1p(-gap/2))
    report.update(conditional_tv_per_sample=tv)
    return tv


def currents(s, c, rates, pi, drive, report):
    src, dst, a = c["src"], c["dst"], c["a"]
    flux = pi[src] * rates
    reverse = flux[c["rev_i"]]
    # Sum over directed channels. Opposite terms combine to (J+ - J-) log(J+/J-).
    ep = float(flux @ np.log(flux / reverse))
    work = float(flux @ c["w"]) / 20
    delta = {k: s[k][dst] - s[k][src] for k in ("M", "F", "W", "A", "B")}
    chem = (a == 3) | (a == 5) | (a == 7)
    net = float(flux[chem] @ delta["W"][chem])
    species = {k: float(flux @ v) for k, v in delta.items()}
    bath = {k: float(flux[a == 4] @ delta[k][a == 4]) for k in ("M", "F", "W")}
    changes = {}
    for kind, slot in (("passive", 6), ("coupled", 7)):
        for action, sign in (("birth", 1), ("death", -1)):
            changes[kind + "_" + action] = float(flux[(a == slot) & (delta["B"] == sign)].sum())
    balance = max(*(abs(x) for x in species.values()), abs(bath["F"] - net),
                  abs(bath["W"] + net), abs(bath["M"]))
    report.update(mean={k: float(pi @ s[k]) for k in ("M", "F", "W", "A", "K", "B")},
                  gross_per_slot=np.bincount(a, weights=flux, minlength=8).tolist(),
                  gross_conversion=float(flux[chem].sum()), net_conversion=net,
                  species_drift=species, bath_currents=bath, max_balance_error=balance,
                  bond_currents=changes, work_kBT=work, entropy_production=ep,
                  ep_work_error=abs(ep - work))
    require(abs(ep - work) <= 1e-8 and balance <= 1e-8, "currents or entropy")
    if drive:
        require(net > 0 and work > 0 and ep > 0, "DRIVE direction")
    else:
        require(max(abs(net), abs(work), abs(ep)) <= 1e-12, "EQ net currents")


def evaluate(out, result):
    s = load_vectors(out / "states.npz")
    pi, site = gibbs(s, result)
    np.save(out / "pi_eq.npy", pi)
    tv_bounds = []
    for drive, bath in enumerate(("EQ", "DRIVE")):
        c = load_vectors(out / f"ref_{drive}.npz")
        src, dst, rev = c["src"], c["dst"], c["rev_i"]
        require(np.array_equal(rev[rev], np.arange(len(src))) and
                np.array_equal(src[rev], dst) and np.array_equal(c["a"][rev], c["a"]) and
                np.array_equal(c["q"][rev], c["q"]), "reverse channel indices")
        require(np.bincount(src, weights=c["q"]).max() <= DENOM, "proposal mass")
        target = (c["w"] - c["de"]) / 20 - c["dk"] * math.log(2)
        result[bath] = {"channels": len(src)}
        if drive:
            # Recover the earlier Rbase (no bits) site-level comparator. Empty
            # masks allow every old slot 0..5 channel. Drop K from acceptance.
            keep = (s["mask"][src] == 0) & (c["a"] < 6)
            log_mh = (c["w"][keep] - c["de"][keep]) / 20
            p0 = kernel(len(site), s["n"][src[keep]], s["n"][dst[keep]],
                        c["q"][keep] / DENOM * np.exp(np.minimum(0, log_mh)))
            base = stationary(p0, site, result[bath].setdefault("Rbase", {}))
            np.save(out / "pi_drive_rbase_site.npy", base)
        for arm, field in (("uniform", "pu"), ("context", "pc")):
            stats = result[bath][arm] = {}
            require(np.all((c[field] > 0) & (c[field] <= 1)), "acceptance")
            rates = c["q"] / DENOM * c[field]
            error = float(np.abs(np.log(rates / rates[rev]) - target).max())
            stats["max_log_ratio_error"] = error
            require(error <= 1e-12, "local detailed balance")
            p = kernel(len(pi), src, dst, rates)
            if drive:
                prob = stationary(p, pi, stats)
                np.save(out / f"pi_drive_{arm}.npy", prob)
                site_mass = np.bincount(s["n"], weights=prob)
                stats["site_TV_vs_Rbase"] = float(.5 * np.abs(site_mass - base).sum())
            else:
                prob = pi
                tv_bounds.append(calibrate(p, pi, stats))
            currents(s, c, rates, prob, drive, stats)
            print(bath, arm, "stationarity L1", stats["stationary_L1"], flush=True)
        if not drive:
            # Worst-arm union bound does not assume independence between arms.
            total = RETAINED * max(tv_bounds)
            result.update(stride=STRIDE, total_samples=RETAINED,
                          conditional_tv_union_bound=total)
            require(total < 1e-8, "conditional TV envelope")


if __name__ == "__main__":
    output = Path(sys.argv[1]).resolve(strict=True)
    summary = {"status": "FAIL", "pass": False, "numpy": np.__version__,
               "scipy": scipy.__version__}
    try:
        evaluate(output, summary)
        summary.update(status="PASS", **{"pass": True})
    except Exception as exc:
        summary["failure"] = repr(exc)
        raise
    finally:
        (output / "equilibrium.json").write_text(
            json.dumps(summary, indent=2, allow_nan=False) + "\n", encoding="utf-8")
