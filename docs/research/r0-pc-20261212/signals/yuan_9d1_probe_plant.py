"""Paired demand-shift experiment extending the Yuan 9D1 coordination pilot."""

import argparse
from collections import defaultdict, deque
from concurrent.futures import ProcessPoolExecutor
import csv
import hashlib
import itertools
import json
import math
import os
from pathlib import Path

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
import numpy as np


HORIZON = 12_000
CYCLE = 300
STRESS = (0.00065, 0.001)
LAGS = ((0, 0), (40, 180), (180, 40))
SEEDS = tuple(range(6310, 6342))
ARMS = ("fixed", "weak", "predict", "adaptive", "reserve", "replay", "mapping")
CONTRASTS = (("reserve", "fixed"), ("reserve", "replay"), ("reserve", "weak"),
             ("predict", "fixed"), ("adaptive", "fixed"), ("adaptive", "predict"))
ABLATION_SEEDS = tuple(range(6410, 6434))
ABLATION_ARMS = ("predict", "rls_intercept", "rls_slope", "adaptive")
ABLATION_CONTRASTS = (("rls_intercept", "predict"), ("rls_slope", "predict"),
                      ("adaptive", "predict"), ("adaptive", "rls_intercept"), ("adaptive", "rls_slope"))
BASE_FRACTION = 0.55
OPTIONS = (0.35, 0.4, 0.45, 0.5, 0.55, 0.6, 0.65, 0.7, 0.75)
PILOT_SOURCE_SHA = "ffeeea0e933bb9ca64a05b4abd3b32c153e210d9049b8fd88629dde002df416e"


def delta(position, target):
    return (target - position + 4) % 8 - 4


def clip(value, low, high):
    return max(low, min(high, value))


def demand_schedule(seed):
    rng = np.random.default_rng(np.random.SeedSequence([seed, 91]))
    schedule = np.zeros(HORIZON, dtype=np.int8)
    tick = 900
    while tick < HORIZON:
        duration = int(rng.integers(900, 2401))
        sign = int(rng.choice([-1, 1]))
        schedule[tick:tick + duration] = sign
        schedule[tick + duration:tick + 2 * duration] = -sign
        tick += 2 * duration
    return schedule


