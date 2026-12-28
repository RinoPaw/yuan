"""Construct observed histories. Each fork starts at a shared prefix."""
from copy import deepcopy
from dataclasses import asdict
from itertools import product
from pathlib import Path
import csv
import json
import sys
from machine import Body, Part, Resident

SCRIPT = "UVUV" + "UV"*6 + "UV" + "CD"*5 + "CDUV"
TYPES = ("parts", "battery", "permit")
WRITERS = tuple(f"W{i}" for i in range(8))
SETUPS = {"A": (1,2,3,4,5,6,7,0), "B": (1,2,4,5,3,6,7,0)}
MODES = ("intact", "sham", "no_build", "no_write", "rescue",
         "A_get_B", "B_get_A", "A_get_A", "B_get_B", "B_intact")
EXTRA = ("swap_uv", "swap_ef", "freeze_first") + tuple("cut_"+s for s in WRITERS) + tuple(f"cap_{k}" for k in range(14))


def make(kind, label, owner):
    init = {"R0": (0,0), "R1": (0,0), "R2": (1,2), "R3": (0,0)}
    init.update({f"W{i}": (j,i) for i,j in enumerate(SETUPS[label])})
    installed = {s: Part(owner+"/old/"+s, "initial", "", 16, v) for s,v in init.items()}
    body = Body(installed) if kind == "parts" else Resident(installed, kind == "permit")
    return body, owner, [], []


def advance(history, world, until, mode="intact"):
    b, owner, log, ops = history
    goal = dict(zip("UVCD", map(int, world)))
    blind = WRITERS if mode in ("no_build","rescue") else (mode[4:],) if mode.startswith("cut_") else ()
    cap = int(mode[4:]) if mode.startswith("cap_") else 100
    for t in range(len(log)+1, until+1):
        cue = SCRIPT[t-1]
        a = b.act(cue)
        intake = int(a == goal[cue])
        token = f"{owner}/m{t}" if intake else None
        seal = t<=16 and sum(r["hit"] for r in log) >= cap
        cut = (mode == "freeze_first" and t<=16) or (mode == "no_write" and t>18)
        update = b.use(cue, intake, token, seal, cut)
        built = b.assemble(t, blind, mode=="sham")
        retired = b.retire(t)
        log.append(dict(t=t, cue=cue, a=a, hit=intake, token=token, **update,
                        built=built, retired=retired, e=b.e, stock=len(b.stock),
                        sealed=b.sealed, preview=[b.act(c) for c in "CDUV"]))
    return history


def exchange(h, donor, slots, reason, mutual):
    body, _, log, ops = h
    other = donor[0]
    for s in slots:
        old, new = body.part(s), other.part(s)
        ops.append(dict(t=len(log), op=reason, slot=s, out=asdict(old), incoming=asdict(new)))
        body.rack[s][0], other.rack[s][0] = new, old
        if mutual:
            donor[3].append(dict(t=len(log), op=reason, slot=s, out=asdict(new), incoming=asdict(old)))


def arms(kind, uv):
    def start(label, tag):
        return advance(make(kind, label, kind+uv+tag), uv, 4)
    first = start("A","A")
    base = advance(deepcopy(first), uv, 16)
    bbase = advance(start("B","B"), uv, 16)
    blind = advance(deepcopy(first), uv, 16, "no_build")
    histories = {"intact": base, "B_intact": bbase, "no_build": blind,
                 "sham": advance(deepcopy(first), uv, 16, "sham"),
                 "no_write": advance(deepcopy(base), uv, 18)}
    rescued = advance(deepcopy(blind), uv, 18)
    external = advance(start("A","A-rescue"), uv, 18)
    exchange(rescued,external,WRITERS,"external",False)
    histories["rescue"] = rescued
    a, b = deepcopy(base), deepcopy(bbase)
    exchange(a,b,WRITERS,"exchange",True)
    histories.update(A_get_B=a, B_get_A=b)
    for label, h in (("A",base),("B",bbase)):
        receiver = deepcopy(h)
        donor = advance(start(label,label+"-sham"), uv,16)
        exchange(receiver,donor,WRITERS,"like",False)
        histories[label+"_get_"+label] = receiver
    if kind=="parts":
        for mode in EXTRA:
            if mode.startswith("swap"):
                h = deepcopy(first)
                slot = "R0" if mode=="swap_uv" else "R2"
                p = h[0].part(slot)
                p.data = p.data[::-1]
                h[3].append(dict(t=4,op="swap",slot=slot,data=p.data))
            elif mode in ("freeze_first", "cap_0"):
                h = make(kind,"A",kind+uv+"A")
            else:
                h = deepcopy(first)
            histories[mode] = advance(h, uv, 16, mode)
    return histories


def collect(world, kind, mode, h):
    b, owner, log, ops = advance(deepcopy(h),world,32,mode)
    final = log[27]["preview"]
    wanted = list(map(int,world[2:]+world[:2]))
    u = log[:16]
    row = dict(world=world, kind=kind, arm=mode, hits16=sum(r["hit"] for r in u),
               built16=sum(bool(r["built"]) for r in u),
               liveW16=sum(bool(r["built"]) and r["built"]["slot"].startswith("W")
                           and r["built"]["data"][0] is not None for r in u),
               e16=u[-1]["e"], e18=log[17]["e"], e28=log[27]["e"],
               old18=sum(r["hit"] for r in log[16:18]),
               c25=log[24]["a"], new28=sum(x==y for x,y in zip(final[:2],wanted[:2])),
               old28=sum(x==y for x,y in zip(final[2:],wanted[2:])),
               actual32=sum(r["hit"] for r in log[28:]), unpaid=sum(1-r["paid"] for r in log),
               no_read=sum(r["a"] is None for r in log),
               probe="".join("_" if i is None else str(i) for i in final))
    return row, dict(world=world, kind=kind, arm=mode, owner=owner, ops=ops, log=log)


def main(out):
    out.mkdir()
    rows = []
    with (out/"events.jsonl").open("w") as fh:
        for uv,kind in product(("12","21"),TYPES):
            h = arms(kind,uv)
            for cd in ("33","34","43","44"):
                for mode in MODES + (EXTRA if kind=="parts" else ()):
                    row, record = collect(uv+cd,kind,mode,h[mode])
                    rows.append(row)
                    print(json.dumps(record,separators=(",",":")),file=fh)
    with (out/"metrics.csv").open("w",newline="") as fh:
        w=csv.DictWriter(fh,fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)


if __name__=="__main__":
    main(Path(sys.argv[1]))
