"""向量化 HSIC —— 语义与原 hsic_rbf 完全一致，只去掉 Python 逐维循环开销。

原实现对每个维度 i 调用一次 hsic_rbf，内部构造 N×N 矩阵。
这里一次性算完所有 D 维，且 kernel 矩阵按列向量化计算。

数值必须与标量版一致（有断言测试）。
"""
import numpy as np


def hsic_rbf_fast(Xb, resid):
    """输入 Xb: (N, D)，resid: (N,)。返回 (D,) 的 HSIC 相关。"""
    N, D = Xb.shape
    dx = np.abs(Xb[:, None, :] - Xb[None, :, :])          # (N,N,D)
    dy = np.abs(resid[:, None] - resid[None, :])          # (N,N)
    sx = np.median(dx.reshape(-1, D), axis=0) + 1e-6      # (D,)
    sy = float(np.median(dy)) + 1e-6
    K = np.exp(-((dx / sx[None, None, :]) ** 2))          # (N,N,D)
    L = np.exp(-((dy / sy) ** 2))                         # (N,N)
    # 双中心化
    Kc = K - K.mean(0, keepdims=True) - K.mean(1, keepdims=True) + K.mean((0, 1), keepdims=True)
    Lc = L - L.mean(0, keepdims=True) - L.mean(1, keepdims=True) + L.mean()
    c = (Kc * Lc[:, :, None]).mean((0, 1))                # (D,)
    vx = (Kc * Kc).mean((0, 1))                           # (D,)
    vy = float((Lc * Lc).mean())
    out = np.zeros(D)
    ok = (c > 0) & (vx >= 1e-18) & (vy >= 1e-18)
    out[ok] = c[ok] / np.sqrt(vx[ok] * vy)
    return out


if __name__ == '__main__':
    from yuan_minimal import hsic_rbf
    rng = np.random.default_rng(0)
    for trial in range(30):
        N = int(rng.integers(12, 49)); D = int(rng.integers(2, 17))
        Xb = rng.uniform(-1, 1, (N, D)); r = rng.normal(0, 0.3, N)
        ref = np.array([hsic_rbf(Xb[:, i], r) for i in range(D)])
        got = hsic_rbf_fast(Xb, r)
        d = np.max(np.abs(ref - got))
        assert d < 1e-12, f"trial {trial} 最大偏差 {d}"
    print("HSIC_FAST_MATCHES_SCALAR_OK  (30 组随机测试, 偏差 < 1e-12)")
