# A/L2/EQ 清洁复跑（开发）

基线代码 1f99dd29d583f4fb56723ebcb0aaa91225ce9eee；本提交新增的 `run.py` 为实际运行器，不修改物理或原协议。开发种子：无。只重求 A/L2 的 EQ 稳态，不调用抽样、CAL、E 或 G1/G2。历史结果不作为输入或验收依据。

Linux x86_64，Python 3.12.16，NumPy 2.3.5，SciPy 1.17.0，单线程。输入 `P2-2_L2_reference_raw.zip` SHA-256 `f54941f7e84a7168190b9e7fbb9b4616ca3d7e9c89e5e35ee8d31ca8e75ced19`；只读 A 的 states/macro/projection/events 四表，不读存档向量或摘要。既有 EQ 事件参数与投影不变。按理论 Gibbs 最大轨道质量（并列取最小索引）作锚。SuperLU：COLAMD、主元阈值 1、Equil、NOREFINE、binary64；不自动改求解器或重试。

```sh
# 从仓库检出本事前提交，进入本目录；EQZIP 必须为上述原包。
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python3 -B run.py "$EQZIP" dev-result > attempt.log 2>&1
```

接受条件：四表一致、支持图单一强连通类、转移列守恒且非负、保存的向量有限严格正且归一；理论 Gibbs 逐通道绝对/对数流差，数值向量宏观 L1/平稳 L1，净化学流、边界功和熵产绝对值各 ≤1e-12。格点投影及保存向量逐通道绝对、对数流差另报；保存向量对数差超 1e-12 必留 FLAG，沿用原理论 Gibbs 作为此项硬判对象，不能把 FLAG 改成通过。向量字节摘要与实际计算摘要/补表绑定。失败或工具错误保留首次记录，不静默改配置；重复运行只用于验证复现，不算新样本。任何通过只报告 A/EQ 开发结果，不修改旧结论、不宣告 P2 全过。
