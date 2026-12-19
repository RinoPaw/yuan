"""Deterministic observer test: no model runner, kernels, seed files or RNG."""
import hashlib
import json
import sqlite3
from pathlib import Path
import runpy

RUN = (0, "bath2341")
M = "0:bath2341:X:L0"
COMPACT = lambda v: json.dumps(v, separators=(",", ":")).encode()
U = "UNKNOWN"


def scripted_tickets(horizon):
    """Scripted legal rows in the old 16-field format. Independent producer."""
    s = [1, 1, 24, 1, 1, 5100]
    ledger = [[0]*4, [0]*4]
    for t in range(1, horizon+1):
        before = list(s)
        k, a, b, c, sel, label, d, v = -1, 0, 0, 0, 0, "null", 0, "clock-null"
        if t in (1, 6) or (t >= 8 and t % 2 == 0):
            k, b, label, d, v = 2, s[3], "X:out", 1, "accepted"
            assert s[0] > 0
            s[0] -= 1; s[3] += 1; ledger[0][3] += 1
        elif t == 5:
            k, b, label, d, v = 2, 1, "X:out", -1, "accepted"
            s[0] += 1; s[3] -= 1; ledger[0][2] += 1
        elif t >= 7:
            k, a, label, d, v = 0, s[0], "X:produce", 1, "accepted"
            assert s[2] > 0
            s[0] += 1; s[2] -= 1; ledger[0][0] += 1
        end = "capacity-censor" if s[3] > 21 else "full-window" if t == horizon else None
        # Source reads these fixed proposals; no seed, no random calls.
        row = [*RUN,t,k,a,b,c,sel,label,d,v,before,s,ledger,[0,0],end]
        yield COMPACT(row), (k,a,b,c,sel), end
        if end: break


def synthetic_source(interrupted):
    """Distinct complete producer. A ticket can contain multiple ordered bath events.
    Holds are positive observations of exhaustive steps, not inferred from silence.
    This producer exists only in the fixture. Watermarks are independent of SQLite.
    """
    state, sequence = 1, 0
    program = {2: ("hold",), 3: ("off","on") if interrupted else ("hold","hold"), 4: ("hold",)}
    for tick, actions in program.items():
        frame = []
        for j, action in enumerate(actions, 1):
            old = state
            state = {"off":0, "on":1, "hold":state}[action]
            sequence += 1
            frame.append([*RUN,tick,j,sequence,M,action,old,state])
        yield tick, sequence, tuple(COMPACT(event) for event in frame)


class Side:
    def __init__(self, fault=None):
        self.db = sqlite3.connect(":memory:")
        self.db.execute("CREATE TABLE log(t INTEGER, j INTEGER, payload BLOB, PRIMARY KEY(t,j))")
        self.fault, self.failed = fault, None

    def accept(self,tick,body):
        if self.failed is not None: return
        try:
            with self.db:
                if self.fault == ("before",tick): raise OSError("before")
                for j,event in enumerate(body,1):
                    self.db.execute("INSERT INTO log VALUES (?,?,?)",(tick,j,event))
                    if self.fault == ("first-event",tick): raise OSError("first-event")
                if self.fault == ("precommit",tick): raise OSError("precommit")
        except (sqlite3.Error,OSError) as error:
            self.failed = (tick,str(error))  # A: no subsequent side writes; no physics feedback

    def read(self):
        return [json.loads(x) for (x,) in self.db.execute("SELECT payload FROM log ORDER BY t,j")]


def observe(Identity,interrupted,enabled,horizon=50,fault=None):
    src = iter(synthetic_source(interrupted))
    side = Side(fault) if enabled else None
    raw_rows, proposals, ends, watermarks, notes = [], [], [], {}, {}
    who = Identity(*RUN) if enabled else None
    for raw, proposal, end in scripted_tickets(horizon):
        raw_rows.append(raw); proposals.append(proposal); ends.append(end)  # irrevocable primary side
        t = len(raw_rows)
        if 2 <= t <= 4:
            stamp, watermark, events = next(src); assert stamp == t
            watermarks[t] = watermark   # trusted producer, never derived from successful side writes
        else:
            events = ()
        if side is not None and side.failed is None:
            note = json.loads(who.note(raw))
            side.accept(t,events)
            if side.failed is None and t in (1,5): notes[t] = note
    events,failed = (side.read(),side.failed) if enabled else ([],None)
    if enabled: side.db.close()
    return (raw_rows,proposals,ends), (notes,watermarks,events,failed)


