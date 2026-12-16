#!/usr/bin/env python3
"""Read only the original A EQ retained samples. No engine, RNG, or writes."""
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from sys import argv
from zipfile import ZipFile

ZIP_HASH = "92f649d522c1085c76ec3f3090df7881be8170dd3d770a1f59fecc40b504191f"
SOURCE = {
    "calibration/cal_sampler.cpp": "8ad4428e6e92867f5385a104453c46c55ecb3ffcbd8a798f88c6c329b59b0e56",
    "calibration/quotient.cpp": "4f41f140e62f9bf0a68bacdb34b89af48888a311ddcf4152156e6af9b30c8975",
}
EDGES = ((0, 1, 0), (0, 2, 3), (1, 3, 3), (2, 3, 0))
SAMPLES = [f"calibration/chains/m0_k{k}.samples" for k in range(8)]

def checked_read(z, name):
    if z.namelist().count(name) != 1:
        raise ValueError(f"missing or ambiguous member {name}")
    return z.read(name)

def read_archive(path):
    with path.open("rb") as f:
        h = sha256()
        while block := f.read(1 << 20):
            h.update(block)
    if h.hexdigest() != ZIP_HASH:
        raise ValueError("reference ZIP mismatch")
    with ZipFile(path) as z:
        for name, expected in SOURCE.items():
            if sha256(checked_read(z,name)).hexdigest() != expected:
                raise ValueError(f"source mismatch: {name}")
        sums = {}
        manifest = checked_read(z,"calibration/SHA256SUMS")
        for line in manifest.decode("ascii").splitlines():
            sha, name = line.split(maxsplit=1)
            if name in SAMPLES:
                if name in sums:
                    raise ValueError(f"ambiguous hash: {name}")
                sums[name] = sha
        for name in SAMPLES:
            data = checked_read(z, name)
            if sha256(data).hexdigest() != sums[name]:
                raise ValueError(f"sample hash failure: {name}")
            rows = [tuple(map(int,line.split())) for line in data.decode("ascii").splitlines()]
            if [t for t,_ in rows] != [5_000_000+125_000*j for j in range(1,501)]:
                raise ValueError(f"sample chronology failure: {name}")
            yield rows

def decode(x):
    if not 0 <= x < 2**32:
        raise ValueError("packed bounds")
    s = tuple((x >> (4*i)) & 15 for i in range(4))
    b = tuple((x >> (16+4*i)) & 15 for i in range(4))
    if max(s) > 10 or max(b) > 9:
        raise ValueError("invalid nibble")
    ports = [set() for _ in range(4)]
    for e,(i,j,direction) in enumerate(EDGES):
        if not b[e]:
            continue
        if (not 1 <= s[i] <= 8 or not 1 <= s[j] <= 8
            or (s[i]-1)%4 == direction or (s[j]-1)%4 == (direction+2)%4):
            raise ValueError("bound edge lacks geometric contact")
        pi,pj = divmod(b[e]-1,3)
        for node,port in ((i,pi),(j,pj)):
            if port in ports[node] or port >= 2+(s[node]>=5):
                raise ValueError("occupied twice or over capacity")
            ports[node].add(port)
    return s, b, ports

def clean_negative(s,b):
    """Reassign to 0,1 at each node, with incident edge number as ordering."""
    x = sum(v << (4*i) for i,v in enumerate(s))
    next_port = [0]*4
    for k,(i,j,_) in enumerate(EDGES):
        if b[k]:
            x |= (1+3*next_port[i]+next_port[j]) << (16+4*k)
            next_port[i] += 1
            next_port[j] += 1
    clean_s,clean_b,clean_ports = decode(x)
    if clean_s != s or tuple(map(bool,clean_b)) != tuple(map(bool,b)):
        raise ValueError("negative fixture changed the physical projection")
    return clean_ports

def tally(s, ports, n, hit):
    for node,st in enumerate(s):
        d = len(ports[node])
        if 5 <= st <= 8 and d in (1,2):
            n[d] += 1
            hit[d] += 2 in ports[node]

def rows(kind, chain, n, hit):
    for d in (1,2):
        e = Fraction(d*n[d],3)
        drift = f"{100*float(Fraction(hit[d],n[d])-Fraction(d,3)):+.6f}" if n[d] else "NA"
        print(kind,chain,d,hit[d],n[d],str(e),drift,sep=",")

def main():
    n_all, hit_all = Counter(), Counter()
    n_neg_all, neg_all = Counter(), Counter()
    print("kind,chain,degree,occupied,active_bound_endpoints,expected_ideal,delta_pp")
    for chain, seq in enumerate(read_archive(Path(argv[1]))):
        n,hit,n_neg,neg = [Counter() for _ in range(4)]
        for _, x in seq:
            s,b,p = decode(x)
            tally(s,p,n,hit)
            tally(s,clean_negative(s,b),n_neg,neg)
        if n_neg != n or any(neg.values()):
            raise ValueError("negative fixture inconsistent")
        rows("original",chain,n,hit)
        n_all.update(n); hit_all.update(hit)
        n_neg_all.update(n_neg); neg_all.update(neg)
    if chain != 7:
        raise ValueError("missing chains")
    rows("original","all",n_all,hit_all)
    rows("forced_0_1","all",n_neg_all,neg_all)

if __name__ == "__main__":
    main()
