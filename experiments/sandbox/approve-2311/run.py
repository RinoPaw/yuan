"""APPROVE-20261219-2311, native paired experiment. Run from immutable prereg/codelock."""
import argparse,hashlib,json,math,random,sqlite3,statistics,sys,zipfile,os
from pathlib import Path
from collections import Counter
from contextlib import closing
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"s2-finite-bath"))
import kernel as k
from identity import Side,open_sink
H=lambda x:hashlib.sha256(x).hexdigest()
def digest(rows):return H(b"".join(x+b"\n" for x in rows))
def native(i,arm,side=None):
    seed="S2-dev-APPROVE-20261219-2311:"+str(i)
    clock=random.Random(int.from_bytes(hashlib.sha256((seed+":clock").encode()).digest(),"big"))
    draws=[]; holds=[]; rows=[]
    class Logged(random.Random):
        def randrange(self,n):
            v=super().randrange(n);draws.append((n,v));return v
    def gate():
        u=clock.randrange(55);holds.append(u);return arm=="weak" or u<41
    report=k.pilot(i,arm,False,seed_text=seed,make_rng=Logged,gate=gate,wire=rows.append,side=side)
    assert report["ticks"]==len(rows)==len(holds) and len(draws)==5*len(rows)
    assert digest(rows)==report["trace_sha256"]
    return rows,draws,holds,report
def bath_release(s):
    # log(C(cap,final)/C(cap,initial)); short product has no cancellation.
    v=0.
    for cap,initial,final in zip((86016,86016,6800),(1,1,5100),s[3:]):
        lo,hi=sorted((initial,final))
        a=sum(math.log((cap-j)/(j+1)) for j in range(lo,hi))
        v+=a if final>=initial else -a
    return v
def stats(xs):
    m=statistics.mean(xs);se=statistics.stdev(xs)/math.sqrt(len(xs));return {"n":len(xs),"mean":m,"SE":se,"half3":3*se,"lo3":m-3*se,"hi3":m+3*se}
