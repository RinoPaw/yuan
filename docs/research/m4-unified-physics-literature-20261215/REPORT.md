# M4 底层物理与统一性审查：首批机制文献 · 2026-12-15

## 范围

依据 [R0](../../../foundations/R0_CHARTER.md)、[V3.2 完整接替历程](../../../experiments/r0/v32_predecessor_sequence/RESULTS.md) 及 [研究地图](../../../RESEARCH_MAP.md)。目标是比较几何/化学就绪、反应竞争、时间尺度分离、动态反应拓扑和 A1/B/C 的共同物理基础。现有 V3.2 保留为基线。本轮仅检索与审查，未运行实验、引入新物理、使用正式种子或修改纲领。之前明确拒绝的操作不重试。

去重依据 GitHub 文献表 blob d37c6c1bc284017ae6d99131276ee49608df6bc6，263 条。以下13条在该快照中未命中 DOI、题名及可获得的 PMID/PMCID/arXiv ID；仍须在腾讯云权威目录重新核对（未获取目录锁，未更新 canonical manifest，未下载或验证全文PDF）。#47 已存在（2006 图反身人工化学，LOCATE）；#48 图重写人工化学、#206 Astumian 2019、#41 Keim 2019、#253 Kolchinsky/Wolpert 2018 等复用；Borsley 等 2022 DOI 10.1038/s41557-022-00970-9 见既有 driven-topology 报告，不计为新方向。对新候选仅作证据定位和初步阅读，摘要/正文片段不冒称全文机制级精读。

## 高优先级六篇

