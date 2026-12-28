"""Deterministic, synthetic observer over one frozen archive window. No kernel or RNG."""
import base64
from collections import Counter
from dataclasses import dataclass
import gzip
import hashlib
import json
from pathlib import Path


ARCHIVE_SHA = "4b8addffb8f9ff905e84ec2dd77848ff0d12b2f9f8e6b9c61f0986c2bd1c3e1b"
WINDOW_SHA = "09cf791ed4bc0bae07e640c89f87b8d1c1cea82276d03aae370e133adb8651ca"
WINDOW = (0, "mutual")
H = 1024
START = (1, 1, 24, 1, 1, 5100)
NAMES = ("X:produce", "Y:produce", "X:out", "Y:out", "fuel:in")
VECTORS = ((1, 0, -1, 0, 0, 0), (0, 1, -1, 0, 0, 0), (-1, 0, 0, 1, 0, 0),
           (0, -1, 0, 0, 1, 0), (0, 0, 1, 0, 0, -1))
FAMILY_EVENTS = (244, 343, 392, 513, 548, 634, 693, 747, 903, 924)
FROZEN = Path(__file__).resolve().parent.parent / "s2-finite-bath"


def need(condition, message):
    if not condition:
        raise ValueError(message)


def windows():
    raw = gzip.decompress(base64.b64decode((FROZEN / "first-batch.jsonl.gz.b64").read_bytes()))
    need(hashlib.sha256(raw).hexdigest() == ARCHIVE_SHA, "archive hash")
    lines = raw.splitlines(keepends=True)
    need(len(lines) == 16 * H, "archive length")
    wire = tuple(lines[:H])
    need(hashlib.sha256(b"".join(wire)).hexdigest() == WINDOW_SHA, "window hash")
    data = json.loads((FROZEN / "first-batch.json").read_text())
    matches = [r for r in data["pilot_rows"] if (r["pair"], r["arm"]) == WINDOW]
    need(len(matches) == 1, "frozen summary row not unique")
    return wire, matches[0]


def legacy_stats(wire):
    """Recompute every field of the old summary from unchanged wire rows."""
    need(len(wire) == H, "unexpected window length")
    proposals, opportunities, verdicts = Counter(), Counter(), Counter()
    ledger, fuel = [[0]*4 for _ in "XY"], [0, 0]
    state = list(START)
    family_ticks = []
    for count, line in enumerate(wire, 1):
        pair, arm, tick, k, _, _, _, _, name, sign, decision, pre, post, four, ft, end = json.loads(line)
        need((pair, arm, tick) == (*WINDOW, count) and pre == state, f"bad sequence at {count}")
        need(-1 <= k < len(NAMES) and name == ("null" if k < 0 else NAMES[k]), f"bad key at {count}")
        need(end == ("full-window" if count == H else None), f"unsupported censor at {count}")
        if decision == "accepted":
            need(k >= 0 and sign in (-1, 1), f"accepted illegal key at {count}")
            need(post == [v + sign*d for v, d in zip(pre, VECTORS[k])], f"wrong write at {count}")
            if k < 4:
                need(sign == 1, f"fixture does not cover reverse or return at {count}")
                family_ticks.append(count)
                ledger[k % 2][0 if k < 2 else 3] += 1
            else:
                fuel[int(sign < 0)] += 1
        else:
            need(decision in ("clock-null", "illegal", "legal-rejected") and pre == post,
                 f"non-acceptance wrote at {count}")
            need(sign in (-1, 1) if decision == "legal-rejected" else sign == 0,
                 f"inconsistent eligibility at {count}")
        need(four == ledger and ft == fuel, f"ledger mismatch at {count}")
        need(sum(pre) == sum(post), f"material conservation at {count}")
        proposals[name] += 1
        if sign:
            opportunities[name + ("+" if sign == 1 else "-")] += 1
        verdicts[decision] += 1
        state = post
    need(tuple(family_ticks) == FAMILY_EVENTS, "wrong accepted family-event sequence")
    achieved = all(row[3] >= 20 and row[2] <= 2 and row[0]-row[1] >= 18 and state[i] == START[i]
                   for i, row in enumerate(ledger))
    return dict(pair=WINDOW[0], arm=WINDOW[1], ticks=H, exit="full-window", end=state,
                disposition="achieved" if achieved else "unmet", four_counts_order_Iplus_Iminus_R_L=ledger,
                fuel_in_out=fuel, key_proposals=dict(proposals), eligible_by_signed_key=dict(opportunities),
                decisions=dict(verdicts), trace_sha256=hashlib.sha256(b"".join(wire)).hexdigest())


@dataclass(frozen=True)
class Identity:
    action: str
    material: str
    active_spell: str
    origin: str
    reader_material: str = ""
    reader_spell: str = ""


@dataclass(frozen=True)
class LabelledTicket:
    original_wire: bytes
    synthetic_observer_identity: Identity | None = None


def activation(family, material_number, tick, reader_material, reader_spell):
    return Identity("activate", f"{family}{material_number:02}", f"{family}@{tick}", "window_activation",
                    reader_material, reader_spell)


def export(family, material_number, first_active_tick):
    return Identity("export", f"{family}{material_number:02}", f"{family}@{first_active_tick}",
                    "window_activation" if first_active_tick else "initial_active")


