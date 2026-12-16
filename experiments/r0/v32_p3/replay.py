"""Small deterministic P3 replay with a separate measurement implementation.

Run python replay.py OUTDIR with selected.csv, branches.csv and the verified
P2 v31_core.hpp. CXX selects the matching compiler. Reuses the stochastic
kernel. No new seeds or observations enter the statistical analysis.
"""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
SRC = HERE.parents[2] / "continuous_life/substrate"
EDGES = [(i, j) for i in range(64) for j in (i+1, i+8)
         if j < 64 and abs(i%8-j%8)+abs(i//8-j//8) == 1]
INNER = [int(i%8 not in (0, 7) and i//8 not in (0, 7)) for i in range(64)]
MATERIAL = "12345678"
FIELDS = ("ready", "chem", "passive", "spatial", "alive", "other",
          "local", "net2", "slot7", "work", "abswork", "gross", "hash")


def read(path):
    with path.open(encoding="utf8", newline="") as f:
        yield from csv.DictReader(f)


def replay(out, positive, interior=False):
    if interior:
        # First positive early branch under DRIVE with both ends in the central 4x4.
        # This outcome-selected case tests the regional subtraction code only.
        ids, window, rep = {256}, 2, 3
    elif positive:
        # Select for branch coverage only. Never reuse this stratum for inference.
        case = next(row for row in read(out/"branches.csv")
                    if row["arm"] in ("L", "R") and row["chem"] == "1")
        ids = {int(case["h"])}
        window, rep = int(case["w"]), int(case["r"])
    else:
        ids, window, rep = {0, 256}, 0, 0
    selected = {int(row["h"]): row for row in read(out/"selected.csv")
                if int(row["h"]) in ids and int(row["w"]) == window}
    inputs = ["h", "seed", "t", "target", "l0", "l1", "r0", "r1", "sites", "bits"]
    assert set(selected) == ids
    for h,row in selected.items():
        row["seed"] = str(1531001+16*h+4*window+rep)
    stdin = "".join(" ".join(row[k] for k in inputs)+"\n" for row in selected.values())
    expected = {(int(row["h"]), int(row["m"]), row["arm"], int(row["phase"])): row
                for row in read(out/"branches.csv") if int(row["h"]) in ids
                and int(row["w"]) == window and int(row["r"]) == rep and row["arm"] in ("L", "R")}
    assert len(expected) == 18*len(ids)
    header = out / "v31_core.hpp"
    pinned = (SRC/"v31.cpp").read_bytes().replace(b"\r\n", b"\n").split(b"\nint main(")[0]
    assert header.read_bytes() == pinned + b"\n"
    name = "replay_interior_states" if interior else ("replay_positive_states" if positive else "replay_states")
    exe = out / (name+".exe" if os.name == "nt" else name)
    subprocess.run([os.environ.get("CXX", "g++"), "-O3", "-std=c++17", "-I", str(SRC),
                    "-I", str(out), str(HERE/"replay.cpp"), "-o", str(exe)], check=True)
    output = subprocess.run([str(exe)], input=stdin, capture_output=True, text=True, check=True)
    results = []
    for line in output.stdout.splitlines():
        if line.startswith("begin "):
            _, parent, law, arm, g, bits = line.split()
            h, m = int(parent), int(law)
            sched = selected[h]
            target = int(sched["target"])
            local = {int(sched["l0"]), int(sched["l1"])}
            remote = {int(sched["r0"]), int(sched["r1"])}
            deleted = {target} | (local if arm == "L" else remote)
            assert g == sched["sites"]
            assert bits == "".join("0" if i in deleted else b for i,b in enumerate(sched["bits"]))
            tags = set(EDGES[target])
            ready = any(g[i] in "1234" and any(g[v] == "9" for v in range(64)
                        if abs(v%8-i%8)+abs(v//8-i//8) == 1) for i in tags)
            phase = events = 0
            metrics = dict.fromkeys(FIELDS, 0)
            tally = {"h": h, "w": window, "r": rep, "m": m, "arm": arm, "accepts": 0, "tag_moves": 0,
                     "tag_exits": 0, "tagged_chemical_events": 0, "tagged_net2": 0, "tagged_abs2": 0}
            continue
        if line.startswith("end "):
            key = h, m, arm, phase
            ref = expected.pop(key)
            assert ref["seed"] == sched["seed"]
            metrics.update(ready=int(ready), alive=int(len(tags)==2),
                           local=sum(bits[i]=="1" for i in local), hash=int(line.split()[1]))
            for k, value in metrics.items():
                assert value == int(ref[k]), (key, k, value, ref[k])
            tally["accepts"] += events
            phase += 1
            if phase == 3:
                results.append(tally)
            metrics = dict.fromkeys(FIELDS, 0)
            events = 0
            continue
        # No proposal keys, event slots, work values or motion hints in this stream.
        new, nextbits = line.split()
        events += 1
        changed = [i for i, (x,y) in enumerate(zip(g, new)) if x != y]
        gone = [i for i in changed if g[i] in MATERIAL and new[i] not in MATERIAL]
        born = [i for i in changed if new[i] in MATERIAL and g[i] not in MATERIAL]
        assert len(gone) <= 1 and len(born) <= 1
        if gone and gone[0] in tags:
            tags.remove(gone[0])
            if born:
                tags.add(born[0])
                tally["tag_moves"] += 1
            else:
                tally["tag_exits"] += 1
        assert all(new[i] in MATERIAL for i in tags)
        # Exchange work from changes in total M and total resource inventory.
        dm = len(born)-len(gone)
        df, dw = (new.count(x)-g.count(x) for x in "9a")
        chemical = dw != 0 and df == -dw
        if dm or df+dw:
            assert abs(dm)+abs(df)+abs(dw) == 1
            work = -20*dm + ((24*df-12*dw) if h>=256 else 6*(df+dw))
            metrics["work"] += work
            metrics["abswork"] += abs(work)
        tagged_chemical = False
        if bits != nextbits:
            b, = [i for i,(x,y) in enumerate(zip(bits,nextbits)) if x != y]
            pair = set(EDGES[b]) == tags
            assert chemical == bool(changed)
            tagged_chemical = chemical and pair
            tally["tagged_chemical_events"] += int(tagged_chemical)
            metrics["slot7"] += int(chemical)
            if nextbits[b] == "1":
                metrics["spatial"] |= int(b == target)
                if pair:
                    metrics["chem" if chemical else "passive"] = 1
                elif chemical:
                    metrics["other"] += 1
        if chemical:
            metrics["gross"] += 1
            # A converted resource may travel. Count both its old and its new
            # interior membership for the doubled regional reaction ledger.
            regions = [INNER[i] for i in changed for x in (g[i],new[i]) if x in "9a"]
            assert len(regions) == 2
            if tagged_chemical:
                tally["tagged_net2"] += dw*sum(regions)
                tally["tagged_abs2"] += sum(regions)
            else:
                metrics["net2"] += dw*sum(regions)
        g, bits = new, nextbits
    assert not expected and len(results) == 6*len(ids)
    if positive:
        assert sum(t["tagged_chemical_events"] for t in results) > 0
    if interior:
        assert any(t["tagged_abs2"]>0 for t in results)
    return {"pass": True, "branches": len(results), "segments": 3*len(results), "fields": list(FIELDS),
            "accepted_events": sum(r["accepts"] for r in results), "details": results,
            "scope": ("First early interior DRIVE chemical hit, h=256 w=2 r=3. Test only. " if interior else "First L/R row with chem=1 and its matched branches. Coverage test only. "
                      if positive else "Two original parent prefixes, w=0 r=0, L/R across all three rules. ")
                     + "Same native kernel, independently reconstructed event measurements. "
                     "No full-table replay, first-hit audit or independent confirmation.",
            "sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in
                       (out/"selected.csv", out/"branches.csv", header, SRC/"v32.cpp",
                        HERE/"replay.cpp", HERE/"replay.py")}}


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Requires Python assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("outdir", type=Path)
    parser.add_argument("--positive", action="store_true", help="Replay first positive case for coverage only")
    parser.add_argument("--interior", action="store_true", help="Exercise nonzero regional subtraction")
    args = parser.parse_args()
    if args.interior and args.positive:
        parser.error("Pick one replay set")
    dest = args.outdir.resolve(strict=True)
    target = dest / ("replay_interior.json" if args.interior else "replay_positive.json" if args.positive else "replay.json")
    if target.exists():
        raise FileExistsError(target)
    report = replay(dest, args.positive, args.interior)
    with target.open("x", encoding="utf8") as f:
        f.write(json.dumps(report, indent=2)+"\n")
    print(report["branches"], report["segments"], report["accepted_events"])
