"""Local transducer. Only the control subclass keeps a resident update table."""
from dataclasses import dataclass
from collections import deque

ORDER = ("R1", "R0", "R2", "R3") + tuple(f"W{i}" for i in range(8))
PORTS = "UVCDEFGH"


@dataclass
class Part:
    tag: str
    src: str
    raw: str
    end: int
    data: tuple


class Body:
    def __init__(self, installed):
        self.rack = {slot: [p] for slot, p in installed.items()}
        self.stock = deque()
        self.sealed = 0
        self.e = 16

    def part(self, slot):
        return self.rack[slot][0] if self.rack[slot] else None

    def sense(self, cue):
        row, idx = divmod(PORTS.index(cue), 2)
        return self.part(f"R{row}"), idx

    def act(self, cue):
        p, i = self.sense(cue)
        return p.data[i] if p else None

    def signal(self, action, flow):
        p = self.part(f"W{action}")
        if p is None:
            return None, None
        return p.tag, p.data[flow]

    def use(self, cue, flow, token, sealed, disconnected):
        # Only an actual intake bit, never an optimal action, reaches this port.
        if flow:
            self.e += 3
            if sealed:
                self.sealed += 1
            else:
                self.stock.append(token)
        cell, i = self.sense(cue)
        powered = self.e > 0
        self.e -= int(powered)
        src = value = None
        if powered and cell and not disconnected:
            src, value = self.signal(cell.data[i], flow)
            if value is not None:
                values = list(cell.data)
                values[i] = value
                cell.data = tuple(values)
        return dict(paid=int(powered), writer=src, value=value,
                    reader=cell.tag if cell else None)

    def assemble(self, t, blind, sham):
        if self.stock and self.e:
            for slot in ORDER:
                q = self.rack[slot]
                if len(q) != 1 or q[0].end - t >= 16:
                    continue
                parent = q[0]
                raw = self.stock.popleft()
                self.e -= 1
                data = tuple(x for x in parent.data)
                if slot in blind:
                    data = (None, None)
                elif sham and slot.startswith("W"):
                    data = (parent.data[0], parent.data[1])
                child = Part(raw + "/" + slot, parent.tag, raw, t + 48, data)
                q.append(child)
                return dict(slot=slot, tag=child.tag, raw=raw, src=parent.tag,
                            data=data, end=child.end)
        return None

    def retire(self, t):
        retired = []
        for q in self.rack.values():
            while q and q[0].end <= t:
                retired.append(q.pop(0).tag)
        return retired


class Resident(Body):
    def __init__(self, installed, permission):
        super().__init__(installed)
        self.table = tuple(tuple(list(self.part(f"W{i}").data)) for i in range(8))
        self.permission = permission

    def signal(self, action, flow):
        if self.permission:
            p = self.part(f"W{action}")
            if not p or p.data == (None, None):
                return None, None
        return "resident", self.table[action][flow]
