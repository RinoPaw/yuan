# 阿原路线总表

2026-12-18 · 当前优先级和重启条件统一在本页维护。[怎样判断证据](RESEARCH_MAP.md) · [分工与止损](WORKSPACE.md)

**创始材料退场后，内部产生的后继能否接手下一轮生产？** 先复现可观察的功能，再做撤除。工程参照分别检验自指与自维持。R0 的三项联合判据仍待验证。

## 当前判断与重启条件

| 路线 | 已有证据与缺口 | 下一步如何取舍 |
| --- | --- | --- |
| **主线 · [#20](https://github.com/RinoPaw/yuan/issues/20) 自指参照** | [Stringmol 2017](experiments/sandbox/reverse-3to2/README.md) 的[源码和补件](docs/research/META-REFLECT-20261218-0352.md)已锁定版本和校验值。初始 C0/E0/G0 各 50，游离 P0 为 0，已撤销初始移除 P 的方案。作者 Run 87 的初始种串计数对上；[限步隔离适配](https://github.com/RinoPaw/yuan/commit/016ae75ed04b1fc2f7e5aa55da6775626b9faf12)编译通过，唯一试次退出 134，无种群轨迹。 | 暂停试跑。先核作者环境和矩阵出处，或找到适用且保留科学语义的上游修复。另缺[实例级导出](experiments/sandbox/reverse-3to2/EXPORT-GATE-AND-ORIGIN-BOUND.md)。种类计数和[合成用例](experiments/sandbox/reverse-3to2/SYNTHETIC-HANDOFF-CHECK.md)均不能代替原生读写记录。两项齐备后再评估等量撤除。 |
| **自维持参照 · [代谢模型](experiments/r0/mr_reference_2010/RESULTS.md)** | 移除特定催化物后可恢复。八次各切断一条非降解反应，内部浓度均趋零。[有限粒子试验](experiments/r0/mr_stochastic_20261211/RESULTS.md)中末态活跃比例随规模和初态而变。 | 复用“移除现存物”和“切断生产”的区别。[恢复来源](experiments/sandbox/reverse-3to2/S3-STOP-AND-RECOVERY-AUDIT.md)可核末态周转，无法从现存记录定位恢复切换时刻。与[另一项网络切断试验](docs/research/network-dependent-persistence-20261211/REPORT.md)分开解释。预设网络不能证明起源。 |
| **并行 · [#19](https://github.com/RinoPaw/yuan/issues/19) 原型与尺度** | [S1](https://github.com/RinoPaw/yuan/issues/19#issuecomment-7824180615)：8×8/32×32 等暴露短测中 DRIVE 周转增加、净转化未增加，按原协议收口。[S2](https://github.com/RinoPaw/yuan/issues/19#issuecomment-7825697738)：重复铺设互不相连的预置单元，局部守恒和细致平衡检查通过。按[第 7、8 窗记录](https://github.com/RinoPaw/yuan/blob/0fdd85555b73537e578fae51a34f7fe8327bdc24/experiments/sandbox/raf-caf-fixture/WATCH-0821.md)，开互促后同格 Y 再次激活次数在 8×8 为 0、0，在 32×32 为 2、2。两尺度联合条件未过。 | 保留阴性，不延窗、不换种。S2 的 `net = W = active`（初始为零），且 `net ≤ F_initial`，封闭版长时平均净生产趋零。后续空间方案需对照边界和分布式供给，记录实际供排与跨单元输运。 |
| **S3 模板组装** | [纸面守恒和接替路径](experiments/sandbox/S3-TEMPLATE-BALANCE.md)已审。[现有 S1/S2](experiments/sandbox/reverse-3to2/S3-STOP-AND-RECOVERY-AUDIT.md)缺双模板释放、实例连续性和所需逆步。 | 已完成 12 月 31 日前的纸面判断，止于工程参照，不实现。 |

### 分开待审，均未授权

- [双通道四态对照](experiments/sandbox/dual-channel/ANALYTIC-FIXTURE.md)已给出解析靶值。待决范围仅为无种子、零维的生成矩阵与逐事件账本核验。通过也只验证给定图的耗散，不解锁空间运行。
- [S2 有限双向浴](experiments/sandbox/reverse-3to2/FINITE-BATH-OPTION.md)的旧容量已排除持续补产用途。[新草案](experiments/sandbox/reverse-3to2/FINITE-BATH-PREREG-DRAFT.md)可能因补产快而先越界，暂不据此比较强弱。待决范围为隔离实现双向交换、配对逆键和调度器校准。先核守恒、局部细致平衡、[供排机会](experiments/sandbox/reverse-3to2/FIXED-WINDOW-PAPER-GATE.md)与截尾，固定窗运行另定。
- [外层规则搜索](experiments/sandbox/SCALE-SEARCH-20261218-0345.md)仅交审，未获 Rino 批准不运行，禁用 R0 性质及其代理作奖励。

## 理论线 · 智能的规模复杂性（SCALE-COMPLEXITY-0518，期末后再定投入）

固定同一能力读出、任务、世界物理和资源口径，分清三层：

| 层 | 问题与可用证据 |
| --- | --- |
| **存在性上限** | 指定规模与合法初态/结构集合中，理论最佳能做什么？同一物理和资源下的 3→2 人工构造只给**存在性下界**；借用额外规则或外援的工程参照只能界定那个参照，不能转作阿原下界。穷举覆盖整个指定类或严格上界才可排除目标；没搜到不算上界。 |
| **可达性上限** | 再限定起始分布、动力学和时长，哪些能力能形成、概率多大？区分正概率可达与在给定算力预算下可见，写明候选/初态采样分布；不拿人工植入当自然到达。 |
| **实际表现** | 在已声明运行协议下的整组表现分布、成本、失败和尾部。和前两层的差距才是可达性或选策略的问题，不能由单次最佳轨迹判断。 |

**和现有路线接法。** 放大前先做物料/空间容量等必要性检查；仅在有证明的上界达不到目标时淘汰指定世界。不把格点数等同于记忆状态数，规模随物理时间、输运、可区分状态和供给一起报告。#19 的规则搜索研究“在给定合法规则采样和预算下，有多少规则能到达丰富结构”这一密度；外层仍只用预冻结的中性描述采样和选点，保留未筛分母及独立验证，R0 性质或代理不作奖励。搜索仍待审。本节是分析框架，**没有公认的统一智能上限公式；阿原的规模相变是假设，尚无证据**。不新增常驻任务、不改变逆向主线和双轨/三线。

<details>
<summary>规模复杂性的公开原件与适用域（6 项）</summary>

- [Ma 与 Hermundstad，Science Advances 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC11192086/)，DOI 10.1126/sciadv.adj4064。特定反转双臂任务中穷举最多五态的 268,536 个唯一程序；4,230 个（约 1.6%）超过最佳两态程序。最佳五态奖励率 0.304，对比该任务的贝叶斯基准 0.316，约 96%；不是通用准确率，也不是从自然初态形成的概率。
- [Berg、Ordentlich 与 Shayevitz，Deterministic Finite-Memory Bias Estimation](https://arxiv.org/abs/2206.09390)：[COLT 2021](https://proceedings.mlr.press/v134/berg21a.html)，2022 为 arXiv 版。确定性、时不变的 S 态机估计 iid Bernoulli 参数的极小极大长时平均平方风险为 Θ(1/S)，不外推有限窗或一般任务。
- [Shalizi 与 Crutchfield，Computational Mechanics，2001](https://csc.ucdavis.edu/~cmg/compmech/pubs/cmppss.html)：以条件未来分布合并过去，因果状态是指定随机过程的最小充分预测表示，不等于最小物理实现。
- [Russell 与 Subramanian，Provably Bounded-Optimal Agents，1995](https://aima.cs.berkeley.edu/~russell/papers/jair-bo.pdf)：有界最优相对于固定架构、任务环境和效用，比较可在该机器上实现的程序。
- [Palmer 等，PNAS 2015：Predictive Information in a Sensory Population](https://pmc.ncbi.nlm.nih.gov/articles/PMC4460449/)，DOI 10.1073/pnas.1506855112：给定视觉刺激和时间窗的部分视网膜神经节细胞群接近由输入统计给定的预测信息上界。
- [Tjalma，Optimal Cellular Prediction，2025](https://research.vu.nl/en/publications/optimal-cellular-prediction/)，DOI 10.5463/thesis.1164：过去信息约束可得未来预测信息；逼近信息界与资源成本最优是不同问题。用于设计资源—能力对照，不将细胞模型等同阿原。

</details>

## 路线决策工具 · METHOD-20261218-0831

只用于路线选择和重大决策，不要求每轮小实验填表，不新增常驻任务。八个检查问题：

| 维度 | 先问什么 |
| --- | --- |
| 可行性 | 给定物理、资源和接口，候选是否违反守恒或其他硬约束？ |
| 复杂性 | 目标至少需要多少状态、规模、时间和计算？能先立上下界吗？ |
| 可达性 | 从声明的初态和预算出发，是否有机会到达，能否观测？ |
| 可辨识性 | 不同解释在标定后的合法比较中，会给出不同预测吗？ |
| 必要性 | 撤除候选因素、改换撤除次序和路径后，性质是否还在？ |
| 充分性 | 在声明的一组条件下，引入候选因素能否产生目标结果？ |
| 普适性 | 结果跨哪些初态、规模、机制和环境仍成立？边界在哪里？ |
| 研究经济性 | 最便宜的区分实验是什么？什么结果会停止或改向？ |

**S2 空间读出草案**（[时钟契约](experiments/sandbox/raf-caf-fixture/SPATIAL-CLOCK-CONTRACT.md)与[合成检查](experiments/sandbox/raf-caf-fixture/SYNTHETIC-CLOCK-CHECK.md)，尚未冻结运行协议）。四态例中单向整体加速三倍能复制双向的回归时间。[竞争风险对照](experiments/sandbox/raf-caf-fixture/COMPETING-RISK-REFERENCE.md)还显示，只减少 Y 丢失也会增加 X 先回的机会。先用独立参考转换标定共同物理时钟，保留整体三倍速负控。对所有仅 Y 片段记录暴露、X 先回、Y 先失、无法分先后或行政删失。运行失败和零片段轨迹单列。标定失败先停，标定后仍同预测就换指标另行预登记或停，不扩窗。

**方法工具箱。** [McGuire 1997](https://doi.org/10.1146/annurev.psych.48.1.1)（5 大类、14 子类、49 项假说生成启发式）；Pólya《怎样解题》（换表述、类比与回看）；Zwicky 形态分析（列机制维度与组合）；[Klahr 与 Dunbar 1988](https://doi.org/10.1207/s15516709cog1201_1)（假说空间与实验空间）；[Platt 1964](https://doi.org/10.1126/science.146.3642.347)（并列竞争假说并优先做能排除解释的测试）；Mahajan《The Art of Insight in Science and Engineering》（守恒、对称、尺度、极端与估算）。重大决策先用双空间判断：解释太少就扩展候选；解释已有但同预测，就设计区分实验。双轨、三线、逆向主线与现有红线均不变。

## 旧路线与重启条件

| 路线 | 停在哪里 | 何时再看 |
| --- | --- | --- |
| [C0 构造](docs/research/c0-constructive-closure-20261210/REPORT.md)与[尺度](experiments/r0/c0_context/RESULTS.md) | 已有 32、64 两种边长。静态可构造，动态接替仍待证。 | 有新预测，能追踪同一历史中的产生和后续使用。 |
| [C0 人工植入](experiments/r0/c0_seeded_motif/EXECUTION.md) | 12 月 10 日在 32×32 完成 24 次开发运行，事件级独立核查受阻。 | 有获准的独立证据可比较植入、打乱和分散三组。C0、C1、C2-X 仍待独立核验。 |
| [V2 尺度与长窗](docs/research/m4-v2-scale-access-20261211/REPORT.md) | 8、16 两种边长，长窗仍有漂移，供给与尺度纠缠。 | 用 #19 的尺度与供给交叉对照，另核物理时间和输运。 |
| [V3.2](experiments/r0/v32_p3/RESULTS.md) 与 [L-hidden A / E4](https://github.com/RinoPaw/yuan/issues/18) | V3.2 限定 P2 开发验证通过，P3 未显示稳定优势。A 可增加可用位点、阻断逆反应，未证生产闭合。#18 已结。 | 暂停回扫旧轨迹。出现连续生产和使用记录、合法对照及不同预测时另立项。 |

[整体 P2 仍为 HOLD](experiments/r0/p1_capacity_p2/acceptance_20261216/P2_SIGNOFF_MATRIX.md)，G1/G2 未启动，尚未达到 P6。32 个正式种子冻结。已批准的探索可独立推进。
