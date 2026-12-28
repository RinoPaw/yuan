# R0-A1 实验审查笔记（2026-12-09）

审查范围：GitHub RinoPaw/yuan `experiments/r0/` 全部报告与关键源码，逐份读原文，数字与归档 JSON 数据逐项核对。原始轨迹日志在 PC 上（D:/yuan-experiments/...），不在仓库内，逐字节重放类宣称无法从仓库独立验证，只能核对代码逻辑与归档汇总数据的一致性。

## ① 读了哪些文件

- 顶层：A1_PROTOCOL_DRAFT.md（R1 修订版全文）、A1B_PILOT_DESIGN.md、CONDENSATION_HYPOTHESES_DRAFT.md
- a1a0：RESULTS.md、cot_fixed.mjs、snapshot_opportunities.py、fixed_observed_support.json、snapshot_opportunities.json（fixed_projection.json 未逐项核对，报告结论由枚举代码逻辑+observed 数据支撑）
- a1a1：RESULTS.md、DIAGNOSTICS_20261209.md、FINAL_ADMISSION.md、observer.cpp、local_support.py、spatial_null.py、causal_tracking.py、causal_tracking.json、local_support.json、spatial_null.json、scale_time_class.json、history_audit.json、flux_replay_audit.json（audit_history.py、flux_replay_audit.py、scale_time_class.py 未逐行读，输出 JSON 已核对）
- a1a1/final：RESULTS.md、NULL_REPAIR_RESULTS.md、NULL_REPAIR_PROTOCOL.md、LOCAL_OPPORTUNITY_ADMISSION.md、PARTITION_SENSITIVITY.md、observer.cpp、physical_pilot.cpp、attribution.py、spatial_null_v2.py、fixture_observer.py、native_graph.py、mixing.py、proportional_pool.py、local_opportunity.py（未执行）、attribution.json、graph_results.json、spatial_native.json、spatial_fixtures_compact.json、physical_pilot.json、proportional_pool.json
- a1b_pilot：PREFLIGHT_RESULTS.md、common_support.py、renewal_preflight.py、common_support.json、renewal_preflight.json

## ② 逐轮结论核对

### A1a-0 反应网络审计 — 成立
- 全局 COT 判据过宽：枚举代码逻辑正确（组织=启用组装产物集等于支撑集，含衰变替代）；RNG 化学表转录已修正为与 C++ 交错 Fisher-Yates 一致（与 observer.cpp 中 Chem 构造器逐行比对无误）。64 个历史检查点全部含 16 种二聚体，fixed_observed_support.json 核对无误。结论保守、正确：形式化组织恒真，区分不了个体。
- Batch48 新构象机会：snapshot_opportunities.py 的通道映射与复合/共轭规则与动力学源码一致；表格数字（848/240、891/338、867/171、883/200 及平均类型数）与 JSON 逐项吻合。报告明确区分"机会≠事件≠功能新颖"，无过度宣称。

### A1a-1 局部组织识别 — 成立（归属依赖已标注）
- 观察器被动性：observer.cpp 溯源栈不增加 RNG 调用、不改动力学，代码层面成立；逐字节一致宣称依赖 PC 原始日志，仓库内不可复核，但 flux_replay_audit.json 与 history_audit.json 汇总数字自洽（事件总数 63,974、贡献总数 29,587 均吻合）。
- 尺度效应表（8×8 最大互惠计数 8–18、0/8 过 20 门槛；16×16 6/8；32×32 8/8）与 local_support.json 逐项吻合；空间标签置乱零模型 p 值（2/8 为 .025、其余 .1–.75）与 spatial_null.json 吻合，报告明确未做多重校正、不作确认证据。
- 诊断扩展：距离均值 1.617、95 分位 3.61、时滞中位数 78.2 轮、粒度×时长表、随动窗口 3 改善/3 平/2 退化、弱连通分量 450–493 与最大链 8–10，均与归档 JSON 吻合。DAG/SCC 纠正正确。

### A1a-final 归属与零模型 — 成立，局限披露基本完整
- LIFO/FIFO 同供体 35.9%（10,623/29,587）、同物种 52.4%、事件 348,017、文件一致 80/80，attribution.json 核对无误；attribution.py 离线重放逻辑正确（LIFO 精确复现 flux 日志有断言）。
- 首轮合成样本 200/200、0/200 与 graph_results.json 吻合；但正样本乘子 12、L=16，属强效应，报告已披露生成器族局限。
- 原生网络模块度 0.80–0.82、增益约 −0.05 个百分点、16/16 未过 10% 混合门槛，数据吻合；报告拒绝据此宣称组织不存在，正确。
- 零模型修复（空间条件最大熵）：16/16 过数值审计、增益 LIFO −0.404/FIFO −0.317 个百分点、名义 p≤.05 为 0/8，spatial_native.json 核对无误。困难合成样本检出率 1/8/49/50（乘子 1/2/4/12）与 spatial_fixtures_compact.json 吻合。
- 比例池归属守恒误差 8.9e-15、期望内部占比 0.7267，数据吻合。
- 物理对照 arm4：出生 +20.44%、活化 +47.52%、占有 +15.40%、能量输入 +19.44%、储存 +11.20%，physical_pilot.json 逐项吻合；0/8 对满足 ±10% 匹配，报告判定不可比，正确。physical_pilot.cpp 确认 arm 仅在 512 轮后启用、RNG 流不变。

