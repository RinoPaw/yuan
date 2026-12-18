"""0529. Literal mock input, no kernel, seed, archived ticket or real RNG."""
import argparse
from dataclasses import dataclass, field
from hashlib import sha256
import json
import os
from pathlib import Path
import tempfile


# Entirely new, manufactured input. State is count-only; outcomes and annotations
# are supplied, never selected by, or conditioned on, the record writer.
EVENTS = (
    ((0, 1, 0, 0, 10), "produce", 1, "accepted", "activate", "M1", "M1@1"),
    ((0, 0, 1, 0, 20), "produce", -1, "accepted", "reverse", "M1", "M1@1"),
    ((0, 1, 0, 0, 30), "produce", 1, "accepted", "activate", "M1", "M1@3"),
    ((2, 1, 0, 0, 40), "export", 1, "accepted", "export", "M1", "M1@3"),
    ((2, 1, 0, 0, 50), "export", -1, "accepted", "return", "M1", "UNKNOWN"),
    ((-1, 0, 0, 0, 60), "null", 0, "clock-null", "clock-null", None, None),
)
NAMES = ("k", "a", "idx", "c", "sel")
FAULTS = ("before", "half", "flush")
DEFAULT_TICK = 3


def encode(value):
    return json.dumps(value, ensure_ascii=True, separators=(",", ":")).encode() + b"\n"


def digest(data):
    return sha256(data).hexdigest()


@dataclass
class Clock:
    rows: list = field(default_factory=list)
    draws: list = field(default_factory=list)
    counts: list = field(default_factory=lambda: [[0, 0, 0, 0], [0, 0, 0, 0]])
    state: tuple = (1, 1, 3, 0, 0, 3)

    def take(self, tick, name, value):
        self.draws.append((tick, name, value))
        return value

    def seal(self, tick, event):
        values, label, sign, verdict, *_ = event
        k, a, idx, c, sel = (self.take(tick, n, v) for n, v in zip(NAMES, values))
        s = self.state
        t = list(s)
        if verdict == "accepted":
            if k == 0:
                t[0] += sign
                t[2] -= sign
                self.counts[0][int(sign < 0)] += 1
            elif k == 2:
                t[0] -= sign
                t[3] += sign
                self.counts[0][3 if sign > 0 else 2] += 1
        self.state = tuple(t)
        self.rows.append(encode([0, "mock0529", tick, k, a, idx, c, sel, label, sign,
                                 verdict, s, t, self.counts, [0, 0], None]))

    def wire(self):
        return b"".join(self.rows)


class SideWriteFailure(OSError):
    pass


class Aborted(RuntimeError):
    def __init__(self, tick):
        super().__init__(f"side write failed at {tick}; whole run stopped")
        self.tick = tick