def overlays(founder_y_exports):
    """Two stipulated lifts; no labels are asserted for the real archived history."""
    return {
        244: activation("Y", 1, 244, "X00", "X@0"),
        343: export("X", 0, 0),
        392: activation("X", 1, 392, "Y00", "Y@0"),
        513: export("Y", 0, 0) if founder_y_exports else export("Y", 1, 244),
        548: export("X", 1, 392),
        634: activation("X", 2, 634, "Y01", "Y@244") if founder_y_exports
             else activation("X", 2, 634, "Y00", "Y@0"),
        693: activation("Y", 2, 693, "X02", "X@634"),
        747: activation("Y", 3, 747, "X02", "X@634"),
        903: export("Y", 2, 693),
        924: export("Y", 3, 747),
    }


def attach(wire, mapping):
    need(set(mapping) == set(FAMILY_EVENTS), "missing/extra observer event")
    return tuple(LabelledTicket(line, mapping.get(json.loads(line)[2])) for line in wire)


def strip(history):
    return tuple(record.original_wire for record in history)


def observe(history):
    """An exact synthetic assignment: require continuity, then ask for the first handover."""
    # Material exists before activation; a new active spell is not a new material.
    all_material = {f"{f}{i:02}" for f in "XY" for i in range(32)}
    inactive = all_material - {"X00", "Y00"}
    active = {"X00": ("X@0", "initial_active"), "Y00": ("Y@0", "initial_active")}
    used_spells = {s for s, _ in active.values()}
    exported = {}
    first = None
    for record in history:
        _, _, tick, k, _, _, _, _, _, sign, verdict, pre, post, _, _, _ = json.loads(record.original_wire)
        tag = record.synthetic_observer_identity
        count = lambda: [sum(m.startswith(f) for m in active) for f in "XY"]
        need(count() == pre[:2], f"identity/pre mismatch at {tick}")
        touches = verdict == "accepted" and 0 <= k < 4
        need((tag is not None) == touches, f"missing/phantom label at {tick}")
        if touches:
            need(sign == 1 and tag.material.startswith("XY"[k % 2]), f"unsupported identity move at {tick}")
            if k < 2:
                need(tag.action == "activate" and tag.origin == "window_activation", f"bad activation at {tick}")
                need(tag.material in inactive and tag.active_spell not in used_spells,
                     f"reused or unavailable activation at {tick}")
                parent = active.get(tag.reader_material)
                need(parent is not None and parent[0] == tag.reader_spell
                     and tag.reader_material.startswith("XY"[1-k]), f"reader not continuously active at {tick}")
                if first is None and {"X00", "Y00"} <= exported.keys() and parent[1] == "window_activation":
                    first = [tick, tag.reader_material, tag.reader_spell, tag.material, tag.active_spell]
                inactive.remove(tag.material)
                active[tag.material] = (tag.active_spell, tag.origin)
                used_spells.add(tag.active_spell)
            else:
                need(tag.action == "export" and not any((tag.reader_material, tag.reader_spell))
                     and active.get(tag.material) == (tag.active_spell, tag.origin),
                     f"invalid or discontinuous export at {tick}")
                exported[tag.material] = tick
                del active[tag.material]
            need(count() == post[:2], f"identity/post mismatch at {tick}")
    need(all_material == set(active) | inactive | set(exported), "material identity lost")
    at513, at634 = (history[tick-1].synthetic_observer_identity for tick in (513, 634))
    return dict(verdict="WITNESS" if first else "NOT_OBSERVED_IN_WINDOW", first=first,
                founder_X_export=exported.get("X00"), founder_Y_export=exported.get("Y00"),
                founder_Y_present_at_end="Y00" in active,
                tick513=[at513.material, at513.active_spell, at513.origin],
                tick634_reader=[at634.reader_material, at634.reader_spell],
                tick634_product=[at634.material, at634.active_spell])


def run():
    raw, expected = windows()
    trials = (attach(raw, overlays(True)), attach(raw, overlays(False)))
    observations = tuple(map(observe, trials))
    views = tuple(map(strip, trials))
    need(views[0] == views[1] == raw, "identity changes legacy wire projection")
    # Legacy measurement may read the unchanged projection of tagged documents or
    # the identically stripped wire. The independent historical row remains frozen.
    legacy_tagged = [legacy_stats(tuple(r.original_wire for r in trial)) for trial in trials]
    legacy_stripped = [legacy_stats(view) for view in views]
    need(all(r == expected for r in legacy_tagged + legacy_stripped), "identity changes legacy summary")
    need(observations[0]["first"] == [634, "Y01", "Y@244", "X02", "X@634"]
         and observations[1]["verdict"] == "NOT_OBSERVED_IN_WINDOW",
         "two admissible lifts fail to separate")
    print("SCOPE SYNTHETIC_OBSERVER_ONLY; archived window=0 mutual; new_tickets=0; seeds_used=0")
    for key, value in zip(("founder_Y_exits", "later_Y_exits"), observations):
        print(key, json.dumps(value, sort_keys=True))
    print(f"PROJECTION raw_equal=true rows={H} bytes={sum(map(len, raw))} "
          f"identity_free_verdict=UNKNOWN archive_sha256={ARCHIVE_SHA} window_sha256={WINDOW_SHA}")
    for field in expected:
        values = [row[field] for row in legacy_tagged + legacy_stripped] + [expected[field]]
        print("FIELD", field, json.dumps({"labelled_both": values[0], "stripped_both": values[2],
                                         "frozen_old": values[4], "exact_equal": True}, sort_keys=True))
    return observations


if __name__ == "__main__":
    run()
