#!/usr/bin/env python3
"""Read-only E4 inventory and spontaneous-deactivation decomposition. No engine or sampling."""
from pathlib import Path
import hashlib, sys

def check(c, msg):
    if not c:
        raise ValueError(msg)

def read_ref(path, blob):
    data = path.read_bytes()
    check(hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest() == blob, str(path))
    return data.decode().splitlines()

def split(net, gross, tag):
    check(gross >= abs(net) and (gross-net) % 2 == 0, tag)
    return (gross+net)//2, (gross-net)//2

def main(root, report):
    manifest = read_ref(root/"SHA256SUMS", "641e263ef8a4ceb53e681ee8f5b06e9bcbbe996e")
    expected = {name:sha for sha,name in map(str.split, manifest)}
    check(len(expected)==len(manifest)==192, "manifest length")
    lines = read_ref(report, "02b542696d2212520b7706d86453ac1530abae8c")
    old = {(int(a[0]),int(a[1])):int(a[8]) for a in map(str.split,lines[2:50])}
    check(len(old)==48, "prior table")
    headings = "A_end C S reverse2_net fuel_plus fuel_minus S_plus S_minus"
    means = []
    history = []
    for arm in range(6):
        endpoints = []
        for rep in range(8):
            rel = f"e4/a{arm}_{rep}.physical"
            data = (root/rel).read_bytes()
            check(hashlib.sha256(data).hexdigest()==expected[rel], rel)
            rows = data.splitlines()
            check(len(rows)==201, rel)
            prev=(0,)*4
            for k,row in enumerate(rows):
                r=row.split()
                tag=f"{rel}:{k}"
                check(len(r)==356 and int(r[0])==5000*k and len(r[1])==176, tag)
                x=[int(chr(b),16) for b in r[1][:64]]
                if k==0:
                    check(set(r[1])=={48} and int(r[24])==0,tag)
                A=sum(5<=z<=8 for z in x)
                C,S=int(r[17]),int(r[18])
                gross2,gross35=int(r[36]),int(r[37])+int(r[39])
                check(A==int(r[8])==C+S and int(r[16])==0,tag)
                check(x.count(9)==int(r[6])==int(r[14])-C and
                      x.count(10)==int(r[7])==int(r[15])+C,tag)
                val=split(C,gross35,tag)+split(S,gross2,tag)
                check(all(a>=b for a,b in zip(val,prev)),tag)
                if k==0:
                    check(val==prev,tag)
                prev=val
            check(C==old[arm,rep],rel+" prior C")
            out=(A,C,S,-S)+val
            endpoints.append(out)
            history.append((arm,rep)+out)
        means.append(tuple(sum(xs)/8 for xs in zip(*endpoints)))
    print("physical=48 checkpoints=9648 signed+gross=ok endpoints_match_9218e86=48")
    print("arm rep",headings)
    for row in history:
        print(*row)
    print("arm mean",headings)
    for arm,m in enumerate(means):
        print(arm,"mean",*m)
    print("model D-E",headings,"lower_reverse2_net")
    for m in range(3):
        d=tuple(b-a for a,b in zip(means[2*m],means[2*m+1]))
        check(d[3]==d[1]-d[0] and d[3]>=d[1]-64,"D-E")
        print(("A","A2","A3")[m],"D-E",*d,d[1]-64)

if __name__=="__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv)>2 else
         Path(__file__).with_name("BOUNDARY_BATH_DECOMPOSITION.txt"))
