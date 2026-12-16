# 给 Leo 的技术核对清单｜A/EQ 与 CAL 各查一次

公开归档版，仅列技术索取与核验字段；私有路径、原消息和号表只在获准渠道对接。草稿，尚未发出。只查已有记录，不启动计算，不补签历史，不重传三只已核包。先记回复截止 UTC。能确认保管人就核证，不能就填未查/未知；不要扩大到整台电脑或无关会话。

| 执行人／来源 | A/EQ：只查缺的同作业绑定 | CAL：只查缺的事前链 |
|---|---|---|
| **Leo 本地可查** | 仅当已有原 Linux 作业导出位置时，核原任务日志、版本快照和读取记录；若只有 Windows 项目代码或同名字节，不作为原作业证据。原件须一支同一 run ID 的向量、摘要、补表，保留后端/构建/参数及四表输入 SHA，尤其是补表实际读取的 NPY SHA。 | 从私包 `calibration/SEED_SCAN.md` 指明的两处既有工作树线索，查**当时已存**扫描原输出和本地确认原件。原文本扫描排除 ZIP 等，Git 查重仅覆盖可用 refs 与指定路径。请在私有回执记清单所列的 24 个旧开发号、被覆盖的协议/清单/raw、缺档/例外、确认人及其 UTC；另查同一冻结清单、上游核对与首次提议是否都有时间原件。今天补扫只算今天。 |
| **Rino 需要给** | 若手上有原 ZIP 生成消息或原保管人/历史作业定位，只给该段来源或授权可读的原件，不必交整个对话或转发已在手 ZIP。 | 若手上有当时批准/确切分配或真实事前回执，仅给原消息和时间；不要求现在补签过去的 24 号。Leo 的本地确认不能由 Rino 一般性批准推定。 |
| **旧 GPT 追索线索** | 沿交接前库中原 ZIP 名与 2026-12-15 23:39:32 UTC 的入库约时，定位同一 Linux 参考作业的原保存目录。现存 LU 向量对初始日志 27/27；旧 CG 的原向量 SHA 未知，旧 grid_L1 来源也未定。只找旧材料，不要求重跑或用相似值代替。 | 沿 `P2-CAL_v04_reference_raw.zip` 的 01:04:09 UTC 入库与 `launch.log` 约 01:02:58 UTC 起跑线索，找原作业的实际可执行件/依赖、RNG 与输入 SHA、事前冻结及发起记录。早版脚本按下列历史 SHA 查；单缺早版不使末版失效。旧对话与操作身份未确认，不新开 Work/Codex。 |
| **阿梭云端已核，不重查** | 原 ZIP、LU 派生包与下表成员字节已核。初始日志实为 1259 B；同包 CG 摘要/重试日志不补旧补表绑定。未查原运行机或外部目录。 | 原 ZIP、查重声明、清单、启动日志与末版脚本已核。清单有 `approval/seed_scan/utc_frozen_before_random/files_sha256`，包内顺序支持先冻后跑；没有本地确认原件或实际可执行成品 SHA。参考复跑、库入库时间和 Git 归档不代旧前置。 |

## 完整指纹（SHA-256，只用于对照）

