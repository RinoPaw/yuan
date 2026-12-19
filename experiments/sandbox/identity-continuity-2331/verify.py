"""Synthetic-only regression for 2311's actual SQLite Side and the separate bath witness rule."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import selectors
import signal
import sqlite3
import subprocess
import sys
import tempfile

SOURCE = Path(__file__).resolve().parents[1] / "approve-2311" / "identity.py"
b = SOURCE.read_bytes()
assert hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest() == "d6cec9175d652644782e224844aedb951ace914d"
sys.path.insert(0, str(SOURCE.parent))
from identity import Identity, Side, open_sink

N, PAIR, ARM, RUN = 6, 0, "demo", "0:demo"
S = [1, 1, 24, 1, 1, 5100]
FIELDS = {"key","action","material","active_spell","origin","reader_material","reader_spell","product",
          "exit","exchange_peer","cut","before_first_crossing"}


def raw(t, k=-1, a=0, b=0, label="null", direction=0, decision="null", pre=S, post=S, end=None):
    row = [PAIR,ARM,t,k,a,b,0,0,label,direction,decision,pre,post,[[0]*4,[0]*4],[0,0],end]
    return json.dumps(row, separators=(",",":")).encode()


def pause():
    print("READY", flush=True)
    while True:
        signal.pause()


class Hook:
    """Only interpose scheduling. The old writer's actual INSERT/commit still execute."""
    def __init__(self, db, stage):
        self.db, self.stage, self.tick = db, stage, 0

    def execute(self, sql, *args):
        if sql == "BEGIN":
            self.tick += 1
        if sql.startswith("INSERT") and self.tick == 3 and self.stage == "before":
            pause()
        r = self.db.execute(sql, *args)
        if sql.startswith("INSERT") and self.tick == 3 and self.stage in ("half","full_uncommitted"):
            payload = args[0][2]
            try:
                json.loads(payload)
                partial = False
            except ValueError:
                partial = True
            assert partial == (self.stage == "half")
            pause()
        return r

    def commit(self):
        self.db.commit()
        if (self.tick, self.stage) in ((3,"after_commit"),(6,"after_final_commit")):
            pause()

    def rollback(self):
        self.db.rollback()


def writer(path, stage):
    db = open_sink(path)
    hook = Hook(db, stage)
    side = Side(hook,PAIR,ARM,fault="half" if stage=="half" else None)
    for t in range(1,N+1):
        side(raw(t, end="full-window" if t==N else None))
        assert side.failed is None
    db.close()


def recover(path, horizon):
    """Read-only protocol. Independent, trusted primary-ticket horizon; reject any gap or bad row."""
    if horizon is None:
        return [], "INCOMPLETE@unknown-end"
    rows = []
    try:
        with sqlite3.connect(path.as_uri()+"?mode=ro",uri=True) as db:
            if db.execute("PRAGMA quick_check").fetchall() != [("ok",)]:
                return rows, "INCOMPLETE@database"
            for t, text in db.execute("SELECT tick,data FROM notes WHERE run=? ORDER BY tick",(RUN,)):
                expected = len(rows)+1
                note = json.loads(text)
                if (type(note) != dict or set(note) != FIELDS or t != expected or t > horizon
                        or note["key"] != [PAIR, ARM, t] or note["cut"] != ("full-window" if t==horizon else None)):
                    return rows, f"INCOMPLETE@{expected}"
                rows.append(text)
    except (sqlite3.Error, ValueError, TypeError):
        return rows, f"INCOMPLETE@{len(rows)+1}"
    return rows, "COMPLETE" if len(rows)==horizon else f"INCOMPLETE@{len(rows)+1}"


