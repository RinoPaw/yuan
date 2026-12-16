#!/usr/bin/env python3
"""List every vector-exp last-bit exception and group by exact integer input.
Run after l2_oracle.py. CSV files are derived artifacts, no simulation.
"""
import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path

import numpy as np
import zstandard as zstd
from l2_oracle import ACC, D, LN2, MODELS, RECORD


def audit(model, native, out):
    raw = json.loads((out/(model+".oracle.json")).read_text())
    assert raw["per_key"] == "PASS"
    by_class = Counter()
    n = 0
    rows = 0
    counts = {"EQ": 0, "DR": 0}
    probability_tails = {"EQ": 0, "DR": 0}
    maxima = {"acc_ULP": 0, "p_ULP": 0, "acc_abs": 0., "p_abs": 0.}
    digest = hashlib.sha256()
    path = out/(model+".roundoff_keys.csv")
    with zstd.open(native/(model+".records.zst"), "rb") as f, path.open("w", newline="") as fw:
        csv_out = csv.writer(fw, lineterminator="\n")
        csv_out.writerow(["source", "key", "bath", "q", "dE", "dK", "work", "simd_minus_native_acc_ulp", "simd_minus_native_p_ulp"])
        while data := f.read(RECORD.itemsize*262144):
            digest.update(data)
            r = np.frombuffer(data, dtype=RECORD)
            n += len(r)
            for b in ("EQ", "DR"):
                v = r["dE"].astype(np.int16) - r["work"+b]
                k = r["dK"]
                acc = ACC[v+160, k+4]
                p = (r["q"]/D)*acc
                # Compare each binary64 bit, including the per-key rate.
                assert np.array_equal(acc.view("<u8"), r["acc"+b].view("<u8"))
                assert np.array_equal(p.view("<u8"), r["p"+b].view("<u8"))
                av = np.exp(-np.maximum(0, v/20 + k*LN2))
                pv = (r["q"]/D)*av
                counts[b] += int(np.count_nonzero(acc != av))
                probability_tails[b] += int(np.count_nonzero(p != pv))
                # Positive finite FP values: ULP distance equals bit-index difference.
                where = np.flatnonzero((acc != av) | (p != pv))
                if not len(where):
                    continue
                da = av[where].view("<i8") - acc[where].view("<i8")
                dp = pv[where].view("<i8") - p[where].view("<i8")
                maxima["acc_ULP"] = max(maxima["acc_ULP"], int(max(abs(da))))
                maxima["p_ULP"] = max(maxima["p_ULP"], int(max(abs(dp))))
                maxima["acc_abs"] = max(maxima["acc_abs"], float(max(abs(av[where]-acc[where]))))
                maxima["p_abs"] = max(maxima["p_abs"], float(max(abs(pv[where]-p[where]))))
                rows += len(where)
                for j, x, y in zip(where, da, dp):
                    rec = r[j]
                    category = (b, rec["q"], rec["dE"], rec["dK"], rec["work"+b], x, y)
                    by_class[category] += 1
                    csv_out.writerow([rec["x"], rec["key"], *category])
    assert n == raw["legal"]
    assert digest.hexdigest() == raw["native_records_sha256"] == raw["python_records_sha256"]
    assert all(counts[b] == raw["simd_vs_scalar_count_"+b] for b in ("EQ","DR"))
    assert maxima["acc_abs"] <= 2e-15 and maxima["p_abs"] <= 2e-15
    with (out/(model+".roundoff_classes.csv")).open("w", newline="") as fw:
        w = csv.writer(fw, lineterminator="\n")
        w.writerow(["bath", "q", "dE", "dK", "work", "simd_minus_native_acc_ulp", "simd_minus_native_p_ulp", "n"])
        for c, count in sorted(by_class.items()):
            w.writerow([*c, count])
    report = dict(model=model, scalar_nonidentical=0, events=n, acc_vector_tails=counts,
                  p_vector_tails=probability_tails, max_difference=maxima, rows=rows,
                  classes=len(by_class), keys_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    print(json.dumps(report, sort_keys=True), flush=True)
    (out/(model+".roundoff.json")).write_text(json.dumps(report, indent=2, sort_keys=True)+"\n")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--native", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    for name in MODELS:
        audit(name, args.native, args.out)

