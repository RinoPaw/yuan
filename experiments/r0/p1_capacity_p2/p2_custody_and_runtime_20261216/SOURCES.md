# P2-2｜谁保存原件，谁能补证

**已找到两个原 ZIP 的现存保管处；未找到最初操作者或缺件保管人的原始回执。** 项目私有交接库保存原 ZIP，阿梭已在获准云端副本只读核字节。Library 标记两包为模型生成：A/EQ 2026-12-15 23:39:32 UTC，CAL 2026-12-16 01:04:09 UTC，均早于 01:07:39 UTC 的 Leo→阿梭交接。LU 派生包是 02:47:48 UTC 的后续工件。[11894c1](https://github.com/RinoPaw/yuan/commit/11894c1976319893e29c1125435cc9e2dc0e272d) 记的是在云端对交接参考结果的复跑和归档；Git 的 RinoPaw 作者也不能归因原作业。**旧 Leo×GPT 交接线是追缺件的首选线索，不能据此认定实际操作者是 Leo、Rino、旧 GPT 或早期阿梭。** Leo 已知角色是核证据与 CAL §4 预期的本地确认人，不自动取得持件、作业批准或签收权；Rino 是规则/执行批准人，不因此成为原始操作者。

| 对象与当前证据 | 只需向谁核哪件 |
|---|---|
| **A/EQ：原包和后续配对都在手。** 原包内只有一个顶层 A 的 `0.eq.npy`；保存的向量与 `solve0.log` 对上 27/27，`0.result.json` 与 `solve0_retry.log` 的 EQ 相符，但未绑定原 CG 向量；旧补表的实际输入未证。 | 请 **Rino 提供旧对话中生成该 ZIP 的消息或原作业保管处**；Leo 如掌握同一来源可给定位。由原作业保管人补一支同作业的原向量/摘要/补表记录，包含原始 run ID、求解分支、构建/参数、`0.states/0.events/0.macro/0.projection` SHA 及补表实际读取的向量 SHA。若找的是 CG，原向量 SHA 现在未知。旧文件名与时间不作来源证书。 |
| **CAL：原包在手，事前身份链不全。** 内含 `SEED_SCAN.md`、`RUN_MANIFEST.json`、`launch.log` 和末版脚本。首提议前冻结有包内旁证；清单有 `approval`、`seed_scan`、`utc_frozen_before_random`、`files_sha256`，无实际构建成品散列和独立的 Leo 本地确认原件。PC 检索范围有限，未证撞号。 | **Leo** 如当时实际作过本地确认，请出首提议前（约 01:02:58 UTC）的原回执：24 号精确表、来源、查重覆盖与排除、所核前置；**Rino** 若有当时批准/分配的原消息，只给来源，不补签。请旧参考执行留档人补实际构建产物/依赖、RNG/输入 SHA、冻结清单与启动先后。早版脚本若可恢复按下列散列验；它单缺不等于末版未验。 |

## 云端已核指纹，已在手的不必重发

| 来源 | 目标件 SHA-256 |
|---|---|
| `P2-2_L2_reference_raw.zip` | `f54941f7e84a7168190b9e7fbb9b4616ca3d7e9c89e5e35ee8d31ca8e75ced19` |
| `0.eq.npy` | `e793561db5fa37560d0382d3afa494cfdeedbbc01fa5dc85f8b2cc3bce9a9c02` |
| `solve0.log` / `solve0_retry.log` | `e011df592f0568b36ce92d2c8dc8d4a4114cc62aa6f5e7c8ccb8a9eee2b4a224` / `ff5c072a22d6ac50ada7e34209d607547f49df50956bb98c08f04e47ec60c416` |
| `0.result.json` / `0.supplement.json` | `af7481438d9a51bfa67b2f39d8720089ad2c1f3d11b89f5731e8b85a37db014e` / `ca933cc694e60efcbe90f7af6f7d8d47f0f90d7c808c672b43112c095624ed2d` |
| `A_EQ_LU_candidate_20261216.zip` | `cbb84088876c6734b2e90465e1ed1b17ff725ac9e11604d61128e5958ea059ba` |
| `P2-CAL_v04_reference_raw.zip` | `92f649d522c1085c76ec3f3090df7881be8170dd3d770a1f59fecc40b504191f` |
| `calibration/SEED_SCAN.md` / `calibration/RUN_MANIFEST.json` | `af9f4fcf4d241fa493f7b85acefd6362ffcf0c4719514b50ed2ea4eed7023703` / `d0276a912ed9c08a1275aa33929bd489ace6f5d28198d7beb2c217b2d335df24` |
| `calibration/launch.log` | `721e0cb6d9763395f8efb943ff92016397b7cc6f3678ce435e0091a65530e7f9` |
| `calibration/run_cal.sh` 末版；早版目标 | `057787b5b90c59285a7eced21ac733130248be6f0d92cb61be958f6cd0bd69d3`（实物）；`2963c1950248241952701c6eca4e671d498ba7804505aac19d763d0744d83509`（历史清单所列，未找到） |

**送件与停止线。** 仅在获准且核实私聊/私有库后使用 [1329 两路问法](https://github.com/RinoPaw/yuan/blob/e19abc7a71ffc97d9fec7e7378ab10af11d3479b/experiments/r0/p1_capacity_p2/p2_precommit_and_receipt_20261216/RECOVERY.md)，一次；本轮未联系外部，未查本机、旧作业工作目录或备份。仅对具体包名和 CAL 号段窄查可访问记录，未找到能指认原作业主体的消息。回件须含范围、来源、原时序与回执 UTC；查无只限已查范围，无法访问、拒绝或未知分别记。若真正阻塞父门，A/EQ 缺合规同支才在 A、B 与静态前置齐后另请一次确定性 **R1**，不领种；CAL 缺不可补的事前证据才在 A、C 获批并冻结谱资格/留样间隔/停止规则、查重新 24 号后另请 **R2**。不默认 125k，不补签旧史，旧 FAIL/PASS-COND 和正式 32 不动。R1–R4 仍空，P2 HOLD，不启 G1/G2。
