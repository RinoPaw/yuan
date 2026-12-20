"""LEO-20261220-1601 C. Isolated integer-token assay; Python 3, standard library."""
import json
from fractions import Fraction
from random import Random

N, K, PARENTS, ARMS = 24, 4, 8, "CSGPF"


def hist(xs):
    h = [0] * K
    for x in xs:
        assert 0 <= x < K
        h[x] += 1
    return h


def sums(bins):
    return hist(x for b in bins for x in b)


def assay(i):
    def rng(tag):
        return Random("LEO-20261220-1601:C:compartment:" + str(i) + ":" + tag)
    rt, ri = rng("table"), rng("init")
    tbl = [[x if rt.randrange(2) == 0 else (x + 1 + rt.randrange(K - 1)) % K
            for _ in range(K)] for x in range(K)]
    start = [[ri.randrange(K) for _ in range(N)] for _ in range(PARENTS)]
    split_r, feed_r, part_r = rng("division"), rng("uniform-feed"), rng("partition")
    splits = [split_r.sample(range(N), N) for _ in start]
    feeds = [[feed_r.randrange(K) for _ in range(N//2)] for _ in range(PARENTS*2)]
    permute = part_r.sample(range(PARENTS*N), PARENTS*N)

    def make_tape(stage, groups, sweeps):
        draws, shuff = rng("proposals-" + stage), rng("table-shuffle-" + stage)
        tape = []
        for _ in range(sweeps):
            ss = [[row[y] for y in shuff.sample(range(K), K)] for row in tbl]
            events = []
            for _ in range(N):
                for g in range(groups):
                    t, a, b = draws.randrange(N), draws.randrange(N-1), draws.randrange(groups*N-1)
                    events.append((g, t, a+(a >= t), b+(b >= g*N+t)))
            tape.append((ss,events))
        return tape
    pre = make_tape("parent",PARENTS,24)
    post = make_tape("daughter",PARENTS*2,8)
    def phase(world,tape,arm,ledger,frozen=False):
        changes = proposals = 0
        for scrambled, events in tape:
            rules = scrambled if arm == "S" else tbl
            for g,t,l,w in events:
                assert t != l and g*N+t != w
                y = world[w//N][w%N] if arm == "G" else world[g][l]
                x = world[g][t]
                v = x if frozen else rules[x][y]
                world[g][t] = v
                proposals += 1
                if v != x:
                    ledger[x] -= 1
                    ledger[v] += 1
                    changes += 1
        return proposals,changes
    def dist(u,v):
        return sum(abs(a-b) for a,b in zip(u,v))
    def stats(parent_hist,world):
        own = other = 0
        for j,d in enumerate(world):
            ch = hist(d)
            own += dist(ch,parent_hist[j//2])
            other += sum(dist(ch,row) for k,row in enumerate(parent_hist) if k != j//2)
        den = len(world)*2*N
        return Fraction(own,den),Fraction(other-7*own,7*den)
    rows = {}
    for arm in ARMS:
        world = [b[:] for b in start]
        ledger = [0]*K
        p0,c0 = phase(world,pre,arm,ledger)
        parents = [hist(b) for b in world]
        inherited = [(g,s) for g,order in enumerate(splits) for s in order]
        if arm == "P":
            inherited = [inherited[k] for k in permute]
        assert len(set(inherited)) == PARENTS*N and len(inherited) == PARENTS*N
        ht = [world[g][s] for g,s in inherited]
        assert hist(ht) == sums(world)
        daughters = [ht[j*N//2:(j+1)*N//2]+feed for j,feed in enumerate(feeds)]
        a0,s0 = stats(parents,daughters)
        p1,c1 = phase(daughters,post,arm,ledger,arm == "F")
        a1,s1 = stats(parents,daughters)
        initial,added,final = sums(start),sums(feeds),sums(daughters)
        assert all(initial[k]+added[k]+ledger[k] == final[k] for k in range(K))
        assert sum(final) == 384 and sum(initial) == sum(added) == 192
        assert p0 == 4608 and p1 == 3072
        if arm == "F":
            assert list((a0,s0)) == list((a1,s1)) and c1 == 0
        rows[arm] = dict(gabs=a0-a1,gspec=s1-s0,own0=a0,own8=a1,spec0=s0,spec8=s1,
                         changes=[c0,c1],attempts=[p0,p1],start=initial,feed=added,net=ledger,end=final)
    return rows


def main():
    rows = [assay(i) for i in range(16)]
    def gate(v):
        avg = sum(v)/len(v)
        wins = sum(x>0 for x in v)
        return dict(mean=float(avg),positive=wins,pass_gate=(avg >= Fraction(1,100) and wins >=13))
    gates = {"abs":gate([w['C']['gabs'] for w in rows]),"specific":gate([w['C']['gspec'] for w in rows])}
    for ctrl in "SGPF":
        gates['C-'+ctrl] = gate([w['C']['gspec']-w[ctrl]['gspec'] for w in rows])
    assert len(rows) == 16 and len(ARMS) == 5
    out = dict(definition="Division into two complementary halves, iid refill, 8 post-split sweeps per proposed stream; TV fractions.",
               devkeys="LEO-20261220-1601:C:compartment:0..15",
               new_development_pairs=len(rows),gates=gates,
               verdict="retain" if all(g['pass_gate'] for g in gates.values()) else "downgrade",
               arms="C stable / S shuffled mapping / G global / P repartition / F passive",
               paired_records=rows)
    print(json.dumps(out,sort_keys=True,indent=None,default=float,separators=(",",":")))


if __name__ == "__main__":
    main()
