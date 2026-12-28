"""Repeatable gate for the native endpoint tap. No assertions depend on seed outcomes."""
import hashlib
import importlib.util
import json
import random
from pathlib import Path

KEY = "S2-dev-LEO-20261220-1521-B:0"
FAIL = {"decode": "JSONDecodeError", "queue": "Full", "coverage": "OSError"}


def verify(k, ident, fx, tm):
    def new(arm, mode):
        return None if mode == "off" else tm.Tap(ident.Identity(0, arm), fault=mode)

    def native(arm, mode):
        draws, rows, tap = [], [], new(arm, mode)
        class Recorder(random.Random):
            def randrange(self, *args):
                val = super().randrange(*args)
                draws.append((args, val))
                return val
        result = k.pilot(0, arm, False, seed_text=KEY, make_rng=Recorder,
                         wire=rows.append, side=tap)
        assert len(draws) == len(rows)*5
        decoded = [json.loads(r) for r in rows]
        assert all(len(r) == 16 for r in decoded)
        assert [r[2] for r in decoded] == list(range(1,len(rows)+1))
        assert not any(r[-1] for r in decoded[:-1]) and decoded[-1][-1] == result["exit"]
        assert hashlib.sha256(b"\n".join(rows)+b"\n").hexdigest() == result["trace_sha256"]
        return (rows, decoded, draws, result), tap

    def check_fault(tap, mode):
        assert tap.failed == (3,FAIL[mode],"INCOMPLETE")
        assert tap.seen == 3 and len(tap.records) == 2
        assert [r[0][2] for r in tap.records] == [1,2]

    for arm in k.ARMS:
        baseline, _ = native(arm, "off")
        on, tap = native(arm, None)
        assert on == baseline and tap.failed is None and len(tap.records) == len(on[0])
        assert all(r[5:8] == (None,None,"NO_NATIVE_INTERIOR_SOURCE") for r in tap.records)
        assert all(x[-1] == "UNKNOWN" for x in tap.returned)
        for fault in FAIL:
            attempt, bad = native(arm, fault)
            assert attempt == baseline
            check_fault(bad, fault)
        print("NATIVE",arm,"rows",len(on[0]),"draws",len(on[2]),"exit",on[3]["exit"],
              "sha256",on[3]["trace_sha256"],"exports",sum(r[1]=="export" for r in tap.records),
              "returns",len(tap.returned),"open_active_exports_at_stop",len(tap.opened),
              "bytes/order/values/draws/cut/summary=equal faults=3/3_side_only")

    for horizon, number, reason in ((8,8,"full-window"),(50,46,"capacity-censor")):
        base,_ = fx.run(horizon, False, False)
        assert len(base[0]) == number and base[2][-1] == reason
        for breaks, verdict in ((False,"ACTIVE_ACROSS_COVERED_RESIDENCE"),(True,"INTERRUPTED")):
            primary, port = fx.run(horizon, breaks, True)
            fx.equal_primary(primary, base)
            assert fx.reading(port) == verdict
            port.fences.pop()
            assert fx.reading(port) == "UNKNOWN"
            for mode in (None,*FAIL):
                tap = new("hook2351",mode)
                observed = ([],[],[])
                for row,proposal,end in fx.primary(horizon):
                    observed[0].append(row); observed[1].append(proposal); observed[2].append(end)
                    tap(row)
                fx.equal_primary(observed, base)
                if mode is not None:
                    check_fault(tap,mode)
                else:
                    assert tap.failed is None and len(tap.records)==number
                    assert tap.returned==[("0:hook2351:X:L0",1,5,"UNKNOWN")]
        print("FIXTURE",reason,"rows",number,"ticket_identical_between_histories=True",
              "without_interior_source=UNKNOWN with_independent_source=continuous/interrupted",
              "missing_fence=UNKNOWN faults=6/6_side_only")
    print("GATE endpoint_noninterference=PASS native_interior_source=ABSENT",
          "merge=NO historical_return=UNKNOWN machine_power_loss=UNTESTED formal_seeds=0")


def read(mod, path):
    spec = importlib.util.spec_from_file_location(mod, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


if __name__=="__main__":
    root = Path(__file__).resolve().parent.parent
    verify(read("k",root/"s2-finite-bath/kernel.py"),read("ident",root/"approve-2311/identity.py"),
           read("fx",root/"native-hook-audit-2351/verify.py"),read("tm",root/"bath-source-1521/tap.py"))
