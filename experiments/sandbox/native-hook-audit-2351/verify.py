"""2351 read-only port contract. Only scripted integers; no model, randomness, files or seeds."""
import hashlib
import json


def pack(x):
    return json.dumps(x, separators=(",", ":")).encode()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


EPOCH, MAT = "fixture/residence-1", "X:L0"


def primary(horizon):
    # Draw-free 16-field producer adapted from bath-sidecar-2341:14-36;
    # the observer has no reference to this generator, state or stop condition.
    s = [1, 1, 24, 1, 1, 5100]
    led = [[0]*4 for _ in range(2)]
    for tick in range(1, horizon + 1):
        old = list(s)
        k,a,b,c,v,d,label,sel = -1,0,0,0,"clock-null",0,"null",0
        if tick in (1,6) or tick >= 8 and tick % 2 == 0:
            assert s[0] > 0
            k,b,label,d,v = 2,s[3],"X:out",1,"accepted"
            s[0] -= 1; s[3] += 1; led[0][3] += 1
        elif tick == 5:
            k,b,label,d,v = 2,1,"X:out",-1,"accepted"
            s[0] += 1; s[3] -= 1; led[0][2] += 1
        elif tick >= 7:
            assert s[2] > 0
            k,a,label,d,v = 0,s[0],"X:produce",1,"accepted"
            s[0] += 1; s[2] -= 1; led[0][0] += 1
        stop = "capacity-censor" if s[3] > 21 else "full-window" if tick == horizon else None
        assert sum(s) == sum(old)
        yield pack((0,"hook2351",tick,k,a,b,c,sel,label,d,v,old,s,led,[0,0],stop)), (k,a,b,c,sel), stop
        if stop: break


def source(interrupt):
    """Producer-owned start, event sequence and coverage fence; never takes a hook or main tickets."""
    # Export/return delimit a known residence in this scripted source. Background events
    # are part of the global sequence. Events include an off/on pair at one model time.
    script = ((MAT,1,1), ("Y:B0",1,0), (MAT,1,0) if interrupt else (MAT,1,1),
              (MAT,0,1) if interrupt else (MAT,1,1), (MAT,1,1))
    open_ = pack((EPOCH,MAT,"export",1,0))  # external fence emitted by source at export
    events = tuple(pack((EPOCH,i,m,old,new)) for i,(m,old,new) in enumerate(script,1))
    close = pack((EPOCH,MAT,"return",5,len(script),sha(b"\n".join(events))))
    return open_, events, close


class Port:
    """Only bytes cross the boundary. No state, RNG, gate or return-value channel."""
    def __init__(self, fault):
        self.fault = fault
        self.failed = None
        self.main = []; self.events = []; self.fences = []
        self.bound = {}

    def offer(self, lane, raw):
        if self.failed is not None: return
        try:
            if type(raw) is not bytes: raise TypeError("immutable input required")
            target = {"main":self.main,"event":self.events,"fence":self.fences}[lane]
            if self.fault == (lane,len(target)):
                if lane == "main": raise ValueError("injected identity decode error")
                if lane == "event": raise BufferError("injected full data queue")
                raise OSError("injected coverage write failure")
            if lane == "main":
                # Known synthetic roster: X local seat 0 is exported into bath seat 1 at t=1;
                # at t=5 rank 1 selects the second active bath seat. For this fixed fixture only.
                q = json.loads(raw)
                t = q[2]
                if t in (1,5) and q[0:2] == [0,"hook2351"] and q[3:6] == [2,0,1] and q[10] == "accepted":
                    if (t,q[9],q[11][0],q[11][3]) in ((1,1,1,1),(5,-1,0,2)):
                        self.bound[t] = (EPOCH,MAT,"export" if t == 1 else "return")
            target.append(raw)  # toy atomic handoff, never holds a producer lock
        except Exception as err:  # only the observer boundary, never the physics producer
            self.failed = ("INCOMPLETE",lane,type(err).__name__)


def run(horizon, interrupted, enabled, fault=None):
    # Source is identical for ON/OFF, has no reference to the tap; main alone owns cut.
    start, es, close = source(interrupted)
    port = Port(fault) if enabled else None
    rows, proposals, ends = [],[],[]
    for raw, prop, end in primary(horizon):
        rows.append(raw); proposals.append(prop); ends.append(end)
        tick = len(rows)
        if port is not None:
            port.offer("main",raw)
            # Fixed fixture delivery schedule interleaves two separately owned source channels.
            if tick == 1: port.offer("fence",start)
            if tick == 2: port.offer("event",es[0])
            if tick == 3:
                for frame in es[1:4]: port.offer("event",frame)
            if tick == 4: port.offer("event",es[-1])
            if tick == 5: port.offer("fence",close)
    return (rows,proposals,ends),port


