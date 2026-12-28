"""Post-primary single challenge. Uses locked code; never edits the original files."""
import sys
from pathlib import Path
from itertools import product
import json
import machine
from run import make, advance, collect


def main(out):
    out.mkdir()
    old = machine.ORDER
    reference = {}
    for line in Path('out/events.jsonl').read_text().splitlines():
        d=json.loads(line)
        if d["kind"]=="parts" and d["arm"]=="intact":
            reference[d["world"]]=d
    results=[]
    with (out/"paired.jsonl").open("w") as file:
        for uv,cd in product(("12","21"),("33","34","43","44")):
            w=uv+cd
            machine.ORDER=old
            pre=advance(make("parts","A","parts"+uv+"A"),uv,2)
            row0,control=collect(w,"parts","intact",pre)
            assert json.loads(json.dumps(control))==reference[w]
            machine.ORDER=(old[1],old[0])+old[2:]
            row1,test=collect(w,"parts","early_R0",pre)
            a,b=control["log"],test["log"]
            matched=all(x[k]==y[k] for x,y in zip(a[:16],b[:16])
                        for k in ("cue","a","hit","paid","stock","e","value","retired"))
            matched=matched and len(b[15]["retired"])==12 and row0["built16"]==row1["built16"]==12
            birth=next(x for x in b if x["built"] and x["built"]["slot"]=="R0")
            expected=([1,1] if uv=="12" else [2,1])
            prediction=(list(birth["built"]["data"])==expected and
                        b[17]["a"]==1 and b[17]["hit"]==int(uv=="21") and
                        b[17]["value"]==int(uv[1]) and b[17]["writer"]==b[8]["built"]["tag"]
                        and b[31]["a"]==int(uv[1]) and b[31]["hit"]==1 and
                        row1["old18"]==(1 if uv=="12" else 2) and row1["new28"]==2 and row1["actual32"]==4)
            results.append(dict(world=w,matched=matched,early_at=birth["t"],read_copy=birth["built"]["data"],
                                v18=b[17]["a"],hit18=b[17]["hit"],value18=b[17]["value"],
                                power18=b[17]["e"],hit32=b[31]["hit"],new=row1["new28"],
                                all_at_end=row1["actual32"],prediction=prediction))
            print(json.dumps(dict(control=control,test=test),separators=(",",":")),file=file)
    machine.ORDER=old
    summary=dict(all_matched=all(x["matched"] for x in results),predictions=sum(x["prediction"] for x in results),
                 first_handoff=sum(x["hit18"] for x in results),last_all=sum(x["all_at_end"]==4 for x in results),
                 cases=results)
    (out/"timing.json").write_text(json.dumps(summary,indent=2)+"\n")
    print(summary)
    assert summary["all_matched"] and summary["predictions"]==8


if __name__=="__main__":
    main(Path(sys.argv[1]))