def batch(out):
    out=Path(out);out.mkdir(parents=True,exist_ok=False)
    wins=[];faultlog=[];manifest=[]
    k.guard_test()
    with zipfile.ZipFile(out/"traces.zip","x",compression=zipfile.ZIP_DEFLATED,compresslevel=4) as traces:
        try: db=open_sink(out/"notes.sqlite"); backend_error=None
        except (OSError,sqlite3.Error) as e: db=None;backend_error=str(e)
        for i in range(386):
            for arm in ("mutual","weak"):
                off,od,oc,orr=native(i,arm); sid=Side(db,i,arm)
                if backend_error is not None: sid.failed={"from_tick":1,"status":"INCOMPLETE","error":backend_error}
                rows,dr,cl,r=native(i,arm,sid)
                assert rows==off and dr==od and cl==oc and r==orr
                prefix=f"{i:03}/{arm}";raw=b"".join(x+b"\n" for x in rows)
                traces.writestr(prefix+".jsonl",raw)
                ns=[]
                if backend_error is None:
                    try:
                        with closing(sqlite3.connect(out/"notes.sqlite")) as check:
                            ns=[x[0].encode() for x in check.execute("SELECT data FROM notes WHERE run=? ORDER BY tick",(sid.key,))]
                    except (OSError,sqlite3.Error) as e:
                        backend_error=str(e);sid.failed={"from_tick":1,"status":"INCOMPLETE","error":backend_error};ns=[]
                assert len(ns)==(sid.failed["from_tick"]-1 if sid.failed else len(rows))
                notes=b"".join(x+b"\n" for x in ns);traces.writestr(prefix+".side.jsonl",notes)
                manifest.append({"path":prefix,"old_sha256":H(raw),"side_sha256":H(notes),"draw_sha256":H(json.dumps([dr,cl],separators=(",",":")).encode()),"side_status":sid.failed or "COMPLETE"})
                occ=[0,0];opp=[Counter(),Counter()]; obs=[0,0]
                for row in rows:
                    _,_,_,key,a,b,c,sel,label,d,v,s,t,ld,fu,end=json.loads(row)
                    for f in range(2):occ[f]+=s[f]
                    if key in (0,1) and d:
                        opp[key][("+" if d>0 else "-")+(":accepted" if v=="accepted" else ":rejected")]+=1
                for f in range(2):
                    if not sid.failed:assert occ[f]==sum(sid.id.residence[f].values())
                l=r["four_counts_order_Iplus_Iminus_R_L"]; fuel=r["fuel_in_out"]
                wins.append({"pair":i,"arm":arm,"ticks":len(rows),"exit":r["exit"],"occ_pp":[100*x/(32*len(rows)) for x in occ],
                  "J":sum(z[0]-z[1] for z in l),"net_fuel":fuel[0]-fuel[1],"bath_release":bath_release(r["end"]),
                  "ledgers":l,"fuel":fuel,"eligible_accept":opp,"side":sid.failed or "COMPLETE","by_origin":sid.id.residence,
                  "issued":len(sid.id.issued),"closed":len(sid.id.closed),"actions":sid.id.actions,
                  "readers":{"%d:%s:%d"%t:a for t,a in sid.id.readers.items()},"last":r["end"]})
                # Per-run data is archived; discard DB copy to bound its high-water mark.
                if backend_error is None:
                    try: db.execute("DELETE FROM notes WHERE run=?",(sid.key,))
                    except (OSError,sqlite3.Error) as e: backend_error=str(e)
                if i==0 and backend_error is None and not sid.failed:
                    for fail in ("before","half","flush"):
                        si=Side(db,i,arm,fail);rr,dd,cc,report=native(i,arm,si)
                        assert rr==off and dd==od and cc==oc and report==orr and si.failed["from_tick"]==3
                        with closing(sqlite3.connect(out/"notes.sqlite")) as reader:
                            rec=reader.execute("SELECT tick,data FROM notes WHERE run=? ORDER BY tick",(si.key,)).fetchall()
                        assert [a for a,_ in rec]==[1,2] and [b.encode() for _,b in rec]==ns[:2]
                        faultlog.append([arm,fail,si.failed,len(rr),len(dd),[1,2]])
                        db.execute("DELETE FROM notes WHERE run=?",(si.key,))
        if db is not None:
            try: db.close()
            except sqlite3.Error: pass
    # These files belong exclusively to this run; published archive is independent.
    for name in ("notes.sqlite","notes.sqlite-shm","notes.sqlite-wal"):
        try:(out/name).unlink(missing_ok=True)
        except OSError:pass
    for nm,val in [("windows.json",wins),("manifest.json",manifest),("faults.json",faultlog)]:
        (out/nm).write_text(json.dumps(val,sort_keys=True,separators=(",",":"))+"\n")
    cohorts={}
    for f,N in enumerate((386,141)):
        w=wins[:2*N];pairs=list(zip(w[::2],w[1::2]))
        ag=stats([m["occ_pp"][f]-g["occ_pp"][f] for m,g in pairs])
        flow=stats([m["J"]-g["J"] for m,g in pairs]);bath=stats([m["bath_release"]-g["bath_release"] for m,g in pairs])
        cut=sum(x["exit"]!="full-window" for x in w);bad=sum(x["side"]!="COMPLETE" for x in w)
        gates={"precision":ag["half3"]<=.5,"separated":abs(ag["mean"])>ag["half3"],
               "net_flow_match":flow["lo3"]>=-.5 and flow["hi3"]<=.5,"bath_proxy_match":bath["lo3"]>=-1 and bath["hi3"]<=1,
               "complete_exposure":cut==0,"complete_identity":bad==0}
        cohorts["XY"[f]]={"occ_S_minus_G_pp":ag,"internal_net_events_S_minus_G":flow,"bath_proxy_S_minus_G":bath,
                           "censored_arms":cut,"gates":gates,"eligible":all(gates.values())}
    ac=Counter();rd=Counter()
    for w in wins:
        if w["side"]=="COMPLETE": ac.update(w["actions"]);rd.update(w["readers"])
    res={"approval":"APPROVE-20261219-2311","cohorts":cohorts,"windows":len(wins),"pairs":len(wins)//2,"tickets":sum(w["ticks"] for w in wins),
         "cut":sum(w["exit"]!="full-window" for w in wins),"full":sum(w["exit"]=="full-window" for w in wins),
         "identity_complete":sum(w["side"]=="COMPLETE" for w in wins),"identity_actions":ac,"identity_readers":rd,
         "issued":sum(w["issued"] for w in wins),"closed":sum(w["closed"] for w in wins),"fault_checks_passed":len(faultlog),
         "on_off_byte_draw_cut_checked":len(manifest),"formal_seeds_used":0,
         "selectivity":"PASS_AT_THIS_DESIGN" if all(w["eligible"] for w in cohorts.values()) else "NO_GO_AT_THIS_DESIGN",
         "files":{n:H((out/n).read_bytes()) for n in ("windows.json","manifest.json","faults.json","traces.zip")}}
    (out/"results.json").write_text(json.dumps(res,indent=2,sort_keys=True)+"\n");print(json.dumps(res,sort_keys=True))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--out",required=True);batch(p.parse_args().out)
