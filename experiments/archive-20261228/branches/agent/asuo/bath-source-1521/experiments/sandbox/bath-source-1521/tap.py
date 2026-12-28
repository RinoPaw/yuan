"""Read-only endpoint tap; no interior activity producer exists in the native kernel."""
import json
from queue import Queue


class Tap:
    def __init__(self, identity, *, fault=None, at=3):
        self.identity = identity
        self.q = Queue(maxsize=1)
        self.fault, self.at = fault, at
        self.seen = 0
        self.failed = None
        self.records = []
        self.opened = {}   # known exported *active* materials only
        self.returned = []
        self.coverage = "NO_NATIVE_INTERIOR_SOURCE"

    def __call__(self, raw):
        if self.failed is not None:
            return
        self.seen += 1
        try:
            fault = self.fault if self.seen == self.at else None
            if fault == "queue":
                self.q.put_nowait(b"occupied")    # actual Queue.full on next offer
            self.q.put_nowait(b"[" if fault == "decode" else raw)
            row = json.loads(self.identity.note(self.q.get_nowait()))
            tick, action, mat = row["key"][2], row["action"], row["material"]
            assert tick == self.seen
            # Material/spell binding is observer-owned. These are endpoint observations;
            # null inner values MUST NOT be interpreted as evidence of no activity change.
            entry, leave = None, None
            if action == "export":
                assert mat not in self.opened
                entry = tick
            elif action == "return":
                entry, leave = self.opened.get(mat), tick
                assert row["active_spell"] == "UNKNOWN"
            record = (tuple(row["key"]), action, mat, entry, leave,
                      None, None, self.coverage, row["cut"])
            # Only a declaration of UNavailability; it cannot certify source coverage.
            if fault == "coverage":
                raise OSError("injected coverage-status write failure")
            self.records.append(record)
            if action == "export":
                self.opened[mat] = tick
            if action == "return":
                self.opened.pop(mat, None)
                self.returned.append((mat, entry, leave, "UNKNOWN"))
        except Exception as err:  # only the observer; no model exceptions caught
            self.failed = self.seen, type(err).__name__, "INCOMPLETE"
