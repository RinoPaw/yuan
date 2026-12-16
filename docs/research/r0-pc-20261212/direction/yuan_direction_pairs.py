"""Post-hoc feasibility, one already saved history. Enumerate alternative orientations. Never evolve branches."""
from pathlib import Path
import csv
from collections import Counter
base=Path(__file__).resolve().parent
def run():
    g=[0]*64
    dirs=[(0,1),(-1,0),(0,-1),(1,0)]
    def adj(i):
        r,c=divmod(i,8)
        return {d:(r+y)*8+c+x for d,(y,x) in enumerate(dirs) if 0<=r+y<8 and 0<=c+x<8}
    nb=list(map(adj,range(64)))
    def fuel(i):return sum(g[h]==9 for h in nb[i].values())
    def candidates(i):
        # Eligible counter-facing materials in all directions, even at the current covered port
        return [(d,j) for d,j in nb[i].items() if 1<=g[j]<=8 and (g[j]-1)%4!=(d+2)%4]
    out=Counter()
    with (base/'yuan_direction_trace.csv').open() as f:
        rows=csv.reader(f);next(rows)
        for r in rows:
            t,k,i,j,x,y=map(int,r)
            g[i]=x
            if j!=-1:g[j]=y
            if k!=3 or not 400000<t<=1600000 or not 5<=x<=8:continue
            a=candidates(i);closed=x-5
            up=[z for d,z in a if d!=closed and g[z]>4]
            if not up:continue
            out['supported']+=1
            if len(up)!=1 or len(nb[i])!=4:continue
            out['interior_n1']+=1
            p=[(d,z) for d,z in a if g[z]<=4]
            if len(p)!=2 or closed not in dict(p):continue
            out['pair']+=1
            q=dict(p)[closed];other=next(z for d,z in p if d!=closed)
            assert j!=q and j!=other and g[j]==10
            def health(mask):
                exposed=[z for d,z in a if d!=mask]
                s=[z for z in exposed if g[z]>4]
                return (len(exposed),tuple(s),sum(fuel(z)>0 for z in exposed if g[z]<=4))
            alt=next(d for d,z in p if d!=closed)
            u,v=health(closed),health(alt)
            assert u[:2]==v[:2]==(2,tuple(up))
            if u[2]!=v[2]:
                out['contrasts']+=1
                out['open_in_original' if u[2] else 'closed_in_original']+=1
                if fuel(q)+fuel(other)==1:out['only_one_F_adjacency']+=1
            else:out['both_ready' if u[2] else 'both_unready']+=1
    print(dict(out))
    return out
if __name__=='__main__':run()
