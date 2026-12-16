"""Independent closure of the integer census, not a second dynamics engine.

Usage: python3 check_template_counts.py template_read_domain.txt
No native code, imports of the candidate enumerator, RNG, or trajectories.
"""
import sys
from itertools import permutations, product
from math import comb, perm
from pathlib import Path

if not __debug__:
    raise RuntimeError("enable assertions")

def census(L, model):
    cp, ca = [(2,3), (2,2), (3,3)][model]
    H = 3*(cp+ca)
    # Coordinates are complex, positive imaginary axis points north.
    step = [1,1j,-1,-1j]
    grid = {x+1j*y for x,y in product(range(L),repeat=2)}
    hood = {p:{p+d for d in step}&grid for p in grid}
    # label = (available port count, blocked direction); three nonmaterials
    colors = [(c,d) for c in (cp,ca) for d in step] + [(0,0)]*3
    # Given u distinct exterior cells and n of them eligible to carry a
    # spoke, choose b occupied directions and inject b distinct port labels.
    def count(n,c,u,weighted=True):
        return sum(comb(n,b)*perm(c,b)*(H**b*11**(u-b) if weighted else 1)
                   for b in range(min(n,c)+1))

    def profiles(n,c,low=0):
        return sum(comb(c,b) for b in range(low,min(n,c)+1))

    # Unordered single-star and primitive checks.
    raw = legal = words = ok = pbad = a3 = a2free = 0
    E = sum(len(h) for h in hood.values())//2
    for i in grid:
        u = len(hood[i])
        raw += 11*110**u
        words += 11*4**u
        for c,d in colors:
            n = u-int(i+d in hood[i])
            legal += count(n,c,u)
            ok += count(n,c,u,False)
        if model == 0:
            pbad += 4*comb(u,3)*3**3
            for d in step:
                n = u-int(i+d in grid)
                if n>=3:
                    a3 += comb(n,3)*6*H**3*11**(u-3)
                if n>=2:
                    a2free += comb(n,2)*2*H**2*11**(u-2)
    stars = [raw,legal,raw-legal,121*9*E,H**2*E,words,ok,pbad,a3,a2free,2*a2free]
    rows = [[0]*11 for _ in range(8)]
    overlaps = 0

    def add(t,core,p=None,c=0,d=0,newc=0,newd=0):
        nonlocal overlaps
        # Only for exact syntactic matches, not rejected core colors.
        w = rows[t]
        w[1] += 1
        ext = set().union(*(hood[k] for k in core))-core
        u = len(ext)
        if t==5 and sum(len(hood[k]-core) for k in core)>u:
            overlaps += 1
        open_dirs = {k-p for k in hood[p]-core} if p is not None else set()
        n, allowed = len(open_dirs-{d}),len(open_dirs-{d,newd})
        w[2] += 11**u*10**len(open_dirs)
        w[3] += count(n,c,u)
        w[5] += count(allowed,min(c,newc),u)
        w[7] += count(n,c,u,False)
        w[8] += count(allowed,min(c,newc),u,False)
        w[10] += u*10
    for i in grid:
        # Count all core assignments (missing cells have a single sentinel).
        for t in (0,3):
            rows[t][0] += len(hood[i])*121+(4-len(hood[i]))*11
        rows[1][0] += 44
        rows[2][0] += 11
        rows[4][0] += 77
        for c,d in colors[:8]:
            for target in set(step)-{d}:
                add(1,{i},i,c,d,c,target)
            add(2,{i},i,c,d,min(cp,ca),d)
        if len(hood[i])<4:
            for _ in range(8):   # six insertions + two F/W removals
                add(4,{i})
            for d in step:
                add(4,{i},i,cp,d)
        for j in hood[i]:
            for c,d in colors[:8]:
                add(0,{i,j},i,c,d)
                add(3,{i,j},i,c,d,min(cp,ca),d)
            for _ in (9,10):
                add(0,{i,j})
        for f,v in permutations(step,2):
            j,k=i+f,i+v
            rows[5][0] += 11**(1+(j in grid)+(k in grid))
            if j in grid and k in grid:
                for d in step:
                    add(5,{i,j,k},i,cp,d)
                    add(5,{i,j,k},k,ca,d)
    for w in rows[:6]:
        w[4] = w[2]-w[3]
        w[6] = w[3]-w[5]
        w[7] += w[0]-w[1]+w[10]
        w[8] += w[10]
        w[9] = w[8]
    rows[7][7] = 11*L*L

    # Two stars: for a present bridge there are c choices of the fixed
    # occupied central port, then c-1 choices remain before spoke placement.
    # Vacant bridge + birth key and occupied bridge + death key are bijective.
    full = joint = bridge = bridge_profiles = 0
    offgrid = 11*9*4*L
    r = rows[6]
    r[0] = offgrid + 18*121*E
    r[1] = 18*36*E
    for i in grid:
        for j in hood[i]&{i+1,i+1j}:
            a,b = hood[i]-{j},hood[j]-{i}
            assert not a&b
            r[2] += 18*121*10*110**(len(a)+len(b))
            for (c,d),(e,f) in product(colors,repeat=2):
                n = len(a-{i+d})
                m = len(b-{j+f})
                for occupied in [0,1]:
                    if occupied and (not c or not e or i+d==j or j+f==i):
                        continue
                    z = c*e if occupied else 1
                    x,y=c-occupied,e-occupied
                    mass = z*count(n,x,len(a))*count(m,y,len(b))
                    seen = z*profiles(n,x)*profiles(m,y)
                    full += seen
                    r[3] += 18*mass
                    if c and e and i+d!=j and j+f!=i:
                        joint += z*profiles(n,x,2)*profiles(m,y,2)
                    if occupied:
                        bridge += mass
                        bridge_profiles += seen
    r[4] = r[2]-r[3]
    r[5] = 4*bridge
    r[6] = r[3]-r[5]
    r[7] = 18*full+offgrid
    r[8] = r[9] = 4*bridge_profiles
    return rows, stars+[full,joint,overlaps,2*bridge,2*bridge]

def main(filename):
    rows, stars = {},{}
    ldb = 0.
    for line in Path(filename).read_text().splitlines():
        if line.startswith('#'):
            continue
        parts = line.split()
        if parts[0] == 'star':
            L,m,*data=map(int,parts[1:-1])
            err = float(parts[-1])
            assert 0<=err<=1e-12 and (L,m) not in stars
            ldb=max(ldb,err)
            stars[L,m]=data
        else:
            L,m,t,*data=map(int,parts)
            assert (L,m,t) not in rows
            rows[L,m,t]=data
    assert len(stars)==6 and len(rows)==48
    for L,m in product((3,8),range(3)):
        expected,counts=census(L,m)
        for t,ref in enumerate(expected):
            got=rows[L,m,t]
            assert got==ref,(L,m,t,got,ref)
        assert counts==stars[L,m],(L,m,counts,stars[L,m])
        print("L=%d m=%d all slot and star integer fields agree"%(L,m))
    print("PASS integers=624 slots=48 stars=6")
    print("native calls / positive / reverse / exterior basis",*[sum(x[k] for x in rows.values()) for k in (7,8,9,10)])
    print("single raw / legal / illegal",*[sum(x[k] for x in stars.values()) for k in (0,1,2)])
    print("double profiles / contact both sides >=2 / shared cores",*[sum(x[k] for x in stars.values()) for k in (11,12,13)])
    print("max LDB",ldb)
if __name__=='__main__':
    main(sys.argv[1])

