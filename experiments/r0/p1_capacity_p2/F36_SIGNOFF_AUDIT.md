# f36d5fc 签收表独立抽核：文件一致，裁决仍 HOLD

基线：`f36d5fcc583ef5b30ca3f53c059e26b77b824b18`，独立临时 Git 库、detached HEAD、完整稀疏检出 `experiments/r0/p1_capacity_p2/`，子树 `92b1eab27bb1437e1115268d9941969013bb0873`。审前、审后 `git status --porcelain` 均为空。下文相对该子树。静态检查已存工件，没有重采样、重跑求解器、CAL、E 或启动 G1/G2。哈希确认同一份字节，独立性、时序、冻结资格分别判断。

## 逐门差异与边界

| 门 | 证据抽核 | 纠偏与保留 |
|---|---|---|
| 父协议 | `2c0da2f:PROTOCOL.md` SHA-256 `abb15a695e8e904633c80f142a924906b4e2e5459ca63dc239b397bfb580c2a1`；`805e269` 后 `e6dde4e773b8…`。仅第 35 行将两项物理假设从待确认改为接受。 | 表列散列属于后者。未见规则行变更；不能把后来的确认字样当作父清单事前冻结或原始执行前签收。 |
| P2-1 | `3d0af4b` 的 `l2_crosscheck_20261216/NATIVE_L2_SHA256SUMS` 与已有导出 12/12 相符；三段 `L2_ROOT_STREAM_REPLAY.log` 的合法记录 13,397,776、4,302,048、38,639,904 合计 56,339,728。三组微态数合计乘 276 得 744,760,884。 | **字面上界略小**：三个 `*.roundoff.json` 均列 `acc_abs=5.551115123125783e-17`，故“≤5.55e−17”应写“约 5.55e−17”或“≤5.552e−17”。仍低于 2e−15。标量逐键零差与向量尾差需分述。此轮核导出和日志，未新增逐键运行。 |
| P2-1B | `3d0af4b` 的 `l3_l8_template_20261216/template_census_check.txt` 对应 48 槽行、6 星行、624 整数字段，33,974,641 次原生调用、5,499,752 阳性及等量逆核验。 | 624 为字段数；73 为两种尺寸格点数之和。限合法起态局部读域；扩展乘积、非法全局起态、远场规则和运行次数不得混同。 |
| P2-2 数值 | `11894c1` 引用数值 ZIP 的 37 件内包清单均过。`f36d5fc` 的 `STATIC_BIND.log`、`SAVED_MASS.log` 见下方独立散列。原包、CAL 包的 `quotient.cpp` 一致。 | 旧 U 文本不绑定 L-hidden；A 的 LU 向量、CG 摘要不能拼成单次运行。静态对齐和同名代码不补运行谱系。Gibbs 速率、已存质量绝对流差及近似质量对数差为不同量；保留 FLAG，不以新增诊断变更旧级。 |
| P2-2 校准 | `11894c1` 是快照；协议、清单、CSV、结果首次归档为 `4b91f7e/65ddcb9/02572a3/8bbaa39`，4 件同 CAL 包。旧包 61/61、CAL 267/267，运行清单绑定 5/5、最终源 13/13。 | 旧 FAIL、v0.4 PASS-COND 均保留。`883c8ec` 理想核证书、`3d0af4b` 映射与后续身份绑定不能追认为事前证据。15 项为 6 件键/对数权原件和 9 件重建数组的散列对照；不验证 RNG、DRIVE、L8。CAL 种子已扫范围有限，不等于已发现撞号。 |
| P2-3/E3 | `be3d14d` 协议及参考包；`fb730a6` 原生 v2。v1 tar 内 v2 所列输出全体 78/78 可逐项取回。三头文件逐字节均为 Git 版本多一个结尾 LF，v1 与 v2 的运行器不同。 | 输出复用可接受为同字节证明，不能据 v1 源码推断 v2 执行，或把成对同一流算成两组独立观测。外部前置事后补证，E3 技术结果与按序准入分栏。 |
| P2-4/E4 | E 参考 ZIP 223/223，`engineering_v01/PROTOCOL.md`、`e4_totals.json` 与包内相同；原生见 `fb730a6` 的 `v2/audit.log` 及 `cddc41c` 复核。 | 48×201=9,648 个检查点含初态。保存的检查点可核状态和整数恒等式，两个检查点之间的逐接受事件、瞬时峰值和往返抵消量依赖原运行器断言。保留 E3 外部前置问题。 |
| P2-5 | `cddc41c` 的 `L2_BFS_REPRO_20261216.log` 与旧包 `bfs0/1/2.log` 对照；`fb730a6` 的 `P2_L8_REACHABILITY_PROOF.md`。 | 支持图可达、空态路径长度上界不提供有限窗命中率、混合时间或 k2=0 保证。本门可独立审阅，不能倒签 P2-4。 |