### A1b 预实验 — 成立
- 共同支持：每世界可匹配事件对 3–4、活化事件 1,306–1,514、后续 64 轮匹配成功 0/8，common_support.json 与 renewal_preflight.json 核对无误。不启动抑制实验的决定正确。
- 周转/角色接替：256 轮初始存续 11.99%、原生角色接替 51.57% vs 随机 47.28%（+4.30 个百分点），数据吻合；报告标注探索性、无预设检验、通量未匹配。

## ③ 方法学问题清单

GPT 自述局限总体完整（归属依赖、零模型非精确置换、合成样本生成器族、通量未匹配、开发集复用、阈值未冻结）。以下为报告未充分展开的问题：

1. **三层网络等权稀释**：组装者层（距离恒为 1）与构象伙伴层（距离恒为 2）的边由几何决定，内部占比主要反映分区空间紧凑度；真正携带依赖信息的是溯源层。等权平均稀释了溯源层信号，阴性结果的功效被低估。应分层报告增益，或以溯源层为主要终点。
2. **零模型独立抽样破坏目标端相关**：spatial_null_v2 对每条边独立抽目标，入度仅期望匹配（实现 TV 0.20–0.26 很大），且同一受体多边聚集等相关结构被打散。内部占比的零分布方差可能失真，名义 p 值不可靠——报告已说非精确置换，但未量化这一失真方向。
3. **困难合成样本的标签是空间散布的**：fixture 中组织标签随机散布全场，测的是"标签凝结"而非"空间组织"。原生问题恰恰是空间局部组织，两者灵敏度不可直接迁移；强度 2 检出 16% 不能换算成原生效应的检测上限。
4. **角色接替比较的区域选择偏倚**：候选模块由原生轨迹的发现期分区选出，arm4 在同一区域评估。区域选择本身偏向原生连续性，+4.30 个百分点可能部分来自选择而非动力学。报告未提此点。
5. **共同支持模块的选择效应**：模块按 384–512 轮匹配对数最大选出，后续窗口归零含回归均值成分；设计不可辨识的结论仍成立，但"机会稀缺"的程度被选择放大。
6. **分区同一性未验证**：发现期分区固定用于延续期评分，但模块成员在周转中的连续性（同一性原则）未测；LIFO/FIFO 分区 ARI 仅约 0.57，模块身份对归属约定敏感。报告在 PARTITION_SENSITIVITY 中披露了 ARI，但未将其与"候选组织"宣称的强度挂钩。
7. **同一批 8 个历史世界全程复用**：所有轮次都是开发集，任何"迹象"（如角色接替 +4.3pp、置乱 2/8 显著）都不能累积为证据。GPT 每轮都标注了 development-only，纪律无问题，但读者容易把多轮一致叙事误读为独立复现。
8. **原始数据不在仓库**：逐字节重放、80/80 文件一致等关键宣称只能信任 PC 日志。建议将事件日志与检查点的哈希清单入仓，至少可核对存在性与一致性。

## ④ 总评

**GPT 报告可信度：高。** 全部头条数字与归档数据逐项吻合；阴性结果如实报告（判据过宽、零模型失效、通量匹配失败、共同支持缺失均主动披露并停止推进）；阈值未事后下调；开发集与确认集严格分离；正式种子未消耗。没有发现过度宣称。

**当前证据真正支持的：**
- 全局 COT 判据在此基底上无区分力（形式化组织恒真）。
- 物质贡献作用高度局域（平均跨度约 1.6 格），但双向互惠只在全世界尺度显著，8×8 局部尺度 0/8 达预设门槛。
- 在站点投影+空间条件零模型下，未检测到超出零模型的依赖集中（增益为负）；观察器对弱效应（乘子 2）灵敏度仅约 16%，故只能排除强凝结，不能排除微弱萌芽。
- 原生功能映射不是高生产通量的必要条件（随机化后通量反而上升）；通量不是组织功能的度量。
- 原定内外干预设计缺乏共同反应机会，不可辨识；物质周转显著（256 轮初始组分存续约 12%），角色接替有原生占优的探索性线索（+4.3pp，未匹配、未检验、含选择偏倚）。

**不支持的：**
- 不能宣称组织不存在（灵敏度与零模型局限）。
- 不能宣称需要凝结物理（因果干预尚未成功执行，失败机制未定位）。
- 不能宣称角色接替证明功能维持（标签是结构能力、通量未匹配、区域选择偏倚）。
- 不能把多轮开发集结果当作独立复现证据。

**下一步建议与证据相称性：** 干预重设计（剂量-反应消融、组织级终点）与凝结机制提案并行起草，均与证据相称；CONDENSATION_HYPOTHESES_DRAFT 的条件式写法（先诊断失败机制、区分聚集与功能依赖、需用户批准）符合 R0。优先级上应先补分层增益报告与角色接替的通量匹配+区域选择校正，这两项便宜且能收紧现有结论，再决定是否动物理。
