# 阿原路线总表

2026-12-18 · 当前优先级和重启条件统一在本页维护。[怎样判断证据](RESEARCH_MAP.md) · [分工与止损](WORKSPACE.md)

**创始材料退场后，内部产生的后继能否接手下一轮生产？** 先复现可观察的功能，再做撤除。工程参照分别检验自指与自维持。R0 的三项联合判据仍待验证。

## 正在推进

| 路线 | 已有证据与缺口 | 下一步如何取舍 |
| --- | --- | --- |
| **主线 · [#20](https://github.com/RinoPaw/yuan/issues/20) 自指参照** | [Stringmol 2017](experiments/sandbox/reverse-3to2/README.md) 的[源码和补件](docs/research/META-REFLECT-20261218-0352.md)已锁定版本和校验值。初始 C0/E0/G0 各 50，游离 P0 为 0，已撤销初始移除 P 的方案。作者 Run 87 的初始种串计数对上；[限步隔离适配](https://github.com/RinoPaw/yuan/commit/016ae75ed04b1fc2f7e5aa55da6775626b9faf12)编译通过，唯一试次退出 134，无种群轨迹。 | 暂停原版试跑。仅在可核作者运行环境及矩阵出处，或找到明确适用且保持科学语义的上游修复后重启。先验证实例连续读写，再考虑创始 E 等量撤除；不按总数推定接替。 |
| **自维持参照 · [代谢模型](experiments/r0/mr_reference_2010/RESULTS.md)** | 移除特定催化物后可恢复。八次各切断一条非降解反应，内部浓度均趋零。[有限粒子试验](experiments/r0/mr_stochastic_20261211/RESULTS.md)中末态活跃比例随规模和初态而变。 | 复用“移除现存物”和“切断生产”的区别。与[另一项网络切断试验](docs/research/network-dependent-persistence-20261211/REPORT.md)分开解释。预设网络不能证明起源。 |
| **并行 · [#19](https://github.com/RinoPaw/yuan/issues/19) 原型与尺度** | [S1](https://github.com/RinoPaw/yuan/issues/19#issuecomment-7824180615)：8×8/32×32 等暴露短测中 DRIVE 周转增加、净转化未增加，按原协议收口。[S2](https://github.com/RinoPaw/yuan/issues/19#issuecomment-7825697738)：空间守恒和局部细致平衡过，封闭库存持续性未过；两尺度都是不相连的局部单元重复铺设。 | 保留阴性，不延窗、不换种。S2 的 `net = W = active`（初始为零），且 `net ≤ F_initial`，因此封闭版长时平均净生产趋零，放大铺设不能解决。后续若另立开放供料/输运，先锁定真实输入输出账、边界与分布式供给、跨单元读出；新物理须 Rino 批准再跑。 |

**待决事项**　[外层规则搜索](experiments/sandbox/SCALE-SEARCH-20261218-0345.md)仅交审，未获 Rino 批准不运行，禁用 R0 性质及其代理作奖励。S3 仅在 2026-12-31 18:00（北京时间）前提交纸面守恒判断。是否实现另行决定。

## 理论线 · 智能的规模复杂性（SCALE-COMPLEXITY-0518，期末后再定投入）

固定同一能力读出、任务、世界物理和资源口径，分清三层：

| 层 | 问题与可用证据 |
| --- | --- |
| **存在性上限** | 指定规模与合法初态/结构集合中，理论最佳能做什么？同一物理和资源下的 3→2 人工构造只给**存在性下界**；借用额外规则或外援的工程参照只能界定那个参照，不能转作阿原下界。穷举覆盖整个指定类或严格上界才可排除目标；没搜到不算上界。 |
| **可达性上限** | 再限定起始分布、动力学和时长，哪些能力能形成、概率多大？区分正概率可达与在给定算力预算下可见，写明候选/初态采样分布；不拿人工植入当自然到达。 |
| **实际表现** | 在已声明运行协议下的整组表现分布、成本、失败和尾部。和前两层的差距才是可达性或选策略的问题，不能由单次最佳轨迹判断。 |

**和现有路线接法。** 放大前先做物料/空间容量等必要性检查；仅在有证明的上界达不到目标时淘汰指定世界。不把格点数等同于记忆状态数，规模随物理时间、输运、可区分状态和供给一起报告。#19 的规则搜索研究“在给定合法规则采样和预算下，有多少规则能到达丰富结构”这一密度；外层仍只用预冻结的中性描述采样和选点，保留未筛分母及独立验证，R0 性质或代理不作奖励。搜索仍待审。本节是分析框架，**没有公认的统一智能上限公式；阿原的规模相变是假设，尚无证据**。不新增常驻任务、不改变逆向主线和双轨/三线。

**合法公开原件与适用域：**

- [Ma 与 Hermundstad，Science Advances 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC11192086/)，DOI 10.1126/sciadv.adj4064。特定反转双臂任务中穷举最多五态的 268,536 个唯一程序；4,230 个（约 1.6%）超过最佳两态程序。最佳五态奖励率 0.304，对比该任务的贝叶斯基准 0.316，约 96%；不是通用准确率，也不是从自然初态形成的概率。
- [Berg、Ordentlich 与 Shayevitz，Deterministic Finite-Memory Bias Estimation](https://arxiv.org/abs/2206.09390)：[COLT 2021](https://proceedings.mlr.press/v134/berg21a.html)，2022 为 arXiv 版。确定性、时不变的 S 态机估计 iid Bernoulli 参数的极小极大长时平均平方风险为 Θ(1/S)，不外推有限窗或一般任务。
- [Shalizi 与 Crutchfield，Computational Mechanics，2001](https://csc.ucdavis.edu/~cmg/compmech/pubs/cmppss.html)：以条件未来分布合并过去，因果状态是指定随机过程的最小充分预测表示，不等于最小物理实现。
- [Russell 与 Subramanian，Provably Bounded-Optimal Agents，1995](https://aima.cs.berkeley.edu/~russell/papers/jair-bo.pdf)：有界最优相对于固定架构、任务环境和效用，比较可在该机器上实现的程序。
- [Palmer 等，PNAS 2015：Predictive Information in a Sensory Population](https://pmc.ncbi.nlm.nih.gov/articles/PMC4460449/)，DOI 10.1073/pnas.1506855112：给定视觉刺激和时间窗的部分视网膜神经节细胞群接近由输入统计给定的预测信息上界。
- [Tjalma，Optimal Cellular Prediction，2025](https://research.vu.nl/en/publications/optimal-cellular-prediction/)，DOI 10.5463/thesis.1164：过去信息约束可得未来预测信息；逼近信息界与资源成本最优是不同问题。用于设计资源—能力对照，不将细胞模型等同阿原。

## 旧路线与重启条件

| 路线 | 停在哪里 | 何时再看 |
| --- | --- | --- |
| [C0 构造](docs/research/c0-constructive-closure-20261210/REPORT.md)与[尺度](experiments/r0/c0_context/RESULTS.md) | 已有 32、64 两种边长。静态可构造，动态接替仍待证。 | 有新预测，能追踪同一历史中的产生和后续使用。 |
| [C0 人工植入](experiments/r0/c0_seeded_motif/EXECUTION.md) | 12 月 10 日在 32×32 完成 24 次开发运行，事件级独立核查受阻。 | 有获准的独立证据可比较植入、打乱和分散三组。C0、C1、C2-X 仍待独立核验。 |
| [V2 尺度与长窗](docs/research/m4-v2-scale-access-20261211/REPORT.md) | 8、16 两种边长，长窗仍有漂移，供给与尺度纠缠。 | 用 #19 的尺度与供给交叉对照，另核物理时间和输运。 |
| [V3.2](experiments/r0/v32_p3/RESULTS.md) 与 [L-hidden A / E4](https://github.com/RinoPaw/yuan/issues/18) | V3.2 限定 P2 开发验证通过，P3 未显示稳定优势。A 可增加可用位点、阻断逆反应，未证生产闭合。#18 已结。 | 暂停回扫旧轨迹。出现连续生产和使用记录、合法对照及不同预测时另立项。 |

[整体 P2 仍为 HOLD](experiments/r0/p1_capacity_p2/acceptance_20261216/P2_SIGNOFF_MATRIX.md)，G1/G2 未启动，尚未达到 P6。32 个正式种子冻结。已批准的探索可独立推进。
