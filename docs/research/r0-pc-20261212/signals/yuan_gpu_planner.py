"""Finite-horizon optimal survival with an optional paid, noisy observation.

Requires NumPy and CuPy. Output arguments are absolute paths to a new folder.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
from functools import lru_cache
import hashlib
import itertools
import json
from pathlib import Path
import platform
import subprocess
import time

import cupy as cp
import numpy as np


CAP = 64
HORIZONS = (8, 32, 64, 128, 256, 512, 1024, 2048)
HMAX = max(HORIZONS)
EVIDENCE = 2 * HMAX + 1
STARTS = (2, 4, 8, 16, 32, 48)
SCENARIOS = list(itertools.product((.55, .60, .65, .70, .75, .80, .85, .90, .50), (2, 4), (2, 4, 7), (1, 2, 4, 6)))

KERNEL = r'''
extern "C" __global__ void bellman(const double2* prev, double2* next,
    const double2* probs, const double* reliability, const int* gains,
    const int* losses, const int* costs, int cap, int nk, int ns, int lastk,
    double* probe_gap) {
  int idx = blockIdx.x * blockDim.x + threadIdx.x;
  int ne = cap + 1;
  int e = idx % ne;
  int k = (idx / ne) % nk;
  int s = idx / (ne * nk);
  if (s >= ns || k > lastk) return;
  if (e == 0) { next[idx] = make_double2(0., 0.); return; }
  int base = s * nk * ne;
  int plus = min(cap, e+gains[s]);
  int minus = max(0, e-losses[s]);
  int paid = max(0, e-costs[s]);
  int kp = min(k+1, nk-1), km = abs(k-1);
  double2 a = prev[base + kp*ne + plus];
  double2 b = prev[base + km*ne + minus];
  double2 c = prev[base + km*ne + plus];
  double2 d = prev[base + kp*ne + minus];
  double2 wait = prev[base + k*ne + paid];
  double2 p = probs[s*nk+k]; // first component is the marginal probability of a left-favouring signal
  double no = fmax(wait.x, fmax(p.x*a.x + p.y*b.x, p.y*c.x + p.x*d.x));
  double defer = fmax(wait.y, fmax(p.x*a.y + p.y*b.y, p.y*c.y + p.x*d.y));
  // Two equipriced conditionally independent observations in the paid sensing action.
  double mix = 2.*reliability[s]*(1.-reliability[s]);
  double p2plus = p.x - mix/2., p2minus = p.y - mix/2.;
  double sense = p2plus*prev[base+min(nk-1,k+2)*ne+paid].y
               + mix*wait.y + p2minus*prev[base+abs(k-2)*ne+paid].y;
  next[idx] = make_double2(no, fmax(sense, defer));
  if (k==0) probe_gap[s*ne+e] = sense-defer;
}
'''


def oracle(q, gain, loss, cost):
    """Full knowledge of which site is profitable, with the same blind wait."""
    energy = np.arange(CAP + 1)
    best = (energy > 0).astype(float)
    by_horizon = {}
    for step in range(1, HMAX + 1):
        win = best[np.minimum(CAP, energy + gain)]
        fail = best[np.maximum(0, energy - loss)]
        best = np.maximum.reduce((q*win + (1-q)*fail, (1-q)*win + q*fail,
                                  best[np.maximum(0, energy - cost)]))
        best[0] = 0.
        if step in HORIZONS:
            by_horizon[step] = best.copy()
    return by_horizon


def cpu_check(q, gain, loss, cost, horizon, energy):
    """Independent signed-evidence recursion; enumerate outcomes conditionally on each hypothesis."""
    @lru_cache(None)
    def v(t, reserve, k, can_sense):
        if reserve <= 0:
            return 0.
        if t == 0:
            return 1.
        left = 1 / (1 + ((1-q)/q)**k)
        values = [v(t-1, max(0, reserve-cost), k, can_sense)]
        for action in (1, -1):
            value = 0.
            for theta, prior in ((1, left), (-1, 1-left)):
                win_prob = q if theta == action else 1-q
                value += prior*(win_prob*v(t-1, min(CAP, reserve+gain), k+action, can_sense)
                                + (1-win_prob)*v(t-1, max(0, reserve-loss), k-action, can_sense))
            values.append(value)
        if can_sense:
            value = 0.
            for theta, prior in ((1, left), (-1, 1-left)):
                for cue1, cue2 in itertools.product((-1, 1), repeat=2):
                    prob = (q if cue1 == theta else 1-q)*(q if cue2 == theta else 1-q)
                    value += prior*prob*v(t-1, max(0, reserve-cost), k+cue1+cue2, True)
            values.append(value)
        return max(values)

    return [v(horizon, energy, 0, flag) for flag in (False, True)]


def sample_gpu(stop):
    observations = []
    while not stop.is_set():
        try:
            line = subprocess.check_output(['nvidia-smi', '--query-gpu=utilization.gpu,power.draw,temperature.gpu,memory.used', '--format=csv,noheader,nounits'], text=True, timeout=3)
            observations.append([time.time(), *map(float, line.splitlines()[0].split(','))])
        except (OSError, ValueError, subprocess.SubprocessError):
            pass
        stop.wait(.5)
    return observations


def calculate():
    q, gain, loss, cost = np.array(SCENARIOS).T
    odds = np.exp(-np.log(q/(1-q))[:, None] * np.arange(EVIDENCE))
    left, right = 1/(1+odds), odds/(1+odds)
    probs = np.stack((q[:,None]*left + (1-q[:,None])*right,
                      q[:,None]*right + (1-q[:,None])*left), axis=-1)
    args = (cp.asarray(probs), cp.asarray(q), *(cp.asarray(v, dtype='int32') for v in (gain, loss, cost)))
    shape = (len(SCENARIOS), EVIDENCE, CAP+1, 2)
    prev = cp.ones(shape, dtype='float64')
    prev[:,:,0,:] = 0.
    nxt = cp.empty_like(prev)
    gaps = cp.zeros((len(SCENARIOS), CAP+1), dtype='float64')
    kernel = cp.RawKernel(KERNEL, 'bellman')
    kernel.compile()
    blocks = (len(SCENARIOS)*EVIDENCE*(CAP+1) + 255)//256
    cp.cuda.Device().synchronize()
    begin = time.perf_counter()
    snapshots = {}
    evaluated = 0
    for step in range(1, HMAX+1):
        # At most two new signal units per remaining interaction. No queried path hits a clipped boundary.
        lastk = 2*(HMAX-step)
        evaluated += len(SCENARIOS)*(lastk+1)*CAP
        scalar = tuple(map(np.int32, (CAP,EVIDENCE,len(SCENARIOS),lastk)))
        kernel((blocks,), (256,), (prev, nxt, *args, *scalar, gaps))
        prev, nxt = nxt, prev
        if step in HORIZONS:
            snapshots[step] = (cp.asnumpy(prev[:,0,:,:]), gaps.get())
    cp.cuda.Device().synchronize()
    return snapshots, evaluated, time.perf_counter()-begin


def main():
    import threading
    ap = argparse.ArgumentParser()
    ap.add_argument('--output', required=True, type=Path)
    out = ap.parse_args().output
    if not out.is_absolute():
        ap.error('absolute output path required')
    out.mkdir(exist_ok=False)
    start = time.perf_counter()
    stop = threading.Event()
    with ThreadPoolExecutor(max_workers=1) as pool:
        samples = pool.submit(sample_gpu, stop)
        try:
            snapshots, evaluated, kernel_seconds = calculate()
        finally:
            stop.set()
        telemetry = samples.result()
    rows, max_cpu_diff = [], 0.
    for index, (q,gain,loss,cost) in enumerate(SCENARIOS):
        known = oracle(q,gain,loss,cost)
        for h,(values,gaps) in snapshots.items():
            for e in STARTS:
                no,yes = values[index,e]
                perfect = known[h][e]
                assert -1.e-11 < no <= yes+1.e-11 and yes <= perfect+1.e-11 and perfect < 1.+1.e-11
                if q == .5:
                    assert abs(no-yes) < 1.e-11 and abs(no-perfect) < 1.e-11
                if (h==8 and e in (2,8) and index%11==0) or (h==32 and e==8 and q==.7 and gain==2 and loss==4 and cost==1):
                    checks = cpu_check(q,gain,loss,cost,h,e)
                    max_cpu_diff = max(max_cpu_diff, *np.abs(np.array(checks)-[no,yes]))
                rows.append(dict(q=q, gain=gain, loss=loss, cost=cost, horizon=h, initial=e,
                                 no_probe=no, probe_allowed=yes, oracle=perfect,
                                 improvement=yes-no, initial_probe_margin=gaps[index,e]))
    assert max_cpu_diff < 1.e-11
    with (out/'values.csv').open('x',newline='') as f:
        w = csv.DictWriter(f,fieldnames=rows[0]); w.writeheader(); w.writerows(rows)
    device = cp.cuda.runtime.getDeviceProperties(0)
    summary = dict(hidden_mode='fixed, equiprobable for a whole life', reliability_levels=sorted({r['q'] for r in rows}),
                   scenarios=len(SCENARIOS), horizons=HORIZONS, initial_reserves=STARTS,
                   cap=CAP, result_rows=len(rows), gpu_bellman_state_pairs=evaluated,
                   cuda_sweep_seconds=kernel_seconds, total_seconds=time.perf_counter()-start,
                   device=device['name'].decode(), driver=cp.cuda.runtime.driverGetVersion(),
                   python=platform.python_version(), numpy=np.__version__, cupy=cp.__version__,
                   sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), cpu_max_diff=max_cpu_diff,
                   cpu_validation_scenario_starts=2*len(SCENARIOS[::11])+1,
                   nvidia_smi_sample_columns=['epoch','GPU_percent','power_watts','temp_C','VRAM_used_MiB'],
                   nvidia_smi=telemetry,
                   prespecified=[r for r in rows if r['q']==.7 and r['gain']==2 and r['loss']==4 and r['cost']==1 and r['initial']==8 and r['horizon']==64],
                   strict_initial_probe_cells=int(sum(r['initial_probe_margin']>1.e-8 for r in rows)),
                   positive_access_cells=int(sum(r['improvement']>1.e-8 for r in rows)))
    (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in summary.items() if k not in ('nvidia_smi','nvidia_smi_sample_columns')},indent=2))
    print('GPU peak utilization', max((s[1] for s in telemetry), default=None))


if __name__ == '__main__':
    main()