def reading(p):
    if p is None or p.failed or len(p.fences) != 2: return "UNKNOWN"
    a,b = map(json.loads,p.fences)
    if a != [EPOCH,MAT,"export",1,0] or b[:4] != [EPOCH,MAT,"return",5]: return "UNKNOWN"
    if p.bound.get(1) != tuple(a[:3]) or p.bound.get(5) != tuple(b[:3]): return "UNKNOWN"
    if len(p.main) < 5: return "UNKNOWN"
    export, ret = (json.loads(p.main[i-1]) for i in (1,5))
    if [(q[0:3],q[3],q[9:11]) for q in (export,ret)] != [
            ([0,"hook2351",1],2,[1,"accepted"]),([0,"hook2351",5],2,[-1,"accepted"])]: return "UNKNOWN"
    if b[4] != len(p.events) or b[5] != sha(b"\n".join(p.events)): return "UNKNOWN"
    active = 1; broke = False
    for i,raw in enumerate(p.events,1):
        epoch,seq,m,x,y = json.loads(raw)
        if epoch != EPOCH or i != seq or x not in (0,1) or y not in (0,1): return "UNKNOWN"
        if m == MAT:
            if active != x: return "UNKNOWN"
            active = y; broke |= (y == 0)
    if active != 1: return "UNKNOWN"
    return "INTERRUPTED" if broke else "ACTIVE_ACROSS_COVERED_RESIDENCE"


def equal_primary(a,b):
    ar,ap,ae = a; br,bp,be = b
    assert ar == br and b"\n".join(ar) == b"\n".join(br)
    av,bv = [json.loads(x) for x in ar],[json.loads(x) for x in br]
    assert av == bv and all(len(r)==16 for r in av)
    assert [r[2] for r in av] == list(range(1,len(ar)+1))
    assert ap == bp and ae == be and all(x is None for x in ae[:-1])


def main():
    for h,n,reason in ((8,8,"full-window"),(50,46,"capacity-censor")):
        baseline,_ = run(h,False,False)
        assert len(baseline[0]) == n and baseline[2][-1] == reason
        for interrupted in (False,True):
            data,sink = run(h,interrupted,True)
            equal_primary(baseline,data)
            assert reading(sink) == ("INTERRUPTED" if interrupted else "ACTIVE_ACROSS_COVERED_RESIDENCE")
            for fault in (("main",2),("event",2),("fence",1)):
                bad,p = run(h,interrupted,True,fault); equal_primary(baseline,bad)
                assert p.failed[:2] == ("INCOMPLETE",fault[0]) and reading(p) == "UNKNOWN" and len(p.main) < n
        print("ON_OFF",reason,"rows",n,"raw/order/values/proposals/cut=equal",
              "sha256",sha(b"\n".join(baseline[0])+b"\n"))
    for case in ("missing_open","missing_close","tail_loss","mid_loss","reorder","duplicate","wrong_epoch","mutated_value","wrong_return_material","self_count"):
        _,p = run(8,False,True)
        if case == "missing_open": p.fences.pop(0)
        if case == "missing_close": p.fences.pop()
        if case == "tail_loss": p.events.pop()
        if case == "mid_loss": p.events.pop(2)
        if case == "reorder": p.events[2:4] = reversed(p.events[2:4])
        if case == "duplicate": p.events[2] = p.events[3]
        if case == "wrong_epoch": p.events[0] = p.events[0].replace(EPOCH.encode(),b"epoch-other")
        if case == "mutated_value": p.events[0] = pack((EPOCH,1,MAT,1,0))
        if case == "wrong_return_material": p.bound[5] = (EPOCH,"X:other","return")
        if case == "self_count":  # surviving stream self-consistent but no source-owned closing fence
            p.events.pop(); p.fences.pop()
        assert reading(p) == "UNKNOWN",case
    print("VERDICTS continuous=ACTIVE_ACROSS_COVERED_RESIDENCE off_on=INTERRUPTED controls=10/10_UNKNOWN")
    print("A_FAILURE comparisons=12/12 primary_equal; note_decode/data_queue/fence_store: side_only")
    print("NATIVE not_connected return=UNKNOWN whole_machine_power_loss=UNTESTED formal_seeds=0")
if __name__ == "__main__":
    main()
