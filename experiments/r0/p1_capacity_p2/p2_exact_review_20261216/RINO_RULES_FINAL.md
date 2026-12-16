# P2 决策单｜HOLD，四张执行票留空

**建议 Rino 逐项审 A、B、C、D，分别选批准或暂缓。** 只批中栏规则，未明示即待批。Leo 另核技术事实，逐门签收；E 沿用父 §12 统一 raw.zip、清单、回读及失败缺件表，无分包例外。

| 票号 | 规则提案原文；R1–R4 仅列未来另批范围 | 批准边界；暂缓后果 |
|---|---|---|
| A / 入口 | 新批先查协议、清单、raw 和全部历史开发号，隔离正式 32。事前冻结完整清单、协议版本、输入 SHA-256、构建、RNG、命令、预算、输出契约；实际输出散列事后封存。缺件、冲突未解即停。 | 不开跑，不倒填旧冻结时间。缓：新入口关闭。 |
| B / 取证 | 新 A/L2/EQ 主解唯一指定稀疏直接 LU，按[细则](https://github.com/RinoPaw/yuan/blob/f586c20ec03ffcf0f43d306da477bcdfda7eea81/experiments/r0/p1_capacity_p2/p2_followup_20261216/RULES_CANDIDATE.md#L5-L16)先锁锚、SuperLU 和参数。理论微观 Gibbs、物理、投影和门槛不变。27 项及补表绑定同一只读向量 SHA、plan SHA、唯一 run_id。 | 不批 R1；禁同名替换、CG 择优及追认旧混用。缓：LU 仅候选。 |
| C / 校准 | 旧 50k FAIL、125k PASS-COND、理想 L2 EQ 谱证书分列复核。查 CAL §4 事前全域查重、固定清单及 Leo 本地确认原件。 | 不批 R2，不补签父顺序。缓：保留原判级及程序缺口。 |
| D / 工程 | 保留在线断言和检查点。新 E4 逐接受记原键、时序、方向、版本、分段哈希，独立回放。工程 §1 仅分离统计校准，无豁免先核 EQ/DRIVE；计父 §13 正收须先签完整 P2-2 再审 R3。 | 不批 R3/R4，不认证拒绝随机数，不追认事后前置。缓：旧 v2 仅回归。 |
| R1 / 空 | A、B 和静态前置核准后，另批一次独立 A/L2/EQ 确定性 LU，留向量、27 项及补表。 | 无抽样。缓：无新配对证据。 |
| R2 / 空 | 仅父顺序要求且事前原件补不齐时，先冻谱资格、间隔选择、停止规则、全域查重及 24 个新开发号，再另批一次 CAL 开发批。 | 不复用留样，不默认 125k。缓：仍为条件结论。 |
| R3 / 空 | A、D、两套 L2、原生 1B 及适用前置签齐后，另批复用 2026121673–2026121678，六对开关共 120 万提议；物理与接受流逐对字节一致，六次独立回放，签收后停。 | 不排程 R4。缓：无新 E3 正收证据。 |
| R4 / 空 | 新 E3 签收 SHA 入档后、E4 排程前，同构建另批复用 2026121625–2026121672，48 条 OFF 各 100 万。六格各 k=0 先行，含 E3 首波 720 万、全量 4,920 万；硬错即停，缺件或超预算停审。首波全核签齐且事前已批全量才续余 42 条。 | 不预签。仅批首波到点停，禁事后转正。缓：E4 不正收。 |

**五版对账至 f586c20。** [d4ee7fd](https://github.com/RinoPaw/yuan/blob/d4ee7fd5f84a65769433785f60cac559e0590182/experiments/r0/p1_capacity_p2/p2_decision_20261216/RINO_ONE_PAGE_DECISION.md#L13-L20) 定票号，[9bc6e44](https://github.com/RinoPaw/yuan/blob/9bc6e44e70b019f967411cdbc83444fb1ed97df2/experiments/r0/p1_capacity_p2/p2_review_20261216/P2_PENDING.md#L25-L32) 分波不减量，[af934f3](https://github.com/RinoPaw/yuan/blob/af934f3a024dc82df29a00397508509234c777cd/experiments/r0/p1_capacity_p2/p2_decision_audit_20261216/RULES_ONE_PAGE.md#L14) 列四空票，[8ec2b6a](https://github.com/RinoPaw/yuan/blob/8ec2b6a2728443fd768f0566b97c5e742047b38e/experiments/r0/p1_capacity_p2/p2_bias_independence_20261216/RULES_APPROVAL_ONE_PAGE.md#L11-L14) 的“仅准”指未来范围，[347b127](https://github.com/RinoPaw/yuan/blob/347b1272b5790c4e025b2de1aa4a5470b68a852b/experiments/r0/p1_capacity_p2/p2_evidence_route_20261216/RINO_FINAL_ONE_PAGE.md#L11-L14) 与 [f586c20](https://github.com/RinoPaw/yuan/blob/f586c20ec03ffcf0f43d306da477bcdfda7eea81/experiments/r0/p1_capacity_p2/p2_first_hit_usage_20261216/RINO_FIVE_VERSION_ONE_PAGE.md#L11-L14) 逐行仍空。[增量](https://github.com/RinoPaw/yuan/compare/d4ee7fd5f84a65769433785f60cac559e0590182...f586c20ec03ffcf0f43d306da477bcdfda7eea81)仅增 6 份清单，清单内 49/49 散列相符，未见逐票批准人、版本、SHA、范围和 UTC 回执；工程另需批次、复用号和上游回执。

**须先裁定复用。** [父 §10](https://github.com/RinoPaw/yuan/blob/f586c20ec03ffcf0f43d306da477bcdfda7eea81/experiments/r0/p1_capacity_p2/PROTOCOL.md#L1499-L1527) 要排除已用号，[工程 §2](https://github.com/RinoPaw/yuan/blob/f586c20ec03ffcf0f43d306da477bcdfda7eea81/experiments/r0/p1_capacity_p2/engineering_v01/PROTOCOL.md#L7-L8) 定原号。原号复验须明批适用范围，否则停。旧批准不转授，复验不增独立样本。旧 LU 27/27 仅对初始日志，grid_L1 失配来源未证，FLAG 按原门处理。旧 E4 区间不补全流，不倒判失败。C 不含槽 5 偏差或校准预算。保留阴性，正式 32 冻结，不启 G1/G2。
