import math

A_RATE = 4.0
DELTA_A = 0.8
DELTA_B = 0.6
K_A = 1.2
K_B = 0.7
RATIOS = (0.25, 0.5, 1.0, 2.0, 4.0)


def rate_b(ratio):
    return ratio * 0.1008


def equilibrium(ratio):
    if ratio <= 1.0:
        return None
    b = rate_b(ratio)
    gamma = A_RATE * b / (DELTA_A * DELTA_B)

    def b_of_a(a):
        return b * a / (DELTA_B * (K_A + a))

    def residual(a):
        return (K_A + a) * (K_B + b_of_a(a)) - gamma

    lo, hi = 0.0, A_RATE / DELTA_A
    assert residual(lo) < 0.0 < residual(hi)
    for _ in range(200):
        mid = (lo + hi) / 2.0
        if residual(mid) < 0.0:
            lo = mid
        else:
            hi = mid
    a = (lo + hi) / 2.0
    return a, b_of_a(a)


def external_rates(ratio):
    a_eq, b_eq = equilibrium(ratio)
    return (
        A_RATE * b_eq / (K_B + b_eq),
        rate_b(ratio) * a_eq / (K_A + a_eq),
    )


def rhs(y, ratio, mode="full"):
    a, b = y
    b_rate = rate_b(ratio)
    if mode == "external":
        birth_a, birth_b = external_rates(ratio)
    else:
        a_factor = 0.0 if mode in ("cut_A", "stock") else 1.0
        b_factor = 0.0 if mode == "stock" else 1.0
        birth_a = a_factor * A_RATE * b / (K_B + b)
        birth_b = b_factor * b_rate * a / (K_A + a)
    return birth_a - DELTA_A * a, birth_b - DELTA_B * b


def rk4(y0, ratio, t_final, dt, mode="full"):
    y = (float(y0[0]), float(y0[1]))
    steps = int(round(t_final / dt))
    assert abs(steps * dt - t_final) < 1e-12
    for _ in range(steps):
        k1 = rhs(y, ratio, mode)
        y2 = (y[0] + dt * k1[0] / 2.0, y[1] + dt * k1[1] / 2.0)
        k2 = rhs(y2, ratio, mode)
        y3 = (y[0] + dt * k2[0] / 2.0, y[1] + dt * k2[1] / 2.0)
        k3 = rhs(y3, ratio, mode)
        y4 = (y[0] + dt * k3[0], y[1] + dt * k3[1])
        k4 = rhs(y4, ratio, mode)
        y = (
            y[0] + dt * (k1[0] + 2*k2[0] + 2*k3[0] + k4[0]) / 6.0,
            y[1] + dt * (k1[1] + 2*k2[1] + 2*k3[1] + k4[1]) / 6.0,
        )
        assert y[0] >= -1e-8 and y[1] >= -1e-8
    return y


def relative_error(y, target):
    return max(abs(y[0]-target[0])/target[0], abs(y[1]-target[1])/target[1])
