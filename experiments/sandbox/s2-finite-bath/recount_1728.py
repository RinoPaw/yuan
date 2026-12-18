#!/usr/bin/env python3
"""Verify b60f6d9 bytes on recorded tickets only. No pilot() or RNG calls."""
import base64
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
from time import perf_counter
import kernel as k

START=(1,1,24,1,1,5100)
ARCHIVE_SHA="4b8addffb8f9ff905e84ec2dd77848ff0d12b2f9f8e6b9c61f0986c2bd1c3e1b"


def account(kid, sig, decision, hit, p, bp, e, be, ledger, fuel):
    return k.record_ticket(kid,sig,decision,hit,p,bp,e,be,ledger,fuel)


def crossing_test():
    # Real native X bath transfer on K_X=21, local slot 0 active and partner slot 21 empty.
    pre=(1,1,24,21,1,5100)
    post,sig,decision=k.transition(pre,2,0,21,0,0,k.ARMS["mutual"])
    assert not k.cut(pre) and k.cut(post)
    assert post==(0,1,24,22,1,5100) and sig==1 and decision=="accepted"
    p=Counter({"X:out":20});bp=p.copy()
    e=Counter({"X:out+":20});be=e.copy()
    ledger=[[20,0,0,20],[0,0,0,0]];fuel=[0,0]
    marked=account(2,sig,decision,True,p,bp,e,be,ledger,fuel)
    assert [p["X:out"],e["X:out+"],ledger[0][3]]==[21,21,21]
    assert [bp["X:out"],be["X:out+"]]==[20,20]
    assert marked=={"key":"X:out","signed_key":"X:out+","decision":"accepted"}
    assert not k.opportunity_eligible({"eligible_by_signed_key":{"X:out+":20,"Y:out+":20,"fuel:in+":1},
                                       "eligible_before_exit_by_signed_key":{"X:out+":19,"Y:out+":20,"fuel:in+":1}})
    print("PASS crossing fixture K_X 21->22: material L_X 20->21; in-risk numerator and denominator stay 20; crossing=1")


def recount(folder):
    raw=gzip.decompress(base64.b64decode((folder/"first-batch.jsonl.gz.b64").read_bytes()))
    assert hashlib.sha256(raw).hexdigest()==ARCHIVE_SHA
    capture=json.loads((folder/"first-batch.json").read_text())
    summary={(a["pair"],a["arm"]):a for a in capture["pilot_rows"]}
    result={}
    total=Counter()
    for line in raw.splitlines(keepends=True):
        pair,arm,tick,kid,ar,pr,sr,sel,label,sig,decision,pre,post,led,fs,end=json.loads(line)
        total["tickets"]+=1
        if tick==1:
            ident=(pair,arm)
            assert ident not in result
            state=START
            p,bp,e,be,d=(Counter() for _ in range(5))
            ledger=[[0]*4 for _ in (0,1)];fuel=[0,0]
            digest=hashlib.sha256()
        assert ident==(pair,arm) and ident not in result and tuple(pre)==state
        assert label==(k.NAMES[kid] if kid>=0 else "null")
        result_step=k.transition(state,kid,ar,pr,sr,sel,k.ARMS[arm])
        assert result_step==(tuple(post),sig,decision), (ident,tick)
        hit=k.cut(post)
        crossing=account(kid,sig,decision,hit,p,bp,e,be,ledger,fuel)
        d[decision]+=1
        assert led==ledger and fs==fuel and sum(pre)==sum(post)
        for i,(inc,rev,r,loss) in enumerate(ledger):
            assert post[i]-START[i]==inc-rev+r-loss
            assert post[i+3]-START[i+3]==loss-r
        assert post[2]-START[2]==fuel[0]-fuel[1]-sum(x[0]-x[1] for x in ledger)
        assert post[5]-START[5]==fuel[1]-fuel[0]
        assert end==("capacity-censor" if hit else "full-window" if tick==1024 else None)
        assert sum(p.values())==tick
        digest.update(line)
        state=tuple(post)
        if not end:
            continue
        row={"pair":pair,"arm":arm,"ticks":tick,"exit":end,"end":post,
             "disposition":k.classify(state,START,ledger,hit),
             "four_counts_order_Iplus_Iminus_R_L":ledger,"fuel_in_out":fuel,
             "key_proposals":dict(p),"eligible_by_signed_key":dict(e),"decisions":dict(d),
             "trace_sha256":digest.hexdigest()}
        assert row==summary[ident], (ident,row,summary[ident])
        row["key_proposals_before_exit"]=dict(bp)
        row["eligible_before_exit_by_signed_key"]=dict(be)
        row["tickets_before_exit"]=sum(bp.values())
        row["crossing_ticket"]={"tick":tick,**crossing} if crossing else None
        result[ident]=row
    assert result.keys()==summary.keys()
    counts={}
    for arm in k.ARMS:
        selected=[r for (pair,name),r in result.items() if name==arm]
        assert len(selected)==8
        p=[sum(r["key_proposals_before_exit"].get(i+":out",0) for r in selected) for i in ("X","Y")]
        n=[sum(r["eligible_before_exit_by_signed_key"].get(i+":out+",0) for r in selected) for i in ("X","Y")]
        l=[sum(r["four_counts_order_Iplus_Iminus_R_L"][i][3] for r in selected) for i in (0,1)]
        f=[sum(r["fuel_in_out"][i] for r in selected) for i in (0,1)]
        assert n==l
        counts[arm]=[p,n,f]
    assert counts=={"mutual":[[632,582],[28,24],[445,392]],"weak":[[632,582],[26,15],[436,398]]}
    passes=[pair for pair in range(8) if all(k.opportunity_eligible(result[pair,n]) for n in k.ARMS)]
    assert passes==capture["calibration_pairs_meeting_exposure_gate"]==[]
    max_out=max(x[3] for r in result.values() for x in r["four_counts_order_Iplus_Iminus_R_L"])
    n_returns=sum(x[2] for r in result.values() for x in r["four_counts_order_Iplus_Iminus_R_L"])
    hits=sum(r["crossing_ticket"] is not None for r in result.values())
    assert (total["tickets"],max_out,n_returns,hits)==(16384,8,0,0)
    assert sum(r["tickets_before_exit"] for r in result.values())==16384
    print("PASS exact legacy rows; archive SHA-256",ARCHIVE_SHA)
    print(json.dumps(dict(tickets=total["tickets"],arms=counts,max_per_family_window=max_out,
                          passing_pairs=passes,template_returns=n_returns,crossing=hits,full=16),ensure_ascii=False))


if __name__=="__main__":
    start=perf_counter()
    crossing_test()
    recount(Path(__file__).resolve().parent)
    print(f"Offline read and verification wall-clock: {perf_counter()-start:.3f}s; no trajectory generated")
