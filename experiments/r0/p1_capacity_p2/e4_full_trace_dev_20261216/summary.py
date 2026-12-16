"""Read-only tally after replay; compare against historical v2 as a separate diagnostic."""
from pathlib import Path
from hashlib import sha256
from math import exp, isfinite, log
import sys

def chk(x, why):
    if not x:
        raise ValueError(why)

gold = {p:h for h,p in (line.split() for line in Path(sys.argv[1]).read_text().splitlines()) if p.startswith("e4/")}
lines = Path('replay.log').read_text().splitlines()
chk(len(lines) == 48 and len(gold) == 48, "scope")
raw = []
for j, line in enumerate(lines):
    a, k = divmod(j,8)
    m, d = divmod(a,2)
    seed = 2026121625+j
    vals = line.split()
    key = f'e4/a{a}_{k}'
    chk(vals[0] == key and len(vals) == 20 and vals[1] == '1000000' and vals[3] == '201', 'replay coverage')
    _, _, acc, cp, peak, plus, minus, exposure_p, exposure_m, log_p, log_m, fp, *slots = vals
    cnt = list(map(int,slots))
    chk(sum(cnt) == int(acc) and cnt[6] == int(plus)+int(minus), 'slots')
    chk(m != 1 or int(peak) == 0, 'trivalence')
    chk(all(isfinite(float(x)) for x in (log_p,log_m)), 'diagnostic')
    last = Path(key+'.physical').read_text().splitlines()[-1].split()
    chk(len(last) == 356 and last[0] == '1000000' and last[42] == fp, 'snapshot')
    logged = Path(key+'.log').read_text().split()
    expected = [str(m), str(d), str(seed), 'accepted',acc,'births',plus,'deaths',minus,'trio_peak',peak,
                'C',last[17],'S',last[18],'W',last[19],'Q',last[20],'final',last[1]]
    chk(logged == expected, 'stdout totals or chain identity')
    digest = sha256(Path(key+'.physical').read_bytes()).hexdigest()
    raw.append([a, int(acc), int(cp), int(peak), int(plus), int(minus), int(exposure_p), int(exposure_m),
                float(log_p), float(log_m), int(digest==gold[key+'.physical']), cnt])

print("arm n accepted cp peak chains_with_tri births deaths opportunity_add opportunity_del expected_add expected_del max_e flags v2_match")
for a in [0,1,2,3,4,5,'total']:
    rows = [r for r in raw if a in (r[0],'total')]
    add = lambda j:sum(r[j] for r in rows)
    loges = [r[j] for r in rows for j in (8,9)]
    print(a,len(rows), add(1), add(2),max(r[3] for r in rows),sum(r[3]>0 for r in rows),add(4),add(5),add(6),add(7),
          round(add(6)/9216,4),round(add(7)/9216,4),format(exp(max(loges)),'.9g'),sum(x>=log(9600) for x in loges),add(10))
print("slots", *(sum(r[11][j] for r in raw) for j in range(8)))
