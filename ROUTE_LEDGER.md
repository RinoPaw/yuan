# 阿原路线总表

2026-12-18 · [研究目标与证据](RESEARCH_MAP.md) · [分工与止损](WORKSPACE.md) · [R0](foundations/R0_CHARTER.md)

## 本轮主线 · 后继能否在创始者退场后接手生产？

继续从已知功能往回拆。先在有完整逐票记录的 S2 参照上验证能否识别接手。Stringmol 只保留已核的种类级更替作背景，当前判断不依赖它；实例接手与原运行条件未证。见下方 [3→2 证据清单](#32-证据清单--orch-20261218-1851)。

**为什么换重点。** [原批](https://github.com/RinoPaw/yuan/pull/25) 8 对均未达到预定外流次数。[逐票复核](https://github.com/RinoPaw/yuan/pull/27)中，5/16 个单臂窗的计数模型在所有相容的身份分配下，都要求至少一次窗内新活化者参与对族后续正向生产；没有观测到连续实例 ID，只作族级参与参照。更严格地问“两枚初始活性模板是否均已外流，随后又有生产”，9 条容许相反的身份解释，另 7 条可排除，0 条能确证。前后两问不同，槽位排序不能当作固定身份。后生参与不等于完成接替，三项 R0 联合判据仍未验证。

**下一项工作 · [#19](https://github.com/RinoPaw/yuan/issues/19) 联动 [#20](https://github.com/RinoPaw/yuan/issues/20)。** 阿梭先做独立于动力学的实例记录与检验，Leo 复核。以 [0 mutual 第 513、634 票](https://github.com/RinoPaw/yuan/blob/72e3309d84b60fd2f03727ea6ac5dd2cba4b2cdf/experiments/sandbox/s2-handoff/README.md)为固定反例，构造两条明确标为合成的历史。一次让初始 Y 先离场，一次让后生 Y 先离场并让初始 Y 留到窗尾。记录激活来源、实际参与者、产物及退出，分清材料身份和连续活性。

- 验收时两条有身份记录须分别判定接手成立、窗内未成立。去掉身份，两条应还原同一份原始计数与事件顺序，判为未知。不得给旧记录补猜身份。
- 若需改变转移、主随机流或提议顺序，停在接口缺口。通过后只评估前瞻记录成本与可观察机会。新批另立协议，原批不扩窗、不换种、不按通过率排名。

## 暂停路线与重启条件

| 路线 | 现有证据 | 何时再动 |
| --- | --- | --- |
| S2 有限浴 | [#25](https://github.com/RinoPaw/yuan/pull/25) 已获准的隔离首批 16 臂完整、无截尾，单窗单族最多 8 次外流，目标 20。[#26](https://github.com/RinoPaw/yuan/pull/26) 复核 16,384 票及越界计数。 | 暂停固定窗效应比较。[只扩浴容](experiments/sandbox/reverse-3to2/FINITE-BATH-OPPORTUNITY-1541.md)和[只增外流票](experiments/sandbox/reverse-3to2/FINITE-BATH-CLOCK-1551.md)均已判退。先证明两族可同时保有足够参与机会，另审后再考虑新批。 |
| [Stringmol 2017](experiments/sandbox/reverse-3to2/README.md) | [论文](https://doi.org/10.1098/rsif.2016.1033)及[作者 Run 87 留存](experiments/sandbox/reverse-3to2/UCA-2017-run087-reference.md)只支持种类级更替。初始 C/E/G 各 50，无游离 P。[唯一限步试次](https://github.com/RinoPaw/yuan/pull/23)退出 134，无种群轨迹。 | 实例接手及原运行条件未证，不能引作 3→2 实例接手或复现支撑。仅在补齐原环境、实际所用矩阵、[原生实例导出](experiments/sandbox/reverse-3to2/EXPORT-GATE-AND-ORIGIN-BOUND.md)后再议。不重复试跑或同一出处核查。 |
| [代谢参照](experiments/r0/mr_reference_2010/RESULTS.md) | [单删恢复、双删两顺序均未恢复](experiments/sandbox/reverse-3to2/PIEDRAFITA-ORDER-1601-RESULTS.md)。[通量](experiments/sandbox/reverse-3to2/PIEDRAFITA-FLUX-1621.md)能排除只靠初始库存，但[早期回升](experiments/sandbox/reverse-3to2/PIEDRAFiTA-FORWARD-AXIS.md)可由逆向补池解释。 | 停止扫延迟和重复推导同一总量。能区分补池与新生成的来源记录才重启。与[有限粒子试验](experiments/r0/mr_stochastic_20261211/RESULTS.md)、[删边试验](docs/research/network-dependent-persistence-20261211/REPORT.md)分开解释。 |
| [S1](https://github.com/RinoPaw/yuan/pull/21) 与 [封闭 S2](https://github.com/RinoPaw/yuan/pull/22) | S1 的 DRIVE 周转增加，净转化未增。S2 同格 Y 末两窗再激活在 8×8 为 0、0，32×32 为 2、2。封闭版净产受初始 F 限制，单元互不相连。 | 按原判收口。新空间设计要能区分边界和分布式供给、实际输运及跨单元效应。 |
| [S3 模板组装](experiments/sandbox/S3-TEMPLATE-BALANCE.md) | [纸面判断](experiments/sandbox/reverse-3to2/S3-STOP-AND-RECOVERY-AUDIT.md)已完成，原 S1/S2 缺双模板释放、连续身份和所需逆步。 | 止于工程参照，暂不实现。 |

[双通道四态](experiments/sandbox/dual-channel/ANALYTIC-FIXTURE.md)的解析靶值只回答耗散问题，暂缓实现。[外层规则搜索](experiments/sandbox/SCALE-SEARCH-20261218-0345.md)未获批准，不启动。重大物理、R0 修订、正式验证沿用[原权限](AGENTS.md)。本轮由 GPT 按 Rino 授权调整工作顺序，本轮无 Gemini 独立复核。

## 3→2 证据清单 · ORCH-20261218-1851

以 `113a24d` 路线总表、[#20](https://github.com/RinoPaw/yuan/issues/20) 与其已归档参照为边界，只清理证据用途。编号是证据组，不是试验次数；同一参照的续算不当独立支持。

| 编号 | 已有记录与出处 | 现状态 |
| --- | --- | --- |
| 3R-01 | S2 旧档 5/16 单臂窗在计数模型的所有相容身份分配下，均有窗内新活化者参与对族后续正向生产，[逐票报告](https://github.com/RinoPaw/yuan/blob/72e3309d84b60fd2f03727ea6ac5dd2cba4b2cdf/experiments/sandbox/s2-handoff/README.md)。 | **族级参与，仅作参照，非 3→2 实例接手支撑。** 旧逐票计数加可交换性可给出存在性下界，无法指认一条连续实例链。 |
| 3R-02 | 同一 S2 复读问双创始实际外流后又有正向生产：9 条允许相反身份解释、7 条排除、0 条确证，[事后身份表](https://github.com/RinoPaw/yuan/blob/72e3309d84b60fd2f03727ea6ac5dd2cba4b2cdf/experiments/sandbox/s2-handoff/observed.csv)。 | **未证：真实实例接手。** 不把相容范围当作已恢复的真实身份；原 0/8 外流机会门不改。 |
| 3R-03 | Stringmol 2017 图 6b、§5.4 Run 87，[作者 2.1d 种类计数与祖先记录](experiments/sandbox/reverse-3to2/UCA-2017-run087-reference.md)。 | **保留：种类级更替已核，仅背景。** |
| 3R-04 | Stringmol 原码按相同序列归类，缺连续出生、读写和退场实例；§7 仅明载 v0.2.3.3；原配置的 SUBMAT 绝对路径与同版仓库矩阵不能证明历史字节一致，原编译/运行环境未证，[导出核查](experiments/sandbox/reverse-3to2/EXPORT-GATE-AND-ORIGIN-BOUND.md)、[配置锁定记录](docs/research/META-REFLECT-20261218-0352.md)。 | **随本次降级失效：不得当作 3→2 的实例接手或复现支撑。** 历史失败保留，无合法重启依据。 |
| 3R-05 | Piedrafita [物料上界](experiments/sandbox/reverse-3to2/PIEDRAFITA-FEED-BUDGET-1611.md)排除库存独撑长窗，[扰动](experiments/sandbox/reverse-3to2/PIEDRAFiTA-FORWARD-AXIS.md)未排除逆向补池与固定底物传递；[撤除顺序](experiments/sandbox/reverse-3to2/PIEDRAFITA-ORDER-1601-RESULTS.md)、[有限粒子延伸](experiments/r0/mr_stochastic_20261211/RESULTS.md)仅给定参照及初态。 | **随本次降级失效：不得以恢复、周转或物料差推实例接手。** 排除库存独撑的已核结论保留，原账不重开。 |
| 3R-06 | 12-11 独立 Brownian 短窗造边、持续删边与一次删边，[原实验](docs/research/network-dependent-persistence-20261211/REPORT.md)、[旧档周转核查](experiments/sandbox/reverse-3to2/S3-STOP-AND-RECOVERY-AUDIT.md)。 | **保留：有限窗周转工程参照。** 边反复退出和恢复未辨哪个新边实际催生下一代。 |
| 3R-07 | [合成事件验收](experiments/sandbox/reverse-3to2/SYNTHETIC-HANDOFF-CHECK.md)用预置身份检查接手、反例与未知。 | **保留：观察工具检查。** 合成正例不是实际系统的接手。 |

合计 7 组：族级参与参照 1、完整实例接手未证 1、背景 1、同接手／复现归因脱钩 2、有限窗工程参照 1、工具检查 1。**3→2 无已核实例接手支撑，暂停待 Rino。** 不补跑、不扩项、不追新证据；不处理 S2 待批项或 PR 合并。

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

**方法工具箱。** [McGuire 1997](https://doi.org/10.1146/annurev.psych.48.1.1)（5 大类、14 子类、49 项假说生成启发式）；Pólya《怎样解题》（换表述、类比与回看）；Zwicky 形态分析（列机制维度与组合）；[Klahr 与 Dunbar 1988](https://doi.org/10.1207/s15516709cog1201_1)（假说空间与实验空间）；[Platt 1964](https://doi.org/10.1126/science.146.3642.347)（并列竞争假说并优先做能排除解释的测试）；Mahajan《The Art of Insight in Science and Engineering》（守恒、对称、尺度、极端与估算）。重大决策先用双空间判断：解释太少就扩展候选；解释已有但同预测，就设计区分实验。研究优先级见页首。

## 历史路线与重启条件

| 路线 | 停在哪里 | 何时再看 |
| --- | --- | --- |
| [C0 构造](docs/research/c0-constructive-closure-20261210/REPORT.md)与[尺度](experiments/r0/c0_context/RESULTS.md) | 已有 32、64 两种边长。静态可构造，动态接替仍待证。 | 有新预测，能追踪同一历史中的产生和后续使用。 |
| [C0 人工植入](experiments/r0/c0_seeded_motif/EXECUTION.md) | 12 月 10 日在 32×32 完成 24 次开发运行，事件级独立核查受阻。 | 有获准的独立证据可比较植入、打乱和分散三组。C0、C1、C2-X 仍待独立核验。 |
| [V2 尺度与长窗](docs/research/m4-v2-scale-access-20261211/REPORT.md) | 8、16 两种边长，长窗仍有漂移，供给与尺度纠缠。 | 用 #19 的尺度与供给交叉对照，另核物理时间和输运。 |
| [V3.2](experiments/r0/v32_p3/RESULTS.md) 与 [L-hidden A / E4](https://github.com/RinoPaw/yuan/issues/18) | V3.2 限定 P2 开发验证通过，P3 未显示稳定优势。A 可增加可用位点、阻断逆反应，未证生产闭合。#18 已结。 | 暂停回扫旧轨迹。出现连续生产和使用记录、合法对照及不同预测时另立项。 |

[整体 P2 仍为 HOLD](experiments/r0/p1_capacity_p2/acceptance_20261216/P2_SIGNOFF_MATRIX.md)，G1/G2 未启动，尚未达到 P6。32 个正式种子冻结。已批准的探索可独立推进。

## S2 活化占比判别线证据清单 · ORCH-20261219-0319

以 0234 分辨率核算、0237 独立回读与曲线验收、0306 独立回读为边界。以下编号为证据组；所有读数只在原口径内使用。

| 编号 | 已有记录与出处 | 现状态 |
| --- | --- | --- |
| SEL-01 | [旧协议与逐票档](https://github.com/RinoPaw/yuan/tree/e8d931eec6c1684e447eaebaaca8a2583f4df8d1/experiments/sandbox/s2-finite-bath)；数字据 0234、0237 独立回读及 0306 验收。32 槽／族、8 对开发窗、每臂每窗 1,024 票，统计单位为 8 对。3σ 最小可分辨差 X 3.469882 pp、Y 2.095203 pp，分别大于旧档同侧差绝对值 0.949860、1.506805 pp。2σ 分别为 2.313254、1.396802 pp，均高于分辨目标 1.136364 pp（四态效应量 3.409091 pp 的三分之一）；相对各自旧差，X 高于、Y 低于。两臂 SE 相加的保守 2σ 上界为 4.263909、3.914871 pp。 | **现有设计分辨率不够；不提交运行申请。** |
| SEL-02 | [0237 同通量曲线](https://github.com/RinoPaw/yuan/blob/bdd837de96925bd3a8394e4df60a1f12fd6ffa38/experiments/sandbox/selectivity-curve-0237/README.md)：固定四态下 `J_overall(c)=3c/34`，`J_sel(a)=3/(27+7/a)`（上确界 `1/9`）。有限非平凡匹配当且仅当 `1<c<34/27`，`a*=7c/(34−27c)`。整体臂占比 `1/2`、选择性臂 `(4+3c)/14`，差 `3(c−1)/14` 严格递增，上确界 `1/18` 仅在 `a*→∞` 的端点极限，那里没有有限生成矩阵。 | **共同净流下的区分限该图、该口径；不外推 S2。** |
| SEL-03 | [0221 固定网格失败档](https://github.com/RinoPaw/yuan/blob/cf2a3233855874f77ccc18ccaf8fb41f7be56456/experiments/sandbox/selectivity-control-0221/README.md)只检 `c∈{1,2,3}`、无非平凡匹配；[0237](https://github.com/RinoPaw/yuan/blob/bdd837de96925bd3a8394e4df60a1f12fd6ffa38/experiments/sandbox/selectivity-curve-0237/README.md)补明连续内点可分。 | **保留三点阴性，修正外推范围。** 不写「判别量失效」或「已证有效」。 |
| SEL-04 | [0111 四态稳态读数](https://github.com/RinoPaw/yuan/blob/adfe867c0bec412239f97c872f1e47aac1fa8013/experiments/sandbox/dual-channel/RESULTS-0111.md#L23-L25)与 [S2 旧档有限窗](https://github.com/RinoPaw/yuan/blob/e8d931eec6c1684e447eaebaaca8a2583f4df8d1/experiments/sandbox/s2-finite-bath/PROTOCOL.md#L6-L10)无可核的时钟换算与载体状态映射。 | **跨口径不可比；只作量级比较。** |

**撤销项：** 带活化占比观测与匹配整体加速对照的判别运行申请。**复活条件：** 须 Rino 在待批区明示；高功效重设计涉及新种子或新窗口，须另行明批。
