"""Separate event replay and prespecified contrasts. No imports from the simulator."""
import csv
import json
from pathlib import Path
import sys
from collections import Counter
from itertools import product

out = Path(sys.argv[1])
records = {}
rows = {}
count = 0
worlds = [a+b for a in ("12","21") for b in ("33","34","43","44")]
kinds = ("parts","battery","permit")
walk = {"A": [0,1,2,3,4,5,6,7], "B": [0,1,2,4,3,5,6,7]}
order = ["R1","R0","R2","R3"] + [f"W{i}" for i in range(8)]
tests = []


def check(label, condition):
    tests.append((label,bool(condition)))


def replay(d):
    global count
    w, kind, arm, owner = (d[k] for k in ("world","kind","arm","owner"))
    ab = "B" if arm.startswith("B_") else "A"
    p = walk[ab]
    model = {"R0":[0,0],"R1":[0,0],"R2":[1,2],"R3":[0,0]}
    regular = {f"W{i}":[p[(p.index(i)+1)%8],i] for i in range(8)}
    model.update(regular)
    uid = {s:owner+"/old/"+s for s in model}
    spare, spareid, formed = {}, {}, {}
    stock, sealed, earned, e = [],0,0,16
    events = d["log"]
    assert len(events)==32
    def view(c):
        i = "UVCDEFGH".index(c)
        return model.get("R"+str(i//2),[None,None])[i%2]
    for t,r in enumerate(events,1):
        count += 1
        c = ("UV"*9+"CD"*6+"UV")[t-1]
        a = view(c)
        target = int(w["UVCD".index(c)])
        gain = int(a == target)
        reader = "R" + str("UVCD".index(c)//2)
        assert (t,c,a,gain,uid.get(reader)) == tuple(r[k] for k in ("t","cue","a","hit","reader"))
        assert r["token"] == (owner+"/m"+str(t) if gain else None)
        earned += gain
        if gain:
            if arm.startswith("cap_") and t<=16 and earned>int(arm[4:]):
                sealed += 1
            else:
                stock.append(r["token"])
        e += 3*gain
        paid = int(e>0)
        e -= paid
        assert paid==r["paid"]
        writer, expected = None,None
        if paid and a is not None and not (arm=="freeze_first" and t<=16 or arm=="no_write" and t>18):
            s="W"+str(a)
            if kind=="battery" or (kind=="permit" and s in model and model[s][0]!=None):
                writer,expected="resident", regular[s][gain]
            elif kind=="parts" and s in model:
                writer,expected=uid[s],model[s][gain]
            if expected is not None:
                model[reader]["UVCD".index(c)%2] = expected
        assert (r["writer"],r["value"]) == (writer,expected)
        if t<=16 and e>0 and stock and len(formed)<12:
            s=order[len(formed)]
            token=stock.pop(0)
            e -= 1
            dat=model[s][:]
            if s[0]=="W" and (arm in ("no_build","rescue") or arm=="cut_"+s):
                dat=[None,None]
            newtag=token+"/"+s
            expected_part=dict(slot=s,tag=newtag,raw=token,src=uid[s],data=dat,end=t+48)
            assert r["built"]==expected_part
            spare[s],spareid[s]=dat,newtag
            formed[s]=expected_part
        else:
            assert not r["built"]
        assert (r["e"],r["stock"],r["sealed"])==(e,len(stock),sealed)
        assert e>=0 and len(stock)+len(formed)+sealed==earned
        if t==16:
            assert sorted(r["retired"])==sorted(uid.values())
            model,uid=spare,spareid
        else:
            assert not r["retired"]
        assert r["preview"]==[view(x) for x in "CDUV"]
        for op in d["ops"]:
            if op["t"]!=t:
                continue
            s=op["slot"]
            if op["op"]=="swap":
                assert t==4 and s in {"R0","R2"}
                model[s].reverse()
                assert model[s]==op["data"]
            else:
                new=op["incoming"]
                assert op["out"]["tag"]==uid[s] and op["out"]["data"]==model[s]
                assert new["tag"]==new["raw"]+"/"+s and new["end"]>32
                expected_donor = ("B" if arm.endswith("_B") else "A")
                source=walk[expected_donor]
                n=int(s[1:])
                assert new["data"]==[source[(source.index(n)+1)%8],n]
                assert new["raw"].endswith("/m"+str(8+n))
                model[s],uid[s]=new["data"],new["tag"]
    assert [r["a"] for r in events[28:]]==events[27]["preview"]
    assert len(d["ops"])==(8 if "_get_" in arm or arm=="rescue" else int(arm.startswith("swap")))
    return events


for line in (out/"events.jsonl").read_text().splitlines():
    d=json.loads(line)
    key=tuple(d[k] for k in ("world","kind","arm"))
    assert key not in records
    records[key]=replay(d)
for r in csv.DictReader((out/"metrics.csv").open()):
    key=tuple(r[k] for k in ("world","kind","arm"))
    assert key not in rows
    log=records[key]
    row={k:int(v) if v.isdigit() and k not in ("probe","world") else v for k,v in r.items()}
    assert row["probe"]=="".join("_" if x is None else str(x) for x in log[27]["preview"])
    assert row["hits16"]==sum(l["hit"] for l in log[:16])
    assert row["built16"]==sum(bool(l["built"]) for l in log[:16])
    assert row["liveW16"]==sum(bool(l["built"]) and l["built"]["slot"][0]=="W"
                               and l["built"]["data"][0]!=None for l in log[:16])
    assert all(row["e"+str(i)]==log[i-1]["e"] for i in (16,18,28))
    assert row["new28"]==sum(l["hit"] for l in log[28:30])
    assert row["old28"]==sum(l["hit"] for l in log[30:])
    assert row["old18"]==sum(l["hit"] for l in log[16:18])
    assert row["actual32"]==sum(l["hit"] for l in log[28:])
    assert row["unpaid"]==sum(1-l["paid"] for l in log)
    assert row["no_read"]==sum(l["a"] is None for l in log)
    assert row["c25"]==(log[24]["a"] if log[24]["a"] is not None else "")
    rows[key]=row
assert len(rows)==len(records)==440


def good(row):
    return row["old18"]==row["old28"]==row["new28"]==2 and row["actual32"]==4


def trace(log):
    return [(r["a"],r["hit"],r["e"],r["stock"],r["paid"],r["value"]) for r in log]


for w in worlds:
    def r(arm="intact", kind="parts"):
        return rows[w,kind,arm]
    def ev(arm="intact",kind="parts"):
        return records[w,kind,arm]
    check(w+" first write",ev()[3]["preview"][2:]==list(map(int,w[:2])))
    check(w+" turnover",good(r()) and [r()[k] for k in ("hits16","built16","liveW16","e16","e18")]==[13,12,8,27,31])
    check(w+" used materials",all(x["writer"] in {y["built"]["tag"] for y in ev()[:16] if y["built"]} for x in ev()[16:]))
    check(w+" content",ev("swap_uv")[:4]==ev()[:4]==ev("swap_ef")[:4] and r("swap_uv")["hits16"]<13 and r("swap_uv")["built16"]<12 and r("swap_uv")["new28"]<2 and trace(ev("swap_ef"))==trace(ev()))
    check(w+" freeze",r("freeze_first")["hits16"]==0 and not good(r("freeze_first")))
    check(w+" W2/W7",r("cut_W2")["probe"][:2]=="22" and good(r("cut_W7")))
    for k in kinds:
        name=w+" "+k+" "
        check(name+" matched",trace(ev())==trace(ev("intact",k))==trace(ev("sham",k)))
        a=r("no_build",k)
        check(name+" blind",a["old18"]==a["old28"]==2 and a["e18"]==31 and a["e16"]==27 and a["built16"]==12 and a["liveW16"]==0 and a["new28"]==(2 if k=="battery" else 0))
        check(name+" rescue",good(r("rescue",k)) and ev("rescue",k)[:18]==ev("no_build",k)[:18])
        check(name+" disconnect",ev("no_write",k)[:18]==ev("intact",k)[:18] and r("no_write",k)["new28"]==0 and r("no_write",k)["old28"]==2)
        for orig,dest in ("AB","BA"):
            swap=orig+"_get_"+dest
            control=orig+"_get_"+orig
            native="intact" if orig=="A" else "B_intact"
            pred=3 if (dest if k=="parts" else orig)=="A" else 4
            x,y=ev(swap,k),ev(control,k)
            source = dest if k=="parts" else orig
            ref = ev("B_intact" if source=="B" else "intact", k)
            check(name+swap,trace(y)==trace(ev(native,k)) and trace(x)==trace(ref) and
                  trace(x[:22])==trace(y[:22]) and x[22]["a"]==y[22]["a"]==2 and
                  x[22]["hit"]==y[22]["hit"]==0 and x[22]["e"]==y[22]["e"] and
                  x[22]["value"]==x[24]["a"]==pred)
for uv in ("12","21"):
    g=[records[w,"parts","intact"] for w in worlds if w[:2]==uv]
    check(uv+" hidden worlds",all(l[:18]==g[0][:18] for l in g) and len({tuple(l[27]["preview"][:2]) for l in g})==4)
check("different first feedback",records["1234","parts","intact"][4]["a"]!=records["2134","parts","intact"][4]["a"])
pairs=list(product(range(8), repeat=2))
fixed_first=[tuple(8*(int(a==x)+int(b==y)) for x,y in ((1,2),(2,1))) for a,b in pairs]
fixed_second=[sum((a,b)==x for x in product((3,4),repeat=2)) for a,b in pairs]
old = {0,1,2}
old_plus_inverse = old | {7-x for x in old} | {(-x)%8 for x in old}
check("old/constant",max(fixed_second)==1 and max(map(min,fixed_first))<12 and not old_plus_inverse.intersection({3,4}))


def summarize(arm,k="parts"):
    z=[rows[w,k,arm] for w in worlds]
    return dict(both=sum(map(good,z)),old=sum(x["old18"]==x["old28"]==2 for x in z),
                new=sum(x["new28"]==2 for x in z), new_actions=sum(x["new28"] for x in z),
                no_read=sum(x["no_read"]>0 for x in z), no_power=sum(x["unpaid"]>0 for x in z),
                built=sorted(set(x["built16"] for x in z)), hits=sorted(set(x["hits16"] for x in z)),
                c25=sorted(set(str(x["c25"]) for x in z)))
caps=[summarize("cap_"+str(i))["both"] for i in range(14)]
result=dict(histories=len(records),events=count,checks=len(tests),failed=[k for k,b in tests if not b],
            fixed=dict(universal_first=sum(min(z)>=12 for z in fixed_first),
                       best_min_first=max(map(min,fixed_first)),best_new_pairs=max(fixed_second),
                       old_or_inverse=sorted(old_plus_inverse)),
            both_by_cap=caps,by_arm={k:{a:summarize(a,k) for a in sorted({a for w,b,a in rows if b==k})} for k in kinds})
(out/"audit.json").write_text(json.dumps(result,indent=2)+"\n")
print({k:v for k,v in result.items() if k!="by_arm"})
for a,v in result["by_arm"]["parts"].items():
    if not a.startswith("cap_"):
        print(a, v)
if result["failed"]:
    raise SystemExit(1)
