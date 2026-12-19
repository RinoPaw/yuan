"""Read-only independent archive audit. No RNG or kernel import."""
from collections import Counter
import json,hashlib,math,statistics,sys,zipfile
from pathlib import Path
p=Path(sys.argv[1]); res=json.loads((p/"results.json").read_text())
H=lambda x:hashlib.sha256(x).hexdigest()
for fn,sha in res["files"].items():assert H((p/fn).read_bytes())==sha,(fn,sha)
m=json.loads((p/"manifest.json").read_text()); wins=json.loads((p/"windows.json").read_text())
assert len(m)==len(wins)==772
differ=[[],[]]; changes=[];journals=Counter()
with zipfile.ZipFile(p/"traces.zip") as z:
    assert len(z.namelist())==2*len(wins)
    for md,w in zip(m,wins):
        prefix=md["path"];raw=z.read(prefix+".jsonl");note=z.read(prefix+".side.jsonl")
        assert H(raw)==md["old_sha256"] and H(note)==md["side_sha256"]
        rows=raw.splitlines(); notes=note.splitlines()
        assert len(rows)==len(notes)==w["ticks"]
        pre=[1,1,24,1,1,5100]; leg=[[0]*4 for f in range(2)]; fuel=[0,0]; sums=[0,0]
        tag=f"{w['pair']}:{w['arm']}";spells={tag+":X@0":tag+":X:L0",tag+":Y@0":tag+":Y:L0"}
        seen=set(spells); exited=set()
        for j,(rb,nb) in enumerate(zip(rows,notes),1):
            i,ar,t,k,a,b,c,sl,lab,sg,v,s,post,ld,fu,end=json.loads(rb);side=json.loads(nb)
            assert (i,ar,t)==(w["pair"],w["arm"],j) and s==pre and side["key"]==[i,ar,t]
            hit=post[3]>21 or post[4]>21 or abs(post[5]-5100)>136
            assert end==("capacity-censor" if hit else "full-window" if t==1024 else None)
            assert side["cut"]==end and side["before_first_crossing"]==(not hit)
            assert j==len(rows) if end else j<len(rows)
            for f in range(2):sums[f]+=s[f]
            act=side["action"];journals[act]+=1
            if v=="accepted":
                if k<2:
                    leg[k][int(sg<0)]+=1; reader=side["reader_spell"]
                    assert reader=="UNKNOWN" or spells[reader]==side["reader_material"]
                    if sg==1:
                        sp=side["active_spell"];assert sp not in seen and sp not in exited and side["product"]==[side["material"],sp] and act=="activate"
                        seen.add(sp);spells[sp]=side["material"]
                    else:assert act=="reverse"
                elif k<4:
                    leg[k-2][3 if sg==1 else 2]+=1
                    assert act==("export" if sg==1 else "return")
                else:
                    fuel[int(sg<0)]+=1;assert act=="fuel_exchange"
            else:assert s==post and side["product"] is None and act==v
            if act in ("reverse","export"):
                sp=side["active_spell"]
                if sp!="UNKNOWN":
                    assert spells.pop(sp)==side["material"] and sp not in exited
                    exited.add(sp)
            if act=="return":assert side["active_spell"]=="UNKNOWN" and side["product"] is None
            for f in range(2):
                J=leg[f][0]-leg[f][1]; E=leg[f][3]-leg[f][2]
                assert J-E==post[f]-1 and E==post[3+f]-1
            assert leg==ld and fuel==fu and sum(post)==sum(s)
            pre=post
        assert len(seen)==w["issued"] and len(exited)==w["closed"]
        assert w["occ_pp"]==[100*s/(32*len(rows)) for s in sums]
        assert w["last"]==pre and leg==w["ledgers"] and fuel==w["fuel"]
    for f,n in enumerate((386,141)):
        ds=[wins[2*i]["occ_pp"][f]-wins[2*i+1]["occ_pp"][f] for i in range(n)]
        mean=statistics.mean(ds); hw=3*statistics.stdev(ds)/math.sqrt(n); r=res["cohorts"]["XY"[f]]["occ_S_minus_G_pp"]
        assert mean==r["mean"] and hw==r["half3"]
assert res["identity_actions"]==dict(journals)
print("ARCHIVE_AUDIT PASS exact old/side hashes, 16 fields, cut, material, fuel, native active spells, paired endpoints",
      "pairs",len(wins)//2,"windows",len(wins),"tickets",sum(w["ticks"] for w in wins))