| DOI / primary source | Evidence inspected | Mechanism and limitation |
|---|---|---|
| [Schnitter et al. 2022, Memory, switches, and an OR-port through bistability in chemically fueled crystals](https://doi.org/10.1038/s41467-022-30424-2), [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC9122941/) | Abstract; Results Fig.1,2,5 and discussion excerpts | Fuel activation produces transient anhydride; nucleation threshold and crystallization protect material against hydrolysis, reinforcing active state. At 0.4 min^-1 volume exchange, common inflow conditions yield distinct 13.0 vs 29.4 mM product steady states after different initialization; transient unprotected half-life ~35 s. Phase/kinetic feedback with sustained feed; externally designed switches, pumps and readout; no endogenous reader or closure. Turnover of reactor volume not direct proof every original crystal constituent replaced. |
| [Danos, Harmer, Honorato-Zimmer 2015, Thermodynamic graph-rewriting](https://doi.org/10.2168/LMCS-11(2:13)2015), [arXiv](https://arxiv.org/abs/1503.06022) | Journal record and abstract | Finite reversible generating rules plus energy patterns; rule refinement assigns compatible CTMC rates. Provides principled equilibrium construction rather than ad hoc reaction lookup. Open-system affinities, conservation, finite-size/mixing and actual dynamically generated constraints require further work. |
| [Rules, hypergraphs, and probabilities (2025)](https://doi.org/10.1371/journal.pcsy.0000022) | Abstract and body excerpts, Fig.1 discussion | Three levels: graph grammar, generated stoichiometric hypergraph, stochastic state transitions. One finite rule set can generate many reaction instances; rule application creates/destroys patterns relevant to later rules. Distinguish endogenous change in available reaction graph from changing universal rule syntax. No demonstration of R0. |
| [Despons 2025, Nonequilibrium properties of autocatalytic networks](https://doi.org/10.1103/PhysRevE.111.014414), [PubMed](https://pubmed.ncbi.nlm.nih.gov/39972732/) | Abstract | Stoichiometric productive-mode decomposition separates net autocatalyst production from other cycling fluxes; requires external species for productive modes. Relevant to production vs gross turnover. No demonstration of emergent constraint roles; assumptions require reading before transfer to a graph chemistry. |
| [Zhao, Hartich, Godec 2024, Emergence of Memory in Equilibrium versus Nonequilibrium Systems](https://doi.org/10.1103/PhysRevLett.132.147101) | Journal abstract | In their minimal stationary projected dynamics, strong memory occurs at overlapping time scales in reversible case, separated time scales in driven case. Hidden-state memory is not semantic interpretation; time-scale separation is not shown to be universally endogenous. |
| [Himeoka et al. 2024, Roles of network topology in the relaxation dynamics of simple chemical reaction network models](https://doi.org/10.1038/s41598-024-73104-5), [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC11437184/) | Abstract and body/method excerpts | Different network structures can have very slow transient relaxation, including long plateaux. Rates and degradation scale specified; do not infer that every slow mode is dissipatively generated or useful. Relevant passive/metastability null for topology memory. |

## 补充七篇

| DOI / primary source | Inspected | Transfer question |
|---|---|---|
| [Hartich & Godec 2021, Emergent Memory and Kinetic Hysteresis in Strongly Driven Networks](https://doi.org/10.1103/PhysRevX.11.041047) | Abstract and author popular summary | Dissipation-preserving coarse graining, transition-path duration and memory; avoid falsely interpreting projected trajectories as Markov or blindly applying microscopic LDB to them. |
| [Flamm, Merkle, Stadler 2025, Computation in chemical graph rewriting networks](https://doi.org/10.1088/2632-072X/adb7b1) | Abstract and indexed conclusion excerpt | Graph rewriting and computational expressiveness; strong completeness of supplemented chemical programs posed as a question. External control structures are not endogenous interpreters. |
| [van der Helm, de Beun, Eelkema 2021, On the use of catalysis to bias reaction pathways in out-of-equilibrium systems](https://doi.org/10.1039/D0SC06406H) | Abstract/indexed introduction | Catalysts redistribute driven pathway flux; compare full productive cycles, not only one edge. Catalysts introduced by design. |
| [Chemical engines: driving systems away from equilibrium through catalyst reaction cycles (2021)](https://doi.org/10.1038/s41565-021-00975-4) | Abstract | Coupled cycles and positive/negative catalysis; distinguish kinetic asymmetry across pathways from violating reverse-channel symmetry. Perspective, not native validation. |
| [Blokhuis et al. 2020, Universal motifs and the diversity of autocatalytic systems](https://doi.org/10.1073/pnas.2013527117), [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC7568248/) | Abstract/significance | Stoichiometric autocatalytic cores and five structural categories; needed for feasibility/production analysis, not sufficient for realized dynamics or autonomy. |
| [Baltussen et al. 2024, Chemical reservoir computation in a self-organizing reaction network](https://doi.org/10.1038/s41586-024-07567-x) | Abstract | Formose chemistry supports nonlinear classification and forecasting with experimental readout; distinguish information-processing capacity from internally produced interpretation and function. |
| [Darwinian properties and their trade-offs in autocatalytic RNA reaction networks (2021)](https://doi.org/10.1038/s41467-021-21000-1) | Abstract | Experimental network topology relates growth, variation, and compositional persistence; examine trade-offs rather than assuming connectivity improves all goals. Prescribed RNA chemistry/assays, not open-ended evolution proof. |

Existing #47 [A graph-based reflexive artificial chemistry](https://doi.org/10.1016/j.biosystems.2005.12.008) confirmed from abstract: graph structure can participate in reflexive construction. A useful counterpoint to fixed-template V3.2, but seemingly open-ended graph diversity does not establish open-ended functional innovation. Existing status unchanged.

## 审查问题与可证伪桥接（非实验协议）

1. 先分解反应机会与竞争：给定状态合法性 I_r、通道尝试率 a_r、接受概率 p_r，累计倾向积分为 sum_t I_r(x_t)a_r(x_t)p_r(x_t)。V3.2 的 5.48–6.27% 化学就绪及约14倍同条件被动倾向分别涉及 I_r 暴露和竞争速率；前者会随新动力学改变，不外推为删除被动成键后的常数。即使降低被动速率有帮助也不能证明组织。
2. 优先精读 Danos 与 Rules/hypergraphs：将固定的物理生成规则、状态中出现的可匹配模式、实际可用反应网络分别定义。有限基础规则生成可变拓扑并不要求修改元规则，更不保证开放改写。设计候选须说明节点/边/资源的物理语义、守恒、逆反应、能量/功、匹配计数及提议对称性；不得用角色标记或目标函数代替机制。
3. 精读 Schnitter 与 Himeoka：比较集体慢过程、普通慢弛豫和外设速率差。预先匹配单体速率、材料库存和边界通量，测结构寿命与真实载体周转；做燃料撤除/恢复与局部结构干预，不能把预设双稳态本身计为自维持。再用 Zhao/Hartich 检验隐藏态和粗粒化解释。任何被动参照声明必须限制其模型类、可见观测、干预和独立数据；不要求证明不存在任何有限数据统计等价模型。
4. 以 Despons/Blokhuis 分析净生产与耗散环；以 Baltussen、既有 #253 和反身图化学提出 B/C 的辅助反例与候选载体。检测历史依赖在相同当前环境/匹配资源下是否改变内生功能，并检验解释组织的生产、干预和改写。研究并行推进不等于三判据分开验收。无实际模型、精度或新阈值批准。

## 实际检索记录

Provider: public web search (fast/slow). Search date 2026-12-15. Queries:
- chemical reaction networks emergent catalytic topology fuel driven self assembly kinetic asymmetry chemically fueled catalysis dynamic covalent networks review
- collective memory emergent timescale separation driven chemical reaction networks molecular turnover nonequilibrium memory
- artificial chemistry dynamic reaction rules graph rewriting endogenous catalysts open ended evolution autopoiesis
- Zhao Hartich Godec Emergence of Memory in Equilibrium versus Nonequilibrium Systems arxiv
- thermodynamically consistent graph rewriting rule based chemical reaction networks thermodynamics Danos reversible
- chemical reaction network topology emerges autocatalytic compositional heredity dynamic networks memory turnover experimental 2024 2025
- "Memory, switches, and an OR-port" crystals authors PMC mechanism dissolution activation deactivation
- "Roles of network topology in the relaxation dynamics" Himeoka slow relaxation topology conclusions
- "Thermodynamic graph-rewriting" Danos Harmer Honorato Zimmer 2015 DOI journal
- "Emergent memory and kinetic hysteresis in strongly driven networks" Hartich Godec
- "Nonequilibrium properties of autocatalytic networks" productive modes authors DOI
- "Memory, switches, and an OR-port through bistability in chemically fueled crystals" author
- "A graph-based reflexive artificial chemistry" 16733079 author
- "Rules, hypergraphs, and probabilities" author 0000022

Direct open of Nature Communications crystal article and RSC 2021 returned access errors; indexed primary text and PMC crystal body excerpts used instead. PubMed direct page returned only disclosure link for Zhao; APS abstract verified. No full forward/backward citation graph or full-paper reproduction. Other retrieved papers not included in these 13 require additional relevance/dedup review. No new canonical acquisition entries or PDF verification; independent reviewer not available in this turn.