- A/EQ 原 ZIP `P2-2_L2_reference_raw.zip`：`f54941f7e84a7168190b9e7fbb9b4616ca3d7e9c89e5e35ee8d31ca8e75ced19`
- `0.eq.npy`：`e793561db5fa37560d0382d3afa494cfdeedbbc01fa5dc85f8b2cc3bce9a9c02`；`solve0.log`：`e011df592f0568b36ce92d2c8dc8d4a4114cc62aa6f5e7c8ccb8a9eee2b4a224`
- `solve0_retry.log`：`ff5c072a22d6ac50ada7e34209d607547f49df50956bb98c08f04e47ec60c416`；`0.result.json`：`af7481438d9a51bfa67b2f39d8720089ad2c1f3d11b89f5731e8b85a37db014e`；`0.supplement.json`：`ca933cc694e60efcbe90f7af6f7d8d47f0f90d7c808c672b43112c095624ed2d`
- `0.states`：`5e627299190db6ea38185790b4e81496be9746fbea8a2cfa48c15c91dc8e0d97`；`0.events`：`ed1ed9a1ac11843a64246e1fdca0beb5e9d2a7271773d543b6807300b015c8d9`；`0.macro`：`e80144dfb8fb96086e923b639b8ac9503137f15c713bfcd5b942d6c6f8a755f5`；`0.projection`：`8efe34002a61eb4fe3cd27431b32d8d7e4769441401b1de653c855ab10a7fd7a`
- LU 派生 ZIP `A_EQ_LU_candidate_20261216.zip`：`cbb84088876c6734b2e90465e1ed1b17ff725ac9e11604d61128e5958ea059ba`
- CAL 原 ZIP `P2-CAL_v04_reference_raw.zip`：`92f649d522c1085c76ec3f3090df7881be8170dd3d770a1f59fecc40b504191f`
- `calibration/SEED_SCAN.md`：`af9f4fcf4d241fa493f7b85acefd6362ffcf0c4719514b50ed2ea4eed7023703`；`calibration/RUN_MANIFEST.json`：`d0276a912ed9c08a1275aa33929bd489ace6f5d28198d7beb2c217b2d335df24`
- `calibration/launch.log`：`721e0cb6d9763395f8efb943ff92016397b7cc6f3678ce435e0091a65530e7f9`；`calibration/launch_after_spectrum.sh`：`470142e6d0119551555f1d6083e392ddd8d3730662a6ecd0f32e966cc6d76029`
- `calibration/run_cal.sh` 末版：`057787b5b90c59285a7eced21ac733130248be6f0d92cb61be958f6cd0bd69d3`；**历史早版（待找）**：`2963c1950248241952701c6eca4e671d498ba7804505aac19d763d0744d83509`

**请回一张表。** 逐项填「对象/批次｜本人角色和可核来源｜实查范围、日期及排除项｜原件 SHA 及生成/冻结/执行 UTC｜答复 UTC｜余缺」。状态选：找到待独核（可附受控只读链接）、**查无（仅已查范围）**、**未查（未覆盖）**、无权限、不提供或未知。复核人可记录其文件对应，但事前验收/规则/执行仍分票。截止仍缺即停止追索；只收新原件，不用晚回填或重新生成补旧时间。

**不变的触发线。** 若合规的 A/EQ 同支仍缺且确实阻塞父门，A、B 和适用静态前置齐后才另请一次确定性 R1，无种子。若严格父序仍需 CAL、当时查重/确认/冻结及上游或实读身份仍无法证成，待 A、C 获批并在谱资格、留样间隔、停止规则、构建输入与查重后的新 24 号都冻结后，才另请 R2。早版单缺不自动触发；不默认 125k、不复用留样。旧 FAIL/PASS-COND、阴性和正式 32 保留。R1–R4 仍空，P2 HOLD，不启 G1/G2。

据 [来源与指纹](https://github.com/RinoPaw/yuan/blob/ec8a5665dc6d50075a1e7146dbfa0c1585472056/experiments/r0/p1_capacity_p2/p2_custody_and_runtime_20261216/SOURCES.md)、[只读核件](https://github.com/RinoPaw/yuan/blob/ec8a5665dc6d50075a1e7146dbfa0c1585472056/experiments/r0/p1_capacity_p2/p2_custody_and_runtime_20261216/CLOUD_CUSTODY.md) 和 [CAL §4](https://github.com/RinoPaw/yuan/blob/ec8a5665dc6d50075a1e7146dbfa0c1585472056/experiments/r0/p1_capacity_p2/calibration_v04/PROTOCOL.md#L9-L16)。本轮未发消息、未复跑、未查本机。
