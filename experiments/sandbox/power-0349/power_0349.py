#!/usr/bin/env python3
"""ORCH-0349: archive-only paired precision arithmetic. No kernel or RNG."""
import base64
import gzip
import hashlib
import json
from collections import Counter, defaultdict
from decimal import Decimal as D, ROUND_HALF_UP
from fractions import Fraction as F
from math import ceil, sqrt
from pathlib import Path
from statistics import mean, stdev

ARCHIVE = Path(__file__).resolve().parents[1] / "s2-finite-bath"
SHA = "4b8addffb8f9ff905e84ec2dd77848ff0d12b2f9f8e6b9c61f0986c2bd1c3e1b"
BASE = 8
PAIR_SE = ("1.156627", "0.698401")
DELTA = ("0.949860", "1.506805", "0.5")
ARM_SE = (("0.812840", "1.319114"), ("0.985120", "0.972316"))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def source_lock():
    raw = gzip.decompress(base64.b64decode((ARCHIVE / "first-batch.jsonl.gz.b64").read_bytes()))
    require(hashlib.sha256(raw).hexdigest() == SHA, "archive digest diverged")
    count = Counter()
    occupied = defaultdict(lambda: [0, 0])
    eligible_out = Counter()
    ends = Counter()
    for line in raw.splitlines():
        i, arm, tick, _, _, _, _, _, label, sign, decision, pre, _, _, _, end = json.loads(line)
        key = (i, arm)
        count[key] += 1
        require(tick == count[key], "ticket order")
        for f in (0, 1):
            occupied[key][f] += pre[f]  # every ticket, including nulls/invalid/rejections
        if end != "capacity-censor" and label in ("X:out", "Y:out") and sign == 1:
            require(decision == "accepted", "an outward opportunity in this archive was rejected")
            eligible_out[i, arm, label] += 1
        if end:
            ends[end] += 1
    expected = {(i, arm) for i in range(BASE) for arm in ("mutual", "weak")}
    require(set(count) == expected and set(count.values()) == {1024}, "sample frame")
    require(sum(count.values()) == 16384 and ends == {"full-window": 16}, "legacy windows")
    passes = sum(all(eligible_out[i, a, k] >= 20 for a in ("mutual", "weak")
                     for k in ("X:out", "Y:out")) for i in range(BASE))
    require(passes == 0, "legacy opportunity gate")
    for f in (0, 1):
        m, w = ([F(100 * occupied[i, arm][f], 32 * count[i, arm]) for i in range(BASE)]
                for arm in ("mutual", "weak"))
        diffs = [u - v for u, v in zip(m, w)]
        fmt = lambda x: f"{float(x):.6f}"
        require(tuple(fmt(stdev(v) / sqrt(BASE)) for v in (m, w)) == ARM_SE[f], "arm SE")
        require(fmt(stdev(diffs) / sqrt(BASE)) == PAIR_SE[f], "paired SE")
        require(fmt(abs(mean(diffs))) == DELTA[f], "legacy absolute difference")
    require(f"{float((F(47,88)-F(1,2))*100/3):.6f}" == "1.136364", "reference target")


def minimum(variance, delta, z):
    """Exact ceiling: n*z-independent variance threshold, all quantities in pp."""
    return ceil(F(z)**2 * variance / F(delta)**2)


def paired_variance(se):
    return BASE * F(se)**2


def multiplier(n):
    q = D(n) / D(BASE)
    return str(q.quantize(D(1).scaleb(q.adjusted()-3), rounding=ROUND_HALF_UP))


def main():
    source_lock()
    print(f"archive_sha256={SHA} tickets=16384 full=16 crossing=0 passing_pairs=0/8")
    for family, se in zip("XY", PAIR_SE):
        print(f"{family} SD_diff = {se} * sqrt(8) = {D(se)*D(BASE).sqrt():.12f} pp")
        for d in DELTA:
            for z in (2, 3):
                n = minimum(paired_variance(se), d, z)
                print(f"{family} delta={d} z={z} n={n} times_8_pairs={multiplier(n)}")
    for label, variance in (("literal_SD_1.32", F("1.32")**2),
                            ("if_1.32_were_SE8", paired_variance("1.32")),
                            ("single_arm_SE8_only", paired_variance(ARM_SE[0][1]))):
        n = minimum(variance, "0.5", 3)
        print(f"{label} delta=0.5 z=3 n={n} times_8_pairs={multiplier(n)}")


if __name__ == "__main__":
    main()
