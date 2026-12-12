"""Independent checks on the paired reduced probe experiment; never imports its simulator."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np


def require(condition, message):
    if not np.all(condition):
        raise ValueError(message)


def hash_file(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def reduced_audit(files, initial, cap, horizon, phase_count=3, tail=40):
    keys = ('seed', 'order', 'lag', 'arm')
    ledger = ('steps', 'alive', 'final_reserve', 'cost_sum', 'harvest_sum', 'delivery_sum',
              'pending', 'spill', 'deficit', 'burden_sum')
    phase_keys = ('tail_requested', 'tail_exposure', 'tail_live_requested', 'tail_live_exposure',
                  'phase_end_alive')
    identifiers = []
    episodes = total_steps = 0
    digests = {}
    require(horizon == 480 and phase_count == 3, 'unexpected study protocol')
    for path in files:
        digests[path.name] = hash_file(path)
        with np.load(path, allow_pickle=False) as raw:
            cells = {name: raw[name] for name in (*keys, *ledger, *phase_keys)}
        size = cells['seed'].size
        require(size > 0, 'empty archive')
        for key, array in cells.items():
            expected = (size, phase_count) if key in phase_keys else (size,)
            require(array.shape == expected, f'{key} shape {array.shape}, expected {expected}')
            require(np.isfinite(array), f'{key} nonfinite')
        identifiers.append(np.column_stack([cells[key] for key in keys]).astype(np.int64))
        reserve = cells['final_reserve'].astype(np.int64)
        steps = cells['steps']
        alive = cells['alive']
        require((steps >= 1) & (steps <= horizon), 'invalid lifespan')
        require(np.isin(alive, (0, 1)), 'invalid endpoint survival flag')
        require((reserve >= 0) & (reserve <= cap), 'reserve bounds')
        require((alive == 1) == ((steps == horizon) & (reserve > 0)), 'endpoint survival')
        for key in ('cost_sum', 'harvest_sum', 'delivery_sum', 'pending', 'spill', 'deficit', 'burden_sum'):
            require(cells[key] >= 0, f'{key} negative')
        accounting = {key: cells[key].astype(np.int64) for key in ('delivery_sum', 'cost_sum', 'spill',
                                                                  'deficit', 'harvest_sum', 'pending')}
        for name, values in accounting.items():
            require(values == cells[name], f'{name} fractional units')
        require(reserve == initial + accounting['delivery_sum'] - accounting['cost_sum'] - accounting['spill']
                + accounting['deficit'], 'reserve ledger discrepancy')
        require(accounting['pending'] == accounting['harvest_sum'] - accounting['delivery_sum'], 'queue ledger discrepancy')
        paid, eligible = cells['tail_requested'], cells['tail_exposure']
        live_paid, live_eligible = cells['tail_live_requested'], cells['tail_live_exposure']
        require((paid >= 0) & (paid <= eligible) & (eligible <= tail), 'phase shadow action counts')
        require((live_paid >= 0) & (live_paid <= live_eligible) & (live_paid <= paid)
                & (live_eligible <= eligible), 'phase live action counts')
        # The original checker assumed equal thirds. Both engines sample the
        # first two lengths before their first draw. Replay just those draws.
        unique, inverse = np.unique(cells['seed'], return_inverse=True)
        lengths = np.array([np.random.Generator(np.random.PCG64(int(s))).integers(
            128, 193, size=2) for s in unique], dtype=np.int64)
        ends = np.full((size, 3), horizon, dtype=np.int64)
        ends[:, :2] = lengths.cumsum(axis=1)[inverse.reshape(-1)]
        require(np.all(np.diff(ends, axis=1) >= tail), 'incomplete phase')
        expected_survival = (steps[:, None] > ends) | ((steps[:, None] == ends) & (alive[:, None] == 1))
        require(cells['phase_end_alive'] == expected_survival, 'phase survival/lifespan discrepancy')
        episodes += size
        total_steps += int(steps.sum(dtype=np.int64))
    ids = np.concatenate(identifiers)
    require(len(np.unique(ids, axis=0)) == episodes, 'duplicate seed/order/lag/arm cell')
    dimensions = {key: np.unique(ids[:, index]) for index, key in enumerate(keys)}
    expected_cells = int(np.prod([len(levels) for levels in dimensions.values()]))
    require(episodes == expected_cells, f'missing paired cells {episodes}/{expected_cells}')
    return dict(episodes=episodes, active_steps=total_steps, n_seeds=len(dimensions['seed']),
                first_seed=int(dimensions['seed'][0]), last_seed=int(dimensions['seed'][-1]),
                factor_levels={key: dimensions[key].tolist() for key in ('order', 'lag', 'arm')},
                files=digests, status='PASS')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reduced', type=Path, nargs='+', required=True)
    parser.add_argument('--initial', type=int, required=True)
    parser.add_argument('--cap', type=int, required=True)
    parser.add_argument('--horizon', type=int, default=480)
    parser.add_argument('--tail', type=int, default=40)
    args = parser.parse_args()
    result = reduced_audit(args.reduced, args.initial, args.cap, args.horizon, tail=args.tail)
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
