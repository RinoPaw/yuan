import numpy as np

CHANNEL_NAMES = ['u', 'c', 'h', 'v', 'mu', 'g', 'd6', 'd7', 'd8', 'd9']
EMA_ALPHA = 0.25

class CausalStreamState:
    def __init__(self, D=10, alpha=EMA_ALPHA):
        self.D = D; self.alpha = alpha
        self.prev_x = None
        self.ema_x = np.zeros(D, dtype=float)
        self.t = 0

    def peek_features(self, X_cand):
        K = X_cand.shape[0]
        if self.prev_x is None:
            return X_cand, np.zeros_like(X_cand), np.zeros_like(X_cand)
        return X_cand, X_cand - self.prev_x[None, :], np.broadcast_to(self.ema_x[None, :], (K, self.D)).copy()

    def step(self, x_obs):
        if self.prev_x is None:
            diff_x = np.zeros(self.D, dtype=float)
            ema_curr = np.zeros(self.D, dtype=float)
            self.ema_x = x_obs.copy()
        else:
            diff_x = x_obs - self.prev_x
            ema_curr = self.ema_x.copy()
            self.ema_x = self.alpha * x_obs + (1.0 - self.alpha) * self.ema_x
        self.prev_x = x_obs.copy(); self.t += 1
        return x_obs.copy(), diff_x, ema_curr

def generate_env_series(rng, T, rho=0.80):
    s = np.sqrt(1.0 - rho * rho)
    Z = np.zeros((T, 8), dtype=float)
    Z[0] = rng.normal(0.0, 1.0, 8)
    for t in range(1, T):
        Z[t] = rho * Z[t - 1] + s * rng.normal(0.0, 1.0, 8)
    E = np.zeros((T, 8), dtype=float)
    E[:, 0] = 0.5 * (1.0 + np.tanh(0.8 * Z[:, 0]))
    E[:, 1] = 0.5 * (1.0 + np.tanh(0.8 * Z[:, 1]))
    E[:, 2] = 0.5 * (1.0 + np.tanh(0.8 * Z[:, 2]))
    E[:, 3] = np.tanh(0.8 * Z[:, 3])
    E[:, 4:] = np.tanh(0.8 * Z[:, 4:])
    return E

def eval_physics(terrain, X, dX, mX):
    u, c, h, v, mu, g = X[:, 0], X[:, 1], X[:, 2], X[:, 3], X[:, 4], X[:, 5]
    dh, dg = dX[:, 2], dX[:, 5]
    mu_ema, u_ema = mX[:, 4], mX[:, 0]

    if terrain == 'river':
        disp = 0.90 * u - 0.50 * (h * u) + 0.45 * (v * c) - 0.45 * dh
        cost = 0.30 * u + 0.45 * (h * u) - 0.25 * (v * c) + 0.35 * u_ema
        return disp, cost
    if terrain == 'mud':
        disp = 0.95 * u - 0.35 * (mu * u * u) - 0.40 * (mu_ema * u)
        cost = 0.28 * u + 0.40 * (mu * u * u) + 0.40 * u_ema
        return disp, cost
    if terrain == 'headwind':
        disp = 0.90 * u + 0.50 * (v * c) - 0.50 * dg
        cost = 0.30 * u - 0.30 * (v * c) + 0.55 * dg + 0.35 * u_ema
        return disp, cost
    if terrain == 'static_ctrl':
        disp = 0.90 * u - 0.50 * (h * u) + 0.45 * (v * c)
        cost = 0.30 * u + 0.45 * (h * u) - 0.25 * (v * c)
        return disp, cost
    raise ValueError(f"Unknown terrain: {terrain}")

def build_episode_data(rng, T, n_opts=6, rho=0.80):
    E = generate_env_series(rng, T, rho=rho)
    Xs = np.zeros((T, n_opts, 10), dtype=float)
    for t in range(T):
        Xs[t, :, 0] = rng.uniform(0.15, 1.45, n_opts)
        Xs[t, :, 1] = rng.uniform(-1.0, 1.0, n_opts)
        pert = rng.normal(0.0, 0.22, (n_opts, 8))
        env_k = E[t][None, :] + pert
        env_k[:, :3] = np.clip(env_k[:, :3], 0.0, 1.0)
        env_k[:, 3:] = np.clip(env_k[:, 3:], -1.0, 1.0)
        Xs[t, :, 2:] = env_k
    return Xs