def crash_trials(directory):
    healthy = directory / "reference.db"
    writer(healthy,"healthy")
    ref,status = recover(healthy,N)
    assert len(ref)==N and status=="COMPLETE"
    print(f"healthy rows={len(ref)} status={status}")
    for stage, length in (("before",2),("half",2),("full_uncommitted",2),("after_commit",3),("after_final_commit",6)):
        path = directory / (stage+".db")
        with subprocess.Popen([sys.executable,"-B",__file__,"--child",str(path),stage],
                              stdout=subprocess.PIPE, text=True) as p:
            try:
                with selectors.DefaultSelector() as sel:
                    sel.register(p.stdout,selectors.EVENT_READ)
                    assert sel.select(15), "hook timed out"
                    assert p.stdout.readline().strip()=="READY"
                p.kill()
                assert p.wait(timeout=10)==-signal.SIGKILL
            finally:
                if p.poll() is None:
                    p.kill()
                    p.wait(timeout=10)
        rows, status = recover(path,N)
        assert rows == ref[:length]
        assert status == ("COMPLETE" if length==N else f"INCOMPLETE@{length+1}")
        print(f"kill={stage} exit={p.returncode} recovered={len(rows)} equals_healthy_prefix=True status={status}")
    assert recover(healthy,None)[1]=="INCOMPLETE@unknown-end"
    for label in ("malformed","wrong_key","gap"):
        bad = directory/(label+".db")
        writer(bad,"healthy")
        with sqlite3.connect(bad) as db:
            if label=="gap":
                db.execute("DELETE FROM notes WHERE tick=3")
            else:
                val=ref[2][:len(ref[2])//2] if label=="malformed" else ref[1]
                db.execute("UPDATE notes SET data=? WHERE tick=3",(val,))
        rows, s = recover(bad,N)
        assert s=="INCOMPLETE@3" and rows==ref[:2]
        print(f"read_control={label} status={s}")
    print("read_control=no_primary_horizon status=INCOMPLETE@unknown-end")


def classify(out, ret, transitions):
    """Separate cross-bath activity witness. Every independently delimited ticket is accounted for.
    Each source step permits at most one state change; before/after are bits, observed on both
    sides of that step by a complete event recorder, not interpolated from periodic snapshots."""
    unknown = "UNKNOWN"
    if not (out["action"]=="export" and out["exit"]=="bath" and ret["action"]=="return"
            and out["material"] and out["material"]==ret["material"]
            and out["key"][:2]==ret["key"][:2] and out["active_spell"] not in (None,unknown)):
        return unknown
    start,end=out["key"][2],ret["key"][2]
    if not (start<end and len(transitions)==end-start-1):
        return unknown
    prev, broken = 1, False
    for t,(key,material,kind,before,after) in enumerate(transitions,start+1):
        if (key!=[*out["key"][:2],t] or material!=out["material"] or kind!="exhaustive_bath_step"
                or type(before) is not int or type(after) is not int or before not in (0,1)
                or after not in (0,1) or before!=prev):
            return unknown
        prev,broken=after,broken or after==0
    if prev!=1:  # active return contradicts last observed bath state
        return unknown
    return "OBSERVED_INTERRUPTED" if broken else "OBSERVED_ACTIVE_ACROSS_BATH"


def returns():
    observer=Identity(PAIR,ARM)
    outside=[0,1,24,2,1,5100]
    out=json.loads(observer.note(raw(1,2,0,1,"X:out",1,"accepted",S,outside)))
    for t in (2,3):
        observer.note(raw(t,pre=outside,post=outside))
    ret=json.loads(observer.note(raw(4,2,0,1,"X:in",-1,"accepted",outside,S)))
    m=out["material"]
    assert m==ret["material"] and out["active_spell"] in observer.closed and ret["active_spell"]=="UNKNOWN"
    def w(t,x,y,material=m,kind="exhaustive_bath_step"):
        return ([PAIR,ARM,t],material,kind,x,y)
    cases = [
        ("complete_active", [w(2,1,1),w(3,1,1)],"OBSERVED_ACTIVE_ACROSS_BATH"),
        ("deactivate_then_reactivate",[w(2,1,0),w(3,0,1)],"OBSERVED_INTERRUPTED"),
        ("material_and_endpoints_only",[],"UNKNOWN"),("missing_step",[w(3,1,1)],"UNKNOWN"),
        ("snapshots",[w(2,1,1,kind="snapshot"),w(3,1,1,kind="snapshot")],"UNKNOWN"),
        ("wrong_material",[w(2,1,1,"other"),w(3,1,1)],"UNKNOWN"),
        ("duplicate",[w(2,1,1),w(2,1,1)],"UNKNOWN"),
        ("inconsistent",[w(2,1,0),w(3,1,1)],"UNKNOWN"),
        ("inconsistent_return",[w(2,1,1),w(3,1,0)],"UNKNOWN"),
    ]
    for name,steps,expected in cases:
        result=classify(out,ret,steps)
        assert result==expected
        print(f"return={name} classification={result}")
    print("native_observer same_material=True old_local_spell=CLOSED return_active_spell=UNKNOWN")


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--child",nargs=2)
    args=p.parse_args()
    if args.child:
        writer(Path(args.child[0]),args.child[1])
    else:
        with tempfile.TemporaryDirectory(prefix="side-recovery-") as d:
            crash_trials(Path(d))
        returns()
        print("PASS synthetic_only=True kernel_imported=False model_seeds=0 model_tickets=0")

