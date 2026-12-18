#!/usr/bin/env python3
"""Read recorded S2 tickets and extend a summary, without importing the simulator."""
import argparse
import base64
import copy
import gzip
import json
from pathlib import Path

FAMILIES = ("X", "Y")
TARGET = 18


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def family_metrics(initial, ending, four):
    """Four cumulative counters are [I+, I-, R, L]. The first two state slots are X/Y."""
    result = {}
    require(len(four) == len(FAMILIES) and len(initial) >= 2 and len(ending) >= 2,
            "wrong state or family shape")
    for i, family in enumerate(FAMILIES):
        counts = four[i]
        require(len(counts) == 4 and all(type(x) is int and x >= 0 for x in counts),
                f"{family}: invalid cumulative counts")
        require(all(type(x) is int and x >= 0 for x in (initial[i], ending[i])),
                f"{family}: invalid inventory")
        plus, minus, returned, outward = counts
        internal = plus - minus
        export = outward - returned
        change = ending[i] - initial[i]
        require(change == internal - export, f"{family}: delta_inventory != J - E")
        result[family] = {
            "net_internal_J": internal,
            "net_export_E": export,
            "delta_inventory": change,
        }
    return result


def joint_target(metrics):
    """Only the two-family material criterion, not the opportunity or efficacy gate."""
    return all(min(metrics[f]["net_internal_J"], metrics[f]["net_export_E"]) >= TARGET
               for f in FAMILIES)


def derive_windows(tickets):
    active, complete = {}, {}
    for ticket in tickets:
        require(len(ticket) == 16, "legacy ticket field count changed")
        pair, arm, tick = ticket[:3]
        pre, post, ledger, fuel, end = ticket[11:16]
        key = pair, arm
        require(key not in complete, f"{key}: ticket after closing")
        if tick == 1:
            require(key not in active, f"{key}: duplicate opening")
            active[key] = dict(start=pre, state=pre, next_tick=1,
                               valid_metrics=family_metrics(pre, pre, [[0]*4 for _ in FAMILIES]),
                               valid_tick=0, first_joint=None)
        require(key in active, f"{key}: missing opening")
        state = active[key]
        require(tick == state["next_tick"] and pre == state["state"],
                f"{key}: broken ticket sequence")
        require(end in (None, "full-window", "capacity-censor"),
                f"{key}: unexpected exit value")
        metrics = family_metrics(state["start"], post, ledger)
        if end != "capacity-censor":
            state.update(valid_tick=tick, valid_metrics=metrics)
            if state["first_joint"] is None and joint_target(metrics):
                state["first_joint"] = tick
        state.update(next_tick=tick + 1, state=post)
        if end is None:
            continue
        complete[key] = {
            "base": {"ticks": tick, "exit": end, "end": post,
                     "four_counts_order_Iplus_Iminus_R_L": ledger, "fuel_in_out": fuel},
            "material": {"through_tick": tick, "by_family": metrics},
            "decision": {"through_tick": state["valid_tick"], "by_family": state["valid_metrics"],
                         "first_joint_net_target_tick": state["first_joint"]},
        }
        del active[key]
    require(not active, "incomplete window")
    return complete


def extend_report(legacy_report, tickets):
    """Copy all old fields unchanged. Add two distinct views to each (pair, arm)."""
    complete = derive_windows(tickets)
    result = copy.deepcopy(legacy_report)
    for row in result["pilot_rows"]:
        key = row["pair"], row["arm"]
        require(key in complete, f"{key}: missing or duplicate report row")
        window = complete.pop(key)
        require(all(row.get(k) == v for k, v in window["base"].items()),
                f"{key}: existing summary disagrees with raw tickets")
        require(not {"material_including_crossing", "decision_before_first_crossing"}
                .intersection(row), f"{key}: refusing to replace an existing report field")
        row["material_including_crossing"] = window["material"]
        row["decision_before_first_crossing"] = window["decision"]
    require(not complete, "archive contains extra windows")
    return result


def read_tickets(path):
    if path.name.endswith(".gz.b64"):
        data = gzip.decompress(base64.b64decode(b"".join(path.read_bytes().split()),
                                                validate=True))
        lines = data.splitlines()
    else:
        require(path.name.endswith(".jsonl"), "expected .jsonl or .jsonl.gz.b64")
        lines = path.read_bytes().splitlines()
    return map(json.loads, lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tickets", type=Path)
    parser.add_argument("summary", type=Path)
    args = parser.parse_args()
    result = extend_report(json.loads(args.summary.read_text()), read_tickets(args.tickets))
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
