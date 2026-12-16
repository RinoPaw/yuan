"""Independent forward test of the prespecified Bayesian-control result and a cue sham."""
import argparse
import hashlib
import json
from pathlib import Path
import time

import cupy as cp
import numpy as np


HORIZON, CAP, START, N = 64, 64, 8, 2**21
Q, GAIN, LOSS, COST = 0.7, 2, 4, 1
LIMIT = 2*HORIZON


def make_policy(probe_cost=COST):
    """Signed evidence; explicit actions, without using the CUDA backward kernel."""
    ks = np.arange(-LIMIT,LIMIT+1)
    energy = np.arange(CAP+1)
    prior = (1/(1+((1-Q)/Q)**ks))[:,None]
    signal = prior*Q + (1-prior)*(1-Q)
    kindex = lambda change: np.clip(ks+change+LIMIT,0,2*LIMIT)[:,None]
    win = np.minimum(CAP,energy+GAIN)
    fail = np.maximum(0,energy-LOSS)
    paid = np.maximum(0,energy-COST)
    after_probe = np.maximum(0,energy-probe_cost)
    values = np.broadcast_to(energy>0,(2*LIMIT+1,CAP+1)).astype(float)
    policies = np.zeros((2,HORIZON+1,2*LIMIT+1,CAP+1),dtype=np.uint8)
    predictions = []
    for arm in range(2):
        v = values.copy()
        for t in range(1,HORIZON+1):
            left = signal*v[kindex(1),win] + (1-signal)*v[kindex(-1),fail]
            right = (1-signal)*v[kindex(-1),win] + signal*v[kindex(1),fail]
            wait = v[:,paid]
            moves = [left,right,wait]
            if arm:
                probe = np.zeros_like(v)
                for truth,p_truth in ((1,prior),(-1,1-prior)):
                    for s1 in (1,-1):
                        for s2 in (1,-1):
                            p1 = Q if s1 == truth else 1-Q
                            p2 = Q if s2 == truth else 1-Q
                            probe += p_truth*p1*p2*v[kindex(s1+s2),after_probe]
                moves.append(probe)
            rewards = np.stack(moves)
            best = rewards.max(axis=0)
            # Prefer lower-numbered actions within floating-point tie tolerance.
            policies[arm,t] = np.argmax(rewards>=best-1e-13,axis=0)
            v = best
            v[:,0] = 0
        predictions.append(float(v[LIMIT,START]))
    return policies,predictions


KERNEL = r'''
__device__ uint4 philox(unsigned id, unsigned tick) {
  uint4 c = make_uint4(id,tick,0u,0u);
  unsigned k0=0x20261210U, k1=0x91e0a35bU;
  for(int r=0;r<10;r++) {
    unsigned hi0=__umulhi(0xD2511F53U,c.x), lo0=0xD2511F53U*c.x;
    unsigned hi1=__umulhi(0xCD9E8D57U,c.z), lo1=0xCD9E8D57U*c.z;
    c = make_uint4(hi1 ^ c.y ^ k0,lo1,hi0 ^ c.w ^ k1,lo0);
    k0+=0x9E3779B9U; k1+=0xBB67AE85U;
  }
  return c;
}
extern "C" __global__ void replay(const unsigned char* policies, unsigned char* outcomes,
                                  unsigned char* probes, int n) {
  const int id = blockIdx.x*blockDim.x+threadIdx.x;
  if (id >= n) return;
  uint4 init = philox(id,64u);
  const int truth = (init.x & 1) ? 1:-1, sham = (init.y & 1) ? 1:-1;
  const unsigned threshold = 3006477107U; // 0.7 times 2^32, rounded down
  int e[3]={8,8,8}, k[3]={0,0,0}, queried[3]={0,0,0};
  for(int tick=0;tick<64;tick++) {
    if(e[0]<=0 && e[1]<=0 && e[2]<=0) break;
    uint4 u = philox(id,tick);
    int honest = (u.x < threshold) ? truth : -truth;
    for(int m=0;m<3;m++) {
      if(e[m]<=0) continue;
      int arm=m>0, t=64-tick;
      unsigned char move = policies[(((arm*65+t)*257+(k[m]+128))*65+e[m])];
      if (move<2) {
        int choice = move==0 ? 1 : -1;
        e[m]=min(64,e[m]+(choice==honest ? 2 : -4));
        k[m]+=honest;
      } else {
        e[m]-=1;
        if (move==3 && e[m]>0) {
          queried[m]++;
          int source = m==1 ? truth : sham;
          k[m]+= (u.y<threshold ? source : -source)+(u.z<threshold ? source : -source);
        }
      }
    }
  }
  for(int m=0;m<3;m++) {
    outcomes[m*n+id]=e[m]>0;
    probes[m*n+id]=queried[m];
  }
}
'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--output', required=True, type=Path)
    path = ap.parse_args().output
    if not path.is_absolute():
        ap.error('Use absolute output path')
    policies, theoretical = make_policy()
    device_policy = cp.asarray(policies)
    outcomes = cp.empty((3,N),dtype='uint8')
    probes = cp.empty_like(outcomes)
    replay = cp.RawKernel(KERNEL,'replay')
    replay.compile()
    cp.cuda.Device().synchronize(); start = time.perf_counter()
    replay(((N+255)//256,), (256,), (device_policy,outcomes,probes,np.int32(N)))
    cp.cuda.Device().synchronize(); seconds = time.perf_counter()-start
    outcomes = cp.asnumpy(outcomes).astype(np.int8)
    means = outcomes.mean(axis=1)
    ses = np.sqrt(means*(1-means)/N)
    assert max(np.abs(means[:2]-theoretical)/ses[:2]) < 6
    diffs = {}
    for baseline,name in ((0,'informative_minus_no_probe'),(2,'informative_minus_sham')):
        delta = outcomes[1] - outcomes[baseline]
        diffs[name] = dict(mean=float(delta.mean()), se=float(delta.std(ddof=1)/np.sqrt(N)))
    sensitivities = []
    for cost in (1,2,3,4,5,6):
        cost_policy, values = (policies,theoretical) if cost==COST else make_policy(cost)
        sensitivities.append(dict(probe_cost=cost, blind_wait_cost=COST, survival=values[1],
                                  gain=values[1]-theoretical[0], initial_action=int(cost_policy[1,HORIZON,LIMIT,START])))
    report = dict(replicates=N, cases=['no_probe','informative_probe','sham_probe'],
                  fixed_wait_cost_sensitivity=sensitivities,
                  paired=True, cuda_seconds=seconds, formula='Philox4x32-10',
                  source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  values_from_signed_cpu_solver=theoretical, mean_survival=means.tolist(),
                  monte_carlo_se=ses.tolist(), paired_differences=diffs,
                  mean_completed_probes=probes.get().mean(axis=1).tolist())
    with path.open('x',encoding='utf-8') as file:
        json.dump(report,file,indent=2)
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    main()