def verdict(classify,notes,marks,events):
    if set(notes)!={1,5} or set(marks)!={2,3,4}: return U
    out, ret = notes[1], notes[5]
    if out["key"]!=[*RUN,1] or ret["key"]!=[*RUN,5] or ret["active_spell"]!=U: return U
    if any(type(marks[t]) is not int or marks[t] <= (marks[t-1] if t>2 else 0) for t in (2,3,4)): return U
    expected = [(t,j,i) for t in (2,3,4) for j,i in enumerate(
                range((marks[t-1] if t>2 else 0)+1,marks[t]+1),1)]
    if len(expected)!=len(events): return U
    steps = []
    for (t,j,i),e in zip(expected,events):
        if len(e)!=9 or e[:5]!=[*RUN,t,j,i] or e[5]!=out["material"]: return U
        action,x,y=e[6:]
        if type(x) is not int or type(y) is not int or x not in (0,1) or y not in (0,1): return U
        if (x,y) not in {"hold":[(0,0),(1,1)],"off":[(1,0)],"on":[(0,1)]}.get(action,[]): return U
        steps.append(([*RUN,i],e[5],"exhaustive_bath_step",x,y))
    # 2331's classifier requires one observed event per index. Use ordered event IDs,
    # including the two independently delimited endpoints; do not collapse ticket 3.
    return classify({**out,"key":[*RUN,0]}, {**ret,"key":[*RUN,len(expected)+1]}, steps)


def verify(Identity,classify):
    for h in (8,50):
        ref,_ = observe(Identity,False,False,h)
        def match(result):
            rows,proposals,ends=result
            assert rows==ref[0] and [json.loads(r) for r in rows]==[json.loads(r) for r in ref[0]]
            assert all(len(json.loads(r))==16 for r in rows) and [json.loads(r)[2] for r in rows]==list(range(1,len(rows)+1))
            assert proposals==ref[1] and ends==ref[2] and ends[-1]==("full-window" if h==8 else "capacity-censor")
        for interrupted,wanted in ((False,"OBSERVED_ACTIVE_ACROSS_BATH"),(True,"OBSERVED_INTERRUPTED")):
            actual,(notes,marks,events,failed)=observe(Identity,interrupted,True,h)
            match(actual)
            assert failed is None and notes[1]["material"]==notes[5]["material"]==M
            assert notes[5]["active_spell"]==U and verdict(classify,notes,marks,events)==wanted
            assert marks=={2:1,3:3,4:4}
            print(f"horizon={h} bath_events={len(events)} return={wanted} local_spell=UNKNOWN")
        wire_hash = hashlib.sha256(b'\n'.join(ref[0])+b'\n').hexdigest()
        print(f"main rows={len(ref[0])} end={ref[2][-1]} wire_sha256={wire_hash} bytes/order/values/proposals/cut=identical")
        for stage in ("before","first-event","precommit"):
            trial,(notes,marks,events,failed)=observe(Identity,True,True,h,(stage,3))
            match(trial)
            assert failed==(3,stage) and [e[2] for e in events]==[2] and 5 not in notes and verdict(classify,notes,marks,events)==U
            print(f"fault={stage}@3 first_incomplete=3 visible_event_ids={[e[4] for e in events]} main_end={len(ref[0])} policy=A")
    raw_off,_=observe(Identity,True,False)
    assert raw_off==ref  # disabling switch does not select latent history
    _,(notes,marks,ev,_)=observe(Identity,True,True)
    wrong=[r[:] for r in ev]; wrong[1][5]="another-material"
    before=[r[:] for r in ev]; before[2][7]=1
    cross=[r[:] for r in ev]; cross[1][1]="other-run"
    snap=[r[:] for r in ev]; snap[1][6]="snapshot"
    probes={"no_events":ev[:0],"missing_event":ev[:1]+ev[2:],"missing_last":ev[:-1],
            "duplicate":ev[:2]+ev[1:2]+ev[3:],"reordered":[ev[0],ev[2],ev[1],ev[3]],
            "other_material":wrong,"other_run":cross,"bad_transition":before,"snapshot":snap}
    for name,data in probes.items(): assert verdict(classify,notes,marks,data)==U,name
    assert verdict(classify,notes,{},ev)==verdict(classify,{1:notes[1]},marks,ev)==U
    print(f"unknown_controls={len(probes)+2} wrong_upgrades=0 real_return=UNKNOWN native_bath_source=absent")
    print("PASS synthetic_only kernel_runs=0 model_seeds=0 machine_power_loss=untested")


if __name__=="__main__":
    prior=runpy.run_path(str(Path(__file__).resolve().parents[1]/"identity-continuity-2331"/"verify.py"))
    verify(prior["Identity"],prior["classify"])
