Leo，A/EQ 和 CAL 请各照下表只查一轮。**只找当时留下的记录，不重新运行，不补签旧日期，不重传三个已核 ZIP。** 私有定位附件 **《阿原-P2-CAL-私有定位补充》** 仅用于找原工作树和旧开发号表；此处不贴路径、原消息链接或号表。

**A/EQ：找补表当时读入的那份向量。**

1. 用原包名定位旧参考任务。如果已有原 Linux 作业导出，只核该任务的原日志、版本快照和读写记录；如果需要旧对话定位，Rino 只需给生成该包的原消息出处或保管人。
2. 回一份同一作业的向量、摘要和补表绑定：原 run ID、LU/CG 分支、求解器与构建/参数，四张输入表的 SHA-256，以及**补表实际读入的 NPY SHA-256**。缺的原 CG 向量没有已知指纹，勿把下面的 LU 向量指纹当成 CG。
3. 验收只看作业和实读字节是否绑定。现存向量与初始 LU 日志 27/27，仍不能断定旧 grid_L1 读的是哪份向量。文件同名、数值相近、日志齐或 ZIP 时间并列都不够。

已有指纹，**只对照，不用重传**（完整 SHA-256）：

```text
P2-2_L2_reference_raw.zip        f54941f7e84a7168190b9e7fbb9b4616ca3d7e9c89e5e35ee8d31ca8e75ced19
A_EQ_LU_candidate_20261216.zip   cbb84088876c6734b2e90465e1ed1b17ff725ac9e11604d61128e5958ea059ba
0.eq.npy                       e793561db5fa37560d0382d3afa494cfdeedbbc01fa5dc85f8b2cc3bce9a9c02
solve0.log                     e011df592f0568b36ce92d2c8dc8d4a4114cc62aa6f5e7c8ccb8a9eee2b4a224
solve0_retry.log               ff5c072a22d6ac50ada7e34209d607547f49df50956bb98c08f04e47ec60c416
0.result.json                  af7481438d9a51bfa67b2f39d8720089ad2c1f3d11b89f5731e8b85a37db014e
0.supplement.json              ca933cc694e60efcbe90f7af6f7d8d47f0f90d7c808c672b43112c095624ed2d
0.states                       5e627299190db6ea38185790b4e81496be9746fbea8a2cfa48c15c91dc8e0d97
0.events                       ed1ed9a1ac11843a64246e1fdca0beb5e9d2a7271773d543b6807300b015c8d9
0.macro                        e80144dfb8fb96086e923b639b8ac9503137f15c713bfcd5b942d6c6f8a755f5
0.projection                   8efe34002a61eb4fe3cd27431b32d8d7e4769441401b1de653c855ab10a7fd7a
```

**CAL：找首提议前已经存在的查重、确认和构建绑定。**

1. 按 `calibration/SEED_SCAN.md` 的当时范围查原输出和 Leo 的本地确认。请列覆盖的规则、清单、raw、refs 和排除项，以及适用号表与确认 UTC；号表只在获准的私有回执核对。Rino 若有当时的批准消息，只交原出处，不为过去补签。
2. 由旧执行留档人对齐同一冻结清单、上游前置、实际运行的可执行件/库/RNG 与输入 SHA、首提议时间。启动脚本和包内记录只支持所示相对顺序；`01:02:58.663014Z` 是清单自记冻结时点，`launch.log` 没有可独立核实的首票 UTC，不能证明当时做了全范围查重、Leo 确认或父门前置已完成。今天扫描不能补昨天。早版脚本单缺记缺档，不单独触发重验。

CAL 已有指纹（完整 SHA-256，末行早版只是查找目标）：

```text
P2-CAL_v04_reference_raw.zip      92f649d522c1085c76ec3f3090df7881be8170dd3d770a1f59fecc40b504191f
calibration/SEED_SCAN.md         af9f4fcf4d241fa493f7b85acefd6362ffcf0c4719514b50ed2ea4eed7023703
calibration/RUN_MANIFEST.json    d0276a912ed9c08a1275aa33929bd489ace6f5d28198d7beb2c217b2d335df24
calibration/launch.log           721e0cb6d9763395f8efb943ff92016397b7cc6f3678ce435e0091a65530e7f9
calibration/launch_after_spectrum.sh  470142e6d0119551555f1d6083e392ddd8d3730662a6ecd0f32e966cc6d76029
calibration/run_cal.sh（末版）   057787b5b90c59285a7eced21ac733130248be6f0d92cb61be958f6cd0bd69d3
calibration/run_cal.sh（待找早版） 2963c1950248241952701c6eca4e671d498ba7804505aac19d763d0744d83509
```

**回执按缺件逐项一行：** 对象与批次／回复人角色／实际查过的来源、范围、日期及排除项／状态／原件 SHA、原时序 UTC、答复 UTC／余缺。**查无仅指已查范围；未查不能记查无。** 无权限、不提供、未知分别写；找到了也先记待独核、部分件仍列缺。到约定截止未齐就封缺口。

**后续不变：** A/EQ 同支缺证且卡父门，A、B 和适用静态前置齐后才另请一次确定性 **R1**，不领种；严格父序确需 CAL 而事前证据仍缺，须先获批适用的 A、C，固定谱资格、构建/输入、间隔/停止规则和查重后的 24 个新开发号，再另请 **R2**。不默认 125k、不复用旧样本、不追认旧验收。R1–R4 仍空，P2 HOLD，不启 G1/G2。
