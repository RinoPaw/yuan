# 阿原实验总索引

2026-12-29 更新 · [研究路线](ROUTE_LEDGER.md) · [研究地图](RESEARCH_MAP.md) · [来源和版本核对](experiments/archive-20261228/README.md) · [早期批次目录](docs/research/experiment-catalog/README.md)

## 同一个体能否靠学到的本领维持下一次学习？

**在给定制造和试错规则的数字个体上，已经观察到读写件全部更替后的再次学习。** 仍待证明的是它能否自己学会如何维持和交接这些部件。最新的[写入件追踪和封存反例](https://github.com/RinoPaw/yuan/blob/b1b150726dc66f28e73ae7b3ff1aa31059cf3583/experiments/sandbox/writer-lineage-20261229/RESULTS.md)显示，特定写入件在后续学习中确实发挥作用。早些时候封存制造它的原料，库存中的其他材料可以按时替代。下一步分开检验能量与材料的限制。

下表按实验依赖顺序排列。第一列进入完整脚本目录，第二列进入判断和数据。各批的环境、通过定义和分母会变，同一世界的配对轨迹有相关性。数字只在相应批次内比较。全部为开发实验。

| 实验目录和脚本 | 报告 | 判断与边界 |
|---|---|---|
| [学习两次](experiments/sandbox/learn-twice-20261226/) | [结论](experiments/sandbox/learn-twice-20261226/Yuan-Learn-Twice-20261226.md) | 初始 12 个读写件全部退出后，同一个体能用新件再学。复制与试错规则由人提供。 |
| [连续接替](experiments/sandbox/learn-three-20261227/) | [结论](experiments/sandbox/learn-three-20261227/RESULTS.md) | 保留第三次学习的工程构造。撤回双答案环境下必须靠第二次学习才能供养第三次的推断。 |
| [制造件也会到期](experiments/sandbox/finite-maker-20261227/) | [结论](experiments/sandbox/finite-maker-20261227/RESULTS.md) | 制造能力已经丢失时，剩余读写件仍可完成眼前任务。要把当前表现和下一轮制造分开验。 |
| [落空的歧义](experiments/sandbox/feedback-ambiguity-20261227/) | [结论](experiments/sandbox/feedback-ambiguity-20261227/RESULTS.md) | 目标会变时，按上次成功重试在独立缺货下多通过 38/384，在成串缺货下少通过 35/384。 |
| [重试可信度](experiments/sandbox/adaptive-trust-20261227/) | [结论](experiments/sandbox/adaptive-trust-20261227/RESULTS.md) | 主条件中自适应组通过 224/384，原规则 253/384，固定重试 320/384。预定判据未通过。 |
| [选择性学习](experiments/sandbox/selective-learning-20261227/) | [结论](experiments/sandbox/selective-learning-20261227/RESULTS.md) | 有读取费用时，只在落空后查询能改善联合通过率。查询时机由人给定。 |
| [查询是否值得](experiments/sandbox/query-value-20261227/) | [结论](experiments/sandbox/query-value-20261227/RESULTS.md) | 保留扣费立即处理、落空再查的对照。上次查询改变过动作不足以决定下次是否查询。 |
| [无提示供应切换](experiments/sandbox/supply-switch-20261227/) | [结论](experiments/sandbox/supply-switch-20261227/RESULTS.md) | ground 通过 441/768，固定 hybrid 通过 546/768。查询随环境变化不足以证明学会节约成本。 |
| [按局部净收益记账](experiments/sandbox/retry-return-20261227/) | [结论](experiments/sandbox/retry-return-20261227/RESULTS.md) | net 通过 574/1024，hybrid 通过 691/1024。净收益混合了动作收益和交接成本。 |
| [部件交接与记忆成本](experiments/sandbox/memory-handoff-20261227/) | [结论](experiments/sandbox/memory-handoff-20261227/RESULTS.md) | 同批 960 条切换轨迹中，原策略通过 627 条，有退场信号的完整核对通过 736 条，无信号的成功后四分之一抽查通过 700 条。 |
| [写入件接手与原料替代](https://github.com/RinoPaw/yuan/tree/b1b150726dc66f28e73ae7b3ff1aa31059cf3583/experiments/sandbox/writer-lineage-20261229) | [结论](https://github.com/RinoPaw/yuan/blob/b1b150726dc66f28e73ae7b3ff1aa31059cf3583/experiments/sandbox/writer-lineage-20261229/RESULTS.md) | 原生 749/1,024，阻断指定写入件 287/1,024，封存其来源材料 749/1,024。延长观察和封存均为后续开发诊断。[实现待审](https://github.com/RinoPaw/yuan/pull/31)。 |

落空歧义和重试可信度两份报告按原机器汇总补写。其他八份保留原文。[交接修正记录](experiments/sandbox/learn-three-20261227/HANDOFF_FIX.md)和[制造顺序复核](experiments/sandbox/finite-maker-20261227/ORDER_RESULT.md)应与首份结论合读。

### 复现最新一批的第三组实验

从仓库根目录进入指定文件夹，保持相邻目录和文件名。输出目录 rerun 须尚不存在。命令会生成新的开发运行数据，耗时取决于机器。原始逐步轨迹留在来源端。旧版 verify.sh 还会比对原始输出，单独克隆源码无法完成这种逐字节比对。

```sh
cd experiments/sandbox/memory-handoff-20261227
python3 -B receipt.py ../finite-maker-20261227 rerun ../adaptive-trust-20261227 ../query-value-20261227 ../supply-switch-20261227
python3 -B check_receipt.py rerun 2
```

## 前置实验、反例和停止记录

| 实验目录和脚本 | 报告 | 判断与边界 |
|---|---|---|
| [生存游戏](experiments/sandbox/survival-20261221/) | [结论](experiments/sandbox/survival-20261221/%E7%A0%94%E7%A9%B6%E8%BF%9B%E5%BA%A6-20261224-1201-%E6%94%B6%E5%8F%A3.md) | 收口记录保留任务中的学习证据，停止以此主张 R0 闭合。 |
| [C0 接替链](experiments/sandbox/c0-handoff-20261224/) | [结论](experiments/sandbox/c0-handoff-20261224/RESULTS.md) | 找到三条单轮候选，未观察到第二轮。 |
| [互生约束初测](experiments/sandbox/reciprocal-constraints-20261225/) | [结论](experiments/sandbox/reciprocal-constraints-20261225/RESULTS.md) | 零维仪器失败，未启动有限粒子批。 |
| [互生约束 R2](experiments/sandbox/reciprocal-constraints-20261225-r2/) | [结论](experiments/sandbox/reciprocal-constraints-20261225-r2/RESULTS.md) | 预设生产关系下，初始成员退出后仍能相互生产。 |
| [互生约束 R3](experiments/sandbox/reciprocal-constraints-20261225-r3/) | [结论](experiments/sandbox/reciprocal-constraints-20261225-r3/RESULTS.md) | 只留一个成员时，恢复率差异与首次生产有关。 |
| [聚合物复核](experiments/sandbox/reciprocal-polymer-sandbox-20261225-1511/) | [结论](experiments/sandbox/reciprocal-polymer-sandbox-20261225-1511/STOP.md) | 停止，保留守恒检查和冻结预测。 |
| [更新迁移](experiments/sandbox/update-transfer-20261226/) | [结论](experiments/sandbox/update-transfer-20261226/%E7%A0%94%E7%A9%B6%E8%AE%B0%E5%BD%95.md) | 现有简化对照能解释多项改善，停止双系数方向。 |
| [经验匹配](experiments/sandbox/context-match-20261226/) | [结论](experiments/sandbox/context-match-20261226/%E7%A0%94%E7%A9%B6%E8%AE%B0%E5%BD%95.md) | 多路近邻检索未纳入架构。 |
| [主动探查](experiments/sandbox/action-probe-20261226/) | [结论](experiments/sandbox/action-probe-20261226/%E7%A0%94%E7%A9%B6%E8%AE%B0%E5%BD%95.md) | 第一条方向反馈有用，迁移辨识机会不足。 |
| [身体范围](experiments/sandbox/body-scope-20261226/) | [结论](experiments/sandbox/body-scope-20261226/%E7%A0%94%E7%A9%B6%E8%AE%B0%E5%BD%95.md) | 保留可逆握法测试，随动不等于仍可控制。 |
| [修正范围](experiments/sandbox/revision-scope-20261226/) | [结论](experiments/sandbox/revision-scope-20261226/%E7%A0%94%E7%A9%B6%E8%AE%B0%E5%BD%95.md) | 补测平均节省 0.02860，未达预定的 0.05。 |
| [证据范围](experiments/sandbox/evidence-range-20261226/) | [结论](experiments/sandbox/evidence-range-20261226/%E7%A0%94%E7%A9%B6%E8%AE%B0%E5%BD%95.md) | 稳定变化率主组通过成本判据，适用范围限于已校准环境。 |
| [证据时效](experiments/sandbox/evidence-lifetime-20261226/) | [结论](experiments/sandbox/evidence-lifetime-20261226/%E7%A0%94%E7%A9%B6%E8%AE%B0%E5%BD%95.md) | 首轮和追加复核均未达到保留条件。 |

## 连续生产、回读与创新性

按问题查阅工作区记录，原始验证代码在各文档所在目录。

- [同一份记录换人读取](experiments/archive-20261228/workspace/stage/Yuan-Stage2-20261226.md) · [部件对自身的作用](experiments/archive-20261228/workspace/within/Yuan-Within-20261226.md) · [供料退出后的恢复](experiments/archive-20261228/workspace/continuity/Yuan-Recovery-20261226.md)
- [保留下次生产条件](experiments/archive-20261228/workspace/renewal/Yuan-Production-20261226.md) · [搭档退出后的回读](experiments/archive-20261228/workspace/checkpoint/Yuan-Readback-20261226.md)
- [R4 阶段判断](experiments/archive-20261228/workspace/review/Yuan-Decision-20261226.md) · [创新性审查摘记](experiments/archive-20261228/workspace/review/INNOVATION.md) · [R4 原计划](experiments/archive-20261228/workspace/Yuan-R4-Plan-20261226.md)

## 早期实验和独立复核

| 方向 | 入口 |
|---|---|
| 早期模拟、归档与原始编号 | [研究历史](RESEARCH_HISTORY_20261213.md) · [批次清单](docs/research/experiment-catalog/BATCHES.md) · [研究条目](docs/research/experiment-catalog/RESEARCH_ENTRIES.md) · [旧基准](archive/legacy-baselines/BENCHMARK_ARCHIVE.md) |
| 连续生命与具身环境 | [Round 9](experiments/round9/README.md) · [腾讯云差异版](experiments/archive-20261228/tencent/research/ContinuousLifeLab/) · [PC 差异版](experiments/archive-20261228/pc/ContinuousLifeLab-round9/) · [具身实验](embodied/README.md) |
| 基础物理与独立审计 | [R0 实验](experiments/r0/) · [P2 独立分支](experiments/archive-20261228/branches/p2-independent-audit-20261216/) · [P2 本地版本](experiments/archive-20261228/pc/yuan-p2-audit-20261216/) · [L8 压力测试](experiments/archive-20261228/pc/ayuan-pc-l8-20261216/RESULTS.md) |
| 早期算法与多体实验 | [在线学习与压力对照](experiments/archive-20261228/tencent/yuan-research-crossover/RESULTS.md) · [多体分歧和开销](experiments/archive-20261228/pc/yuan-ma/RESULTS.md) |
| 人工化学、积木与动力学 | [实验补丁](experiments/archive-20261228/alchemy-patches/README.md) · [基础研究](experiments/archive-20261228/tencent/yuan-foundations/) · [积木](experiments/archive-20261228/tencent/yuan-blocks/) · [动力学](experiments/archive-20261228/tencent/yuan-dynamics/) |
| 独立验证与模拟器 | [实验包来源](experiments/archive-20261228/sources/library.tsv) · [模拟器](experiments/archive-20261228/lab/) · [研究笔记](experiments/archive-20261228/tencent/yuan-research-notes/) |

## 如何继续归档

每批把运行脚本、验证脚本、实验条件、原定判据、结果与撤回理由放在一起。依赖前批时写明相对路径。结果表注明分母、对照和未通过的条件。原始数据留在运行端，必要时记录其摘要。多个来源存在同名异版时分别留存并登记对应关系。
