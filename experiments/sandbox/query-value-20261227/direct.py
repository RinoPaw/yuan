"""Fresh development check after seeing run2, no tuning.
Use python3 -B direct.py ENGINE_DIR OUTPUT SWITCH_DIR
A comparison against immediate response alone is confounded by the
absence of the previously beneficial response to misses. On a fresh
block of 384 paired units 310000..310383, compare immediate response
PLUS the ordinary miss guard with guard alone and all paid lookups.
The hybrid receives exactly the same previous receipt as the reflex,
buys the exact same finite-W operation first on a bill, and uses
the same R3 upkeep, edit and miss lookup logic as the miss guard.
Only a clean intake on a still-current action sets a hold tag.
No hit lookups, no uncharged relay, no intervention on shortage itself.
All prices, endpoints, timing and stream generation fixed as in run2.
Check hybrid == miss and native == reflex with delayed billing disabled.
Primary 111, pair hybrid versus all and versus miss. Secondary 101
without shortages and 110/100 as negative controls. Repeat the original
adaptive comparison to all and masked. Require both primary differences
to clear two paired SE for a directional claim. No confirmatory seeds.
"""
import value_v2 as v
import csv,json
from collections import defaultdict
from pathlib import Path

class Combined(v.Paid):
    def settle(self,bill):
        if self.arm!='hybrid' or bill==None: return super().settle(bill)
        c,a,hit,harm=bill
        self.arm='reflex'
        z=super().settle(bill)
        self.arm='hybrid'
        tag=int(hit and not harm and self.act(c)==a and a!=None)
        z[1]=self.edit('CD'.index(c),3,tag)
        return z

original=v.make_world
def fresh(i,start):
    return original(i+10000,start)
v.make_world=fresh
v.Paid=Combined
v.ARMS=('native','miss','all','adaptive','masked','reflex','hybrid')
v.TAGS+=('hybrid',)
v.CASES=['100','101','110','111']
v.main()
p=v.D/'results.json'
results=json.loads(p.read_text())
rows=defaultdict(dict)
with (v.D/'cases.csv').open() as f:
    for r in csv.DictReader(f):
        arm=r.pop('arm')
        rows[r['condition'],r['unit']][arm]=r
for env in v.CASES:
    vec=[rows[env,str(i)] for i in range(v.N)]
    if env[-1]=='0':
        for r in vec:
            assert r['hybrid']==r['miss'] and r['reflex']==r['native']
    pairs=results['conditions'][env]['pairs']
    for a in v.ARMS:
        if a=='hybrid': continue
        pairs['hybrid_'+a]=v.prev.delta([int(r['hybrid']['joint'])-int(r[a]['joint']) for r in vec])
p.write_text(json.dumps(results,indent=2)+'\n')
print('negative controls matched')
