# 阿原路线总表

2026-12-18 · 当前优先级和重启条件统一在本页维护。[怎样判断证据](RESEARCH_MAP.md) · [分工与止损](WORKSPACE.md)

**创始材料退场后，内部产生的后继能否接手下一轮生产？** 先复现可观察的功能，再做撤除。工程参照分别检验自指与自维持。R0 的三项联合判据仍待验证。

## 正在推进

| 路线 | 已有证据与缺口 | 下一步如何取舍 |
| --- | --- | --- |
| **主线 · [#20](https://github.com/RinoPaw/yuan/issues/20) 自指参照** | [Stringmol 2017](experiments/sandbox/reverse-3to2/README.md) 的[源码和补件](docs/research/META-REFLECT-20261218-0352.md)已锁定版本和校验值。初始 C0/E0/G0 各 50，游离 P0 为 0，已撤销初始移除 P 的方案。尚未复现。 | 先核 2.1a 配置、矩阵和执行入口，在预定预算内试跑原版。能追到新表达器 E 读取记录、生成复制器 C，以及新 C 复制的记录被后继读取，且具备等量对照，才比较创始 E 撤除与对照。缺实例记录就标明缺口，不能按总数推定接替。 |
| **自维持参照 · [代谢模型](experiments/r0/mr_reference_2010/RESULTS.md)** | 移除特定催化物后可恢复。八次各切断一条非降解反应，内部浓度均趋零。[有限粒子试验](experiments/r0/mr_stochastic_20261211/RESULTS.md)中末态活跃比例随规模和初态而变。 | 复用“移除现存物”和“切断生产”的区别。与[另一项网络切断试验](docs/research/network-dependent-persistence-20261211/REPORT.md)分开解释。预设网络不能证明起源。 |
| **并行 · [#19](https://github.com/RinoPaw/yuan/issues/19) 原型与尺度** | [S1、S2](experiments/sandbox/README.md) 已有设计，未取得运行结论。 | S1 先核正逆率和守恒，区分加速与净生产。S2 先核两种构型能否自行组装，再看材料更替后能否持续互促。两者首轮均含 8×8 与 32×32、边界与分布式供给。 |

**待决事项**　[外层规则搜索](experiments/sandbox/SCALE-SEARCH-20261218-0345.md)仅交审，未获 Rino 批准不运行，禁用 R0 性质及其代理作奖励。S3 仅在 2026-12-31 18:00（北京时间）前提交纸面守恒判断。是否实现另行决定。

## 旧路线与重启条件

| 路线 | 停在哪里 | 何时再看 |
| --- | --- | --- |
| [C0 构造](docs/research/c0-constructive-closure-20261210/REPORT.md)与[尺度](experiments/r0/c0_context/RESULTS.md) | 已有 32、64 两种边长。静态可构造，动态接替仍待证。 | 有新预测，能追踪同一历史中的产生和后续使用。 |
| [C0 人工植入](experiments/r0/c0_seeded_motif/EXECUTION.md) | 12 月 10 日在 32×32 完成 24 次开发运行，事件级独立核查受阻。 | 有获准的独立证据可比较植入、打乱和分散三组。C0、C1、C2-X 仍待独立核验。 |
| [V2 尺度与长窗](docs/research/m4-v2-scale-access-20261211/REPORT.md) | 8、16 两种边长，长窗仍有漂移，供给与尺度纠缠。 | 用 #19 的尺度与供给交叉对照，另核物理时间和输运。 |
| [V3.2](experiments/r0/v32_p3/RESULTS.md) 与 [L-hidden A / E4](https://github.com/RinoPaw/yuan/issues/18) | V3.2 限定 P2 开发验证通过，P3 未显示稳定优势。A 可增加可用位点、阻断逆反应，未证生产闭合。#18 已结。 | 暂停回扫旧轨迹。出现连续生产和使用记录、合法对照及不同预测时另立项。 |

[整体 P2 仍为 HOLD](experiments/r0/p1_capacity_p2/acceptance_20261216/P2_SIGNOFF_MATRIX.md)，G1/G2 未启动，尚未达到 P6。32 个正式种子冻结。已批准的探索可独立推进。
