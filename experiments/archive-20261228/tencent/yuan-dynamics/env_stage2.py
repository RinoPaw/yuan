import numpy as np
from env_lab import CausalStreamState, generate_env_series, eval_physics, build_episode_data

def build_hazard_episode_data(rng, T, n_normal=6, n_hazard=2, rho=0.80):
    """Standard 6 options + 2 high-power/high-variance outlier options per step."""
    E = generate_env_series(rng, T, rho=rho)
    n_opts = n_normal + n_hazard
    Xs = np.zeros((T, n_opts, 10), dtype=float)
    for t in range(T):
        # Normal options (identical distribution to build_episode_data)
        Xs[t, :n_normal, 0] = rng.uniform(0.15, 1.45, n_normal)
        Xs[t, :n_normal, 1] = rng.uniform(-1.0, 1.0, n_normal)
        # High-power hazard/opportunity options
        Xs[t, n_normal:, 0] = rng.uniform(1.75, 2.50, n_hazard)
        Xs[t, n_normal:, 1] = rng.uniform(-1.0, 1.0, n_hazard)
        pert = rng.normal(0.0, 0.22, (n_opts, 8))
        env_k = E[t][None, :] + pert
        env_k[:, :3] = np.clip(env_k[:, :3], 0.0, 1.0)
        env_k[:, 3:] = np.clip(env_k[:, 3:], -1.0, 1.0)
        Xs[t, :, 2:] = env_k
    return Xs

def update_energy(E, c_obs, r0, E_max):
    """Energy balance: E_{t+1} = min(E_max, E_t + r0 - max(0, c_t)). Alive iff E_{t+1} > 0."""
    c_eff = max(0.0, float(c_obs))
    E_next = min(float(E_max), float(E) + float(r0) - c_eff)
    alive = E_next > 0.0
    return E_next, alive

def calibrate_pools():
    rng = np.random.default_rng(42)
    for pool_name, fn in [('standard(6)', build_episode_data), ('hazard(6+2)', build_hazard_episode_data)]:
        print(f"=== Pool: {pool_name} ===")
        for ter in ['river', 'mud', 'headwind']:
            Xs = fn(rng, 1000)
            cs = CausalStreamState(10)
            c_min, c_max, c_avg, c_haz, u_orac, u_rand, u_safe = [], [], [], [], [], [], []
            for t in range(1000):
                Xc = Xs[t]; _, dXc, mXc = cs.peek_features(Xc)
                d, c = eval_physics(ter, Xc, dXc, mXc)
                u = d - c
                c_min.append(c.min()); c_max.append(c.max()); c_avg.append(c.mean())
                if Xc.shape[0] > 6: c_haz.append(c[6:].mean())
                u_orac.append(u.max()); u_rand.append(u.mean()); u_safe.append(u[int(np.argmin(c))])
                cs.step(Xc[int(np.argmax(u))])
            hx = f" c_haz={np.mean(c_haz):.2f}" if c_haz else ""
            print(f"  {ter:<10} c_min={np.mean(c_min):.2f} c_avg={np.mean(c_avg):.2f} c_max={np.mean(c_max):.2f} p95_max={np.percentile(c_max,95):.2f}{hx} | u_rand={np.mean(u_rand):+.2f} u_safe={np.mean(u_safe):+.2f} u_orac={np.mean(u_orac):+.2f}")

if __name__ == '__main__':
    calibrate_pools()