def simulate(seed, lags, arm, bias_series, *, donor=None, pilot=False, sensor=None):
    rng = np.random.default_rng(seed)
    position, velocity = float(rng.uniform(0, 8)), 0.0
    true_gain = 0.075 if seed % 2 == 0 else -0.075
    phase = float(rng.uniform(0, 2 * math.pi))
    noise = rng.normal(size=(HORIZON, 7)) * [0.006, 0.015, 0.015, 0.01, 0.01, 0.01, 0.01]
    probes = rng.choice([-0.5, 0.5], 20)

    stock = [1.0, 1.0]
    energy = [1.5, 1.5]
    queues = [deque([0.0] * lag) for lag in lags]
    pending = [0.0, 0.0]
    totals = [[0.0] * 5 for _ in range(2)]  # intake, delivery, renewal, cost, spill-deficit
    regeneration = 1 - math.exp(-1 / 300)
    late_net = [0.0, 0.0]
    burden, minimum = 0.0, 1.5
    death = None

    gain_xy = gain_xx = prev_action = prev_observed_velocity = 0.0
    gain, estimated_velocity, estimated_position = 0.075, 0.0, 0.0
    anchor, first_decision = None, None
    fraction, previous_energy = BASE_FRACTION, None
    nominal = np.array([0.5, -0.5])
    intercept = np.array([0.035, 0.035])
    model = np.column_stack([intercept, nominal])
    covariance = np.array([np.diag([2.0, 40.0]) for _ in range(2)])
    difference_sum, observations = 0.0, 0
    actions = {}
    predict = arm in ABLATION_ARMS
    fitted_intercept = arm in ("rls_intercept", "adaptive")
    fitted_slope = arm in ("rls_slope", "adaptive")
    shifts = [0.35 * math.sin(2 * math.pi * tick / 700 + phase) for tick in range(HORIZON + 1)]

    for tick in range(HORIZON):
        bias = float(bias_series[tick])
        distances = [delta(position, (4 * side + shifts[tick]) % 8) for side in range(2)]
        signal = [stock[side] * math.exp(-0.5 * (distances[side] / 0.55)**2) for side in range(2)]
        observed_velocity = velocity + noise[tick, 0]
        observed_energy = [energy[side] + noise[tick, side + 1] for side in range(2)]
        gradient = [signal[side] * distances[side] / 0.55**2 + noise[tick, side + 3] for side in range(2)]
        concentration = [max(0.0, signal[side] + noise[tick, side + 5]) for side in range(2)]
        operations = 0
        probe_cost = 0.0

        if 0 < tick <= 20:
            gain_xy += prev_action * (observed_velocity - 0.7 * prev_observed_velocity)
            gain_xx += prev_action**2
        if tick == 20:
            gain = math.copysign(clip(abs(gain_xy / max(gain_xx, 1e-9)), 0.035, 0.12), gain_xy)
        if tick:
            estimated_velocity = 0.75 * (0.7 * estimated_velocity + gain * prev_action) + 0.25 * observed_velocity
            estimated_position = (estimated_position + estimated_velocity) % 8

        if tick < 20:
            action = float(probes[tick])
        else:
            for side in range(2):
                offset = 0.3025 * gradient[side] / max(concentration[side], 0.01)
                if concentration[side] > (0.12 if anchor is None else 0.07) and abs(offset) < 0.95:
                    estimate = (estimated_position + offset - 4 * side) % 8
                    if anchor is None:
                        anchor, first_decision = estimate, tick
                    else:
                        anchor = (anchor + 0.15 * delta(anchor, estimate)) % 8
            if anchor is None:
                desired = 0.08
            else:
                if (tick - first_decision) % CYCLE == 0:
                    if predict and previous_energy is not None:
                        change = np.array(observed_energy) - previous_energy
                        features = np.array([1.0, fraction - BASE_FRACTION])
                        for side in range(2):
                            if max(observed_energy[side], previous_energy[side]) >= 1.93:
                                continue
                            error = float(change[side] - model[side] @ features)
                            intercept[side] = 0.65 * intercept[side] + 0.35 * (
                                change[side] - nominal[side] * (fraction - BASE_FRACTION)
                            )
                            if fitted_intercept or fitted_slope:
                                update = covariance[side] @ features / (0.92 + features @ covariance[side] @ features)
                                model[side] += update * error
                                covariance[side] = (covariance[side] - np.outer(update, features @ covariance[side])) / 0.92
                                model[side, 0] = clip(model[side, 0], -0.35, 0.35)
                                slope_bounds = (0.05, 1.5) if side == 0 else (-1.5, -0.05)
                                model[side, 1] = clip(model[side, 1], *slope_bounds)

                    if arm == "mapping":
                        if pilot:
                            fraction = 0.7 if bias > 0 else (0.4 if bias < 0 else BASE_FRACTION)
                        else:
                            fraction = clip(BASE_FRACTION + 190 * bias, 0.35, 0.75)
                    elif arm == "weak":
                        if observed_energy[0] < observed_energy[1] - 0.08:
                            fraction = 0.65
                        elif observed_energy[1] < observed_energy[0] - 0.08:
                            fraction = 0.45
                        else:
                            fraction = BASE_FRACTION
                    elif predict:
                        base = model[:, 0] if fitted_intercept else intercept
                        slope = model[:, 1] if fitted_slope else nominal

                        def score(option):
                            future = np.minimum(2, np.array(observed_energy) + base + slope * (option - BASE_FRACTION))
                            return min(future) + 0.1 * sum(future) - 0.06 * abs(option - BASE_FRACTION)

                        fraction = max(OPTIONS, key=score)
                        operations = len(OPTIONS) * 2
                        previous_energy = np.array(observed_energy)
                    elif arm == "reserve" and observations:
                        fraction = clip(BASE_FRACTION + 0.30 * difference_sum / observations, 0.35, 0.75)
                    elif arm == "replay":
                        fraction = donor[tick]

                    if sensor is not None:
                        fraction, probe_cost = sensor.act(tick, observed_energy, fraction)
                    difference_sum, observations = 0.0, 0
                    if arm in ("reserve", "replay"):
                        actions[tick] = fraction

                if arm == "reserve":
                    difference_sum += observed_energy[1] - observed_energy[0]
                    observations += 1
                side = int((tick - first_decision) % CYCLE >= round(CYCLE * fraction))
                desired = clip(0.25 * delta(estimated_position, (anchor + 4 * side) % 8), -0.15, 0.15)
            action = clip((desired - 0.7 * estimated_velocity) / gain, -0.65, 0.65)

        prev_observed_velocity, prev_action = observed_velocity, action
        velocity = 0.7 * velocity + true_gain * action
        position = (position + velocity) % 8
        costs = (0.003 + bias + 0.003 * action * action + 0.000002 + 2e-8 * operations + probe_cost, 0.003 - bias)

        for side in range(2):
            offset = delta(position, (4 * side + shifts[tick + 1]) % 8)
            intake = min(1.25 * stock[side], 0.05 * stock[side] * math.exp(-0.5 * (offset / 0.55)**2))
            depleted = stock[side] - intake / 1.25
            renewal = (1 - depleted) * regeneration
            stock[side] = depleted + renewal
            delivery = intake
            if lags[side]:
                delivery = queues[side].popleft()
                queues[side].append(intake)
            pending[side] += intake - delivery
            raw = energy[side] + delivery - costs[side]
            energy[side] = clip(raw, 0, 2)
            ledger = totals[side]
            ledger[0] += intake
            ledger[1] += delivery
            ledger[2] += renewal
            ledger[3] += costs[side]
            ledger[4] += raw - energy[side]
            if tick >= HORIZON // 2:
                late_net[side] += delivery - costs[side]

        if death is None:
            minimum = min(minimum, *energy)
            burden += sum(max(0.0, 0.5 - reserve) for reserve in energy)
            if minimum == 0:
                death = tick + 1
                if arm != "reserve":
                    break

    for side, (intake, delivery, renewal, cost, clipped) in enumerate(totals):
        assert abs(1.25 * (stock[side] - 1) + intake - 1.25 * renewal) < 1e-8
        assert abs(intake - delivery - pending[side]) < 1e-8
        assert abs(pending[side] - sum(queues[side])) < 1e-8
        assert abs(energy[side] - 1.5 - delivery + cost + clipped) < 1e-8

    steps = HORIZON if death is None else death
    result = dict(
        steps=steps,
        alive=death is None,
        burden=(burden + HORIZON - steps) / HORIZON,
        minimum_reserve=minimum,
        late_net_e=late_net[0] / (HORIZON // 2) if death is None else None,
        late_net_w=late_net[1] / (HORIZON // 2) if death is None else None,
    )
    return result, actions