### 校准过程保留项

`calibration/OPERATIONAL_CANCELLATION.md` 记录 A3 相同的预定启动 2 平行完成后，冗余串行任务被中止（exit 130）。`2.fullspectral.json` 只有 2 个启动，`parallel_start2/2.fullspectral.json` 有 1 个，`2.merged.fullspectral.json` 才有 3 个。最终 `calibrate_stats.py` 优先读取合并文件。抽核时须保留两路来源和取消记录，不能说原串行任务全部自然结束。另有历史脚本摘要 `2963c1950248241952701c6eca4e671d498ba7804505aac19d763d0744d83509`（`SOURCE_HISTORY_SHA256SUMS` 早期 `run_cal.sh`）在包内未找到对应脚本；最终版签名匹配。此项属历史版本溯源缺口，不能据此判定最终脚本遭篡改。

## 清单边界与复核命令

`3d0af4b` 是输入基线；复核签收工具本身须检出 `f36d5fc`。原表列 5 个外包散列全部一致，4 ZIP 的内部清单逐项解压读流核对 588/588（不含清单本身、无重复路径和额外未列文件）。tar 仅把全包和 v2 指纹 78 项纳入上述比对，不声称已单独核完 tar 中每个源文件。外包不入公开目录。原 `EVIDENCE_SHA256SUMS` 的 39/39 项全过，但未含该提交新增的签收目录自身 7 件；下列独立锚点补足此范围，不修改原清单。

```sh
git rev-parse HEAD HEAD:experiments/r0/p1_capacity_p2
git status --porcelain
git diff 2c0da2f 805e269 -- PROTOCOL.md
sha256sum -c acceptance_20261216/EVIDENCE_SHA256SUMS
sha256sum acceptance_20261216/*
m="$PWD/l2_crosscheck_20261216/NATIVE_L2_SHA256SUMS"; (cd "$NATIVE" && sha256sum -c "$m")
```

```text
39df2e49aba880f0bbe1b5d31e85a904738080abb8142e0669c5c12fe89b9bba  acceptance_20261216/EVIDENCE_SHA256SUMS
30ba751728b09c4656492f6cec04a022cea639377516422f4c2ce09e9386ccaa  acceptance_20261216/P2_SIGNOFF_MATRIX.md
374e5bd608b7a6aabbfdf0694f48cb374d76c49aeb7dcdaf5bc1805df57f7f57  acceptance_20261216/SAVED_MASS.log
d139bd7a5265169670e7ae06c3e120742814ce5b2ee7e49b3b41248207a7ce23  acceptance_20261216/STATIC_BIND.log
5d26f0ac96e37149863ebf0a9b19a91fc5d1456f8c789d36ff65eb63c42ca08a  acceptance_20261216/bind_archived_kernel.cpp
d4dd30c39bfbeebfcdc7bdef2fd916096ccb883f07bc95f1f77b94abc579f9ae  acceptance_20261216/bind_archived_kernel.py
0a09cc800de6ae7deb2896be9f3266442ca2e77341d9debc554f7a8d5b5dd9fd  acceptance_20261216/check_saved_masses.py
```
