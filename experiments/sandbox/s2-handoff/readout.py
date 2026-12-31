"""Offline readout for b60f6d9 only. No simulation, persistent IDs or RNG."""
import base64
import csv
import gzip
import hashlib
import itertools
import json
import sys
from pathlib import Path

TRACE = '4b8addffb8f9ff905e84ec2dd77848ff0d12b2f9f8e6b9c61f0986c2bd1c3e1b'
START = [1, 1, 24, 1, 1, 5100]
NAMES = ('X:produce', 'Y:produce', 'X:out', 'Y:out', 'fuel:in')
DELTAS = ((1, 0, -1, 0, 0, 0), (0, 1, -1, 0, 0, 0), (-1, 0, 0, 1, 0, 0),
          (0, -1, 0, 0, 1, 0), (0, 0, 1, 0, 0, -1))


def require(condition, msg):
    if not condition:
        raise ValueError(msg)


def events(rows, pair, arm):
    """Check one entire recorded window. Emit only changes in active counts."""
    require(len(rows) == 1024, 'incomplete window')
    state = START
    changes = []
    for t, row in enumerate(rows, 1):
        i, name, tick, k, _, _, _, _, label, sign, status, pre, post, _, _, end = row
        require((i, name, tick) == (pair, arm, t) and pre == state, 'broken history')
        require(end == ('full-window' if t == 1024 else None), 'exit or censor')
        require(-1 <= k <= 4 and label == (NAMES[k] if k >= 0 else 'null'), 'key')
        if status == 'accepted':
            require(k >= 0 and sign in (-1, 1), 'invalid accepted event')
            require(post == [v + sign*d for v, d in zip(pre, DELTAS[k])], 'bad state change')
            if k < 2:
                require(pre[1-k] > 0, 'missing opposite participant')
                changes.append((t, k, 'birth' if sign == 1 else 'reverse'))
            elif k < 4:
                require(sign == 1, 'template return invalidates this readout')
                changes.append((t, k-2, 'out'))
        else:
            require(status in ('clock-null', 'illegal', 'legal-rejected') and pre == post,
                    'unexpected decision or write')
        state = post
    return changes


def depth(changes, high):
    """Extremize the maximum depth ever reached, including departed participants."""
    active = [[0], [0]]
    peak = 0
    for _, family, action in changes:
        if action == 'birth':
            parent = (max if high else min)(active[1-family])
            active[family].append(parent + 1)
            peak = max(peak, parent + 1)
        else:
            remove = min if high else max
            active[family].remove(remove(active[family]))
    return peak


def readout(changes):
    counts = [1, 1]
    zero = [None, None]
    reversed_before_zero = [False, False]
    first = target = None
    for t, family, action in changes:
        if action == 'birth':
            require(counts[1-family] > 0, 'birth without opposite participant')
            if first is None and None not in zero:
                first, target = t, 'XY'[family]
            counts[family] += 1
        else:
            require(action in ('out', 'reverse') and counts[family] > 0, 'invalid loss')
            counts[family] -= 1
            if zero[family] is None:
                if action == 'reverse':
                    reversed_before_zero[family] = True
                if counts[family] == 0:
                    zero[family] = t
    exported = None not in zero and not any(reversed_before_zero)
    return dict(zero_x=zero[0], zero_y=zero[1], first=first, target=target,
                exports_certified=int(exported), depth_lo=depth(changes, False),
                depth_hi=depth(changes, True))


def export_range(changes):
    """Post hoc. Can both original active spells end by export before a birth?

    Keep every feasible assignment of each loss, using interchangeable active
    instances. A reverse ends the spell but cannot certify a material export.
    """
    counts = [1, 1]
    states = {(('live', 'live'), False)}
    for _, i, action in changes:
        if action == 'birth':
            counts[i] += 1
            states = {(f, hit or f == ('out', 'out')) for f, hit in states}
            continue
        successors = set()
        for status, hit in states:
            founder = status[i] == 'live'
            if counts[i] > int(founder):  # lose a non-founder
                successors.add((status, hit))
            if founder:
                updated = list(status)
                updated[i] = action
                successors.add((tuple(updated), hit))
        require(successors, 'no assignment consistent with loss')
        counts[i] -= 1
        states = successors
    hits = {hit for _, hit in states}
    return 'ambiguous' if len(hits) == 2 else ('forced' if True in hits else 'absent')


def diagnose(rows, result):
    """Post hoc. Only count eligible positive proposals strictly after both zeros."""
    if result['zero_x'] is None or result['zero_y'] is None:
        return dict(active_at_clear=None, eligible_after=None)
    t = max(result['zero_x'], result['zero_y'])
    active = sum(rows[t-1][12][:2])
    ticks = [r[2] for r in rows[t:] if r[3] in (0, 1) and r[9] == 1
             and r[10] in ('legal-rejected', 'accepted')]
    return dict(active_at_clear=active, eligible_after=' '.join(map(str, ticks)) or '-')


def archive(path):
    raw = gzip.decompress(base64.b64decode(path.read_bytes()))
    require(hashlib.sha256(raw).hexdigest() == TRACE, 'wrong archive')
    rows = iter(map(json.loads, raw.splitlines()))
    result = []
    for pair, arm in itertools.product(range(8), ('mutual', 'weak')):
        window = list(itertools.islice(rows, 1024))
        changes = events(window, pair, arm)
        primary = readout(changes)
        result.append(dict(pair=pair, arm=arm, **primary, **diagnose(window, primary),
                           post_export_birth=export_range(changes)))
    require(next(rows, None) is None, 'extra records')
    return result


if __name__ == '__main__':
    rows = archive(Path(sys.argv[1]))
    writer = csv.DictWriter(sys.stdout, fieldnames=rows[0].keys(), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
