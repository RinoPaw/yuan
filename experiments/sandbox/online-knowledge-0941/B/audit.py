import json, math
from pathlib import Path
from statistics import mean
from hashlib import sha256

root=Path(__file__).resolve().parent
payload=(root/"pairs.jsonl").read_bytes()
assert sha256(payload).hexdigest()=="6f2dc060f03e060c060cd15d74a51ed4862376c7986c0e6eabd54a401c042814"
rows=[json.loads(x) for x in payload.splitlines()]
assert {r["pair"] for r in rows}==set(range(1,33))
assert len(rows)==32 and len({r["seed_hex"] for r in rows})==32 and len({r["tape_sha256"] for r in rows})==32
for r in rows:
    for s, arms in r["strata"].items():
        assert len(arms)==7
        for a in arms.values():
            assert a["choices"]==(a["death_t"] if a["death"] else 120)
            assert a["n_explore"]<=18 and a["direct_cost"]==a["n_explore"]/4
            assert len(a["probe"])==len(a["shadow_probe"])==10
            assert math.isclose(a["regret"],mean(a["probe"]))
            assert math.isclose(a["shadow_regret"],mean(a["shadow_probe"]))
            horizon=a["death_t"] if a["death"] else 120
            for i, v in enumerate(a["probe"],1):
                if i*12>horizon:
                    assert v==1.14
for s in ("low","high"):
    for control in ("fixed10","fixed20","fixed30","risk_only","placebo","exploit"):
        x=[r["strata"][s]["combined"] for r in rows]
        y=[r["strata"][s][control] for r in rows]
        dif=[round(a["net"]-b["net"],10) for a,b in zip(x,y)]
        print(s,control,f"net_diff={mean(dif):.8f}",f"W/L/T={sum(d>0 for d in dif)}/{sum(d<0 for d in dif)}/{sum(d==0 for d in dif)}",
              f"ruin={sum(a['death'] for a in x)}/{sum(b['death'] for b in y)}",
              f"probe_gain={mean(b['regret']-a['regret'] for a,b in zip(x,y)):.8f}")
print("AUDIT PASS all 448 paired-arm endpoints, costs, probe count and absorbing convention")