class Writer:
    """One private staging file per ticket; only published/ is the reader API."""
    def __init__(self, attempt):
        self.root = Path(attempt)
        self.root.mkdir()  # exclusive, never resume an old generation
        self.out = self.root / "published"
        self.tmp = self.root / "stage"
        self.out.mkdir()
        self.tmp.mkdir()
        self.blocked = False
        self.calls = []
        self.probes = []

    def read(self):
        return {int(p.stem): json.loads(p.read_bytes()) for p in self.out.glob("*.json")}

    def _fault(self, tick, phase, stage):
        self.probes.append((phase, stage.stat().st_size if stage.exists() else 0,
                            tuple(sorted(self.read()))))
        raise SideWriteFailure(f"{phase}@{tick}")

    def _flush(self, stream, tick, stage, inject):
        if inject:
            self._fault(tick, "flush", stage)
        stream.flush()

    def write(self, tick, note, fault=None):
        if self.blocked:
            raise SideWriteFailure("side writer closed after fault")
        self.calls.append(tick)
        stage = self.tmp / f"{tick}.tmp"
        data = encode(note)
        try:
            if fault == "before":
                self._fault(tick, fault, stage)
            with stage.open("xb", buffering=0) as stream:
                if fault == "half":
                    stream.write(data[:len(data) // 2])
                    self._fault(tick, fault, stage)
                stream.write(data)
                self._flush(stream, tick, stage, fault == "flush")
            os.replace(stage, self.out / f"{tick}.json")  # only public commit point
        except OSError:
            self.blocked = True
            raise
        finally:
            stage.unlink(missing_ok=True)


@dataclass
class Attempt:
    clock: Clock
    writer: Writer
    incomplete: int | None = None
    error: str | None = None


def run(outcome, mode, fault=None, at=DEFAULT_TICK):
    if mode not in ("A", "B"):
        raise ValueError(mode)
    for tick, event in enumerate(EVENTS, 1):
        outcome.clock.seal(tick, event)
        if outcome.incomplete is not None:
            continue  # only A reaches here, identity unavailable on the whole suffix
        note = dict(tick=tick, action=event[4], material=event[5], active_spell=event[6])
        try:
            outcome.writer.write(tick, note, fault if at == tick else None)
        except OSError as exc:
            outcome.incomplete, outcome.error = tick, str(exc)  # explicit OUT-OF-BAND status
            if mode == "B":
                raise Aborted(tick) from exc
    return outcome


def example(root, name, mode, fault=None, at=DEFAULT_TICK):
    x = Attempt(Clock(), Writer(Path(root) / name))
    try:
        run(x, mode, fault, at)
    except Aborted:
        if mode != "B" or x.incomplete is None:
            raise
    return x


def expected_notes(last):
    return {t: dict(tick=t, action=e[4], material=e[5], active_spell=e[6])
            for t, e in enumerate(EVENTS[:last], 1)}


def verify(mode):
    with tempfile.TemporaryDirectory(prefix="0529-synthetic-") as root:
        h = example(root, "healthy", mode)
        print(f"SYNTHETIC_ONLY mode={mode} seeds=0 new_model_tickets=0 kernel_runs=0")
        print(f"HEALTH rows={len(h.clock.rows)} draws={len(h.clock.draws)} sha256={digest(h.clock.wire())}")
        for fault in FAULTS:
            x = example(root, fault, mode, fault)
            n = len(EVENTS) if mode == "A" else DEFAULT_TICK
            scope = "full" if mode == "A" else "equal_prefix"
            assert x.incomplete == DEFAULT_TICK and x.error == f"{fault}@{DEFAULT_TICK}"
            assert x.writer.read() == expected_notes(DEFAULT_TICK - 1)
            assert x.writer.calls == list(range(1, DEFAULT_TICK + 1))
            assert x.clock.rows == h.clock.rows[:n] and x.clock.draws == h.clock.draws[:n * len(NAMES)]
            assert digest(x.clock.wire()) == digest(b"".join(h.clock.rows[:n]))
            assert mode != "B" or x.clock.wire() != h.clock.wire()
            print(f"FAULT {fault} status=INCOMPLETE@{x.incomplete} error={x.error} "
                  f"rows={n} draws={len(x.clock.draws)} comparison={scope} wire_equal=True "
                  f"draw_trace_equal=True sha256={digest(x.clock.wire())}")
            # Negative control: force a later append through the same writer after failure.
            try:
                x.writer.write(DEFAULT_TICK + 1, {"forbidden": True})
            except SideWriteFailure as exc:
                assert "closed" in str(exc) and x.writer.read() == expected_notes(DEFAULT_TICK - 1)
            else:
                raise AssertionError("silent side write after failure")
            y = example(root, "retry-" + fault, mode)
            assert y.clock.rows == h.clock.rows and y.writer.read() == h.writer.read()
            assert x.writer.read() == expected_notes(DEFAULT_TICK - 1)
        print("NEGATIVE_CONTROL forced_continuation=BLOCKED later_note_visible=False")
        print("RETRY separate_attempt=True full_wire_equal=True stale_partial_reused=False")
        print(f"PASS mode={mode} scope={scope} native_unverified=True")


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("mode", choices=("A", "B"))
    verify(cli.parse_args().mode)
