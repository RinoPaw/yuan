#!/usr/bin/env python3
"""Read existing E4 checkpoints/acceptances; integrate ideal boundary exchange by occupancy.
No dynamics or RNG reconstruction. Only material labels, not bond legality, are replayed.
"""
import argparse
import hashlib
import itertools
import math
from pathlib import Path

L = 8
SIZE = L * L
T = 1000000
MANIFEST_BLOB = "641e263ef8a4ceb53e681ee8f5b06e9bcbbe996e"
BOUNDARY = tuple(i for i in range(SIZE) if min(i//L, L-1-i//L, i%L, L-1-i%L) == 0)
BOUNDARY_SET = set(BOUNDARY)
Q = 1 / (SIZE * 8 * 7)
STEP = (1, -L, -1, L)
NODE_NEIGHBORS = tuple(tuple(i+d for d, ok in zip(STEP, (i%L<L-1, i>=L, i%L>0, i<SIZE-L)) if ok)
                       for i in range(SIZE))
AFFECTED = tuple(tuple(j for j in (i, *NODE_NEIGHBORS[i]) if j in BOUNDARY_SET) for i in range(SIZE))
CATEGORY = (0,) + (1,)*8 + (2, 3)
INPUT = (1, 2, 3, 4, 9, 10)

def require(ok, msg):
    if not ok:
        raise ValueError(msg)

def check_manifest(root):
    data = (root / "SHA256SUMS").read_bytes()
    ref = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
    require(ref == MANIFEST_BLOB, "manifest differs from 931b8a9")
    sums = {name: checksum for checksum, name in (line.split() for line in data.decode().splitlines())}
    require(len(sums) == 192, "manifest cardinality")
    return sums

def sha256_file(p):
    h = hashlib.sha256()
    with p.open("rb") as f:
        while chunk := f.read(1048576):
            h.update(chunk)
    return h.hexdigest()

def run_chain(root, arm, rep):
    prefix = root / f"e4/a{arm}_{rep}"
    pos = [0] * SIZE
    anchor_key = [0] * SIZE
    last = [0] * SIZE
    exposure = [0] * 16
    n_f = n_w = i_f = o_f = i_w = o_w = c = count = prev = 0
    state_checkpoints = 0
    with prefix.with_suffix(".physical").open("rt") as check, prefix.with_suffix(".trace").open("rt") as stream:
        row = check.readline().split(None, 43)
        def validate():
            stamp = int(row[0])
            require(stamp == 5000*state_checkpoints, f"{prefix}: checkpoint ordinal")
            require(list(map(lambda x: int(x,16), row[1][:SIZE])) == pos, f"{prefix}: occupancy @ {stamp}")
            require((int(row[6]), int(row[7]), int(row[14]), int(row[15]), int(row[17]), int(row[24])) ==
                    (n_f, n_w, i_f-o_f, i_w-o_w, c, count), f"{prefix}: checkpoint ledgers @ {stamp}")
        for line in stream:
            t, slot, i, o, u = map(int,line.split())
            require(prev < t <= T, f"{prefix}: event order")
            while row and int(row[0]) < t:
                validate()
                state_checkpoints += 1
                row = check.readline().split(None,43)
            prev = t
            count += 1
            x = pos[i]
            if slot == 0:
                j = i + STEP[o]
                change = ((i, pos[j]),(j, x))
            elif slot == 1:
                change = ((i, x-(x-1)%4+o),)
            elif slot == 2:
                change = ((i, x+4 if x<=4 else x-4),)
            elif slot == 3:
                j = i + STEP[o]
                forward = x<=4
                change = ((i,x+4),(j,10)) if forward else ((i,x-4),(j,9))
                dc = 1 if forward else -1
                c += dc; n_f -= dc; n_w += dc
            elif slot == 4:
                require(i in BOUNDARY_SET, f"{prefix}: non-boundary exchange")
                new = 0 if o==6 else INPUT[o]
                i_f += new==9; o_f += x==9
                i_w += new==10; o_w += x==10
                n_f += (new==9)-(x==9)
                n_w += (new==10)-(x==10)
                change = ((i,new),)
            elif slot == 5:
                j,k = i+STEP[o//4],i+STEP[o%4]
                forward = x<=4
                change = ((i,10),(j,0),(k,x+4)) if forward else ((i,pos[k]-4),(j,9),(k,0))
                dc = 1 if forward else -1
                c += dc; n_f -= dc; n_w += dc
            elif slot == 6:
                continue
            else:
                raise ValueError(f"{prefix}: bad slot {slot}")
            affected = set()
            for j,new in change:
                if CATEGORY[pos[j]] != CATEGORY[new]:
                    affected.update(AFFECTED[j])
                pos[j] = new
            for j in affected:
                exposure[anchor_key[j]] += t - last[j]
                last[j] = t
                anchor_key[j] = (4*CATEGORY[pos[j]] +
                                 sum(CATEGORY[pos[k]]==1 for k in NODE_NEIGHBORS[j]))
        while row:
            validate()
            state_checkpoints += 1
            row = check.readline().split(None,43)
    for j in BOUNDARY:
        exposure[anchor_key[j]] += T - last[j]
    x_f, x_w = i_f-o_f, i_w-o_w
    j = x_f-x_w
    require(state_checkpoints == 201 and sum(exposure) == len(BOUNDARY)*T and
            x_f-n_f == c == n_w-x_w and j+n_w-n_f == 2*c, f"{prefix}: final closure")
    def hazards(bath):
        n0 = exposure[:4]; nf = exposure[8:12]; nw = exposure[12:]
        return (
            Q*sum(n0),
            Q*sum(nw[m]*(1 if bath else math.exp(-(10+2*m)/20)) for m in range(4)),
            Q*sum(nf[m]*math.exp(-((24 if bath else 6)+2*m)/20) for m in range(4)),
            Q*sum(n0[m]*(math.exp(-(8-2*m)/20) if bath else 1) for m in range(4)))
    eq, drive = hazards(0), hazards(1)
    mu_eq, mu_drive = (h[0]+h[1]-h[2]-h[3] for h in (eq,drive))
    hi = Q*(sum(exposure[0:4])+sum(exposure[12:16]))
    lo = Q*(sum(exposure[0:4])+sum(exposure[8:12]))
    require(abs(drive[0]+drive[1]-hi) < 1e-10 and mu_drive >= mu_eq, f"{prefix}: bad compensation")
    return (i_f,o_f,i_w,o_w,n_f,n_w,c,j,mu_eq,mu_drive,hi,lo)

HEAD = "I_F O_F I_W O_W dF dW C J mu_EQ mu_DRIVE plus_ceiling minus_ceiling".split()

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source",type=Path,help="directory holding 931b8a9 SHA256SUMS and e4/")
    args = ap.parse_args()
    root = args.source
    sums = check_manifest(root)
    all_pairs = [(arm,rep) for arm in range(6) for rep in range(8)]
    min_pair = [(arm,0) for arm in (0,1)]
    def names(arm,rep):
        return [f"e4/a{arm}_{rep}.{ext}" for ext in ("physical","trace")]
    selected = all_pairs if all((root/name).is_file() for arm,rep in all_pairs for name in names(arm,rep)) else min_pair
    for arm,rep in selected:
        for name in names(arm,rep):
            require(sha256_file(root/name) == sums[name],f"{name}: raw bytes")
    print(f"locked files={2*len(selected)} chains={len(selected)} clocks=(0,{T}]")
    print("arm rep " + " ".join(HEAD))
    aggregate = {}
    for arm, group in itertools.groupby(selected,lambda pair: pair[0]):
        values=[]
        for _,rep in group:
            row=run_chain(root,arm,rep)
            print(arm,rep,*row[:8],*(f"{v:.9f}" for v in row[8:]))
            values.append(row)
        aggregate[arm] = tuple(sum(col)/len(values) for col in zip(*values))
    print("arm mean " + " ".join(HEAD))
    for arm,a in aggregate.items():
        print(arm,"mean",*(f"{v:.9f}" for v in a))
    print("model dJ direct occupancy residual dC stock_term decomposition_error")
    for arm in (0,2,4):
        if arm not in aggregate:
            continue
        e,d = aggregate[arm],aggregate[arm+1]
        d_j = d[7]-e[7]
        direct = .5*((d[9]-d[8])+(e[9]-e[8]))
        state = .5*((d[8]-e[8])+(d[9]-e[9]))
        residual = (d[7]-d[9])-(e[7]-e[8])
        d_c = d[6]-e[6]
        stock = (d[5]-d[4])-(e[5]-e[4])
        closure = max(abs(d_j-direct-state-residual),abs(2*d_c-d_j-stock))
        require(closure < 1e-8, "decomposition closure")
        print(arm//2,*(f"{v:.9f}" for v in (d_j,direct,state,residual,d_c,stock,closure)))

if __name__ == "__main__":
    main()
