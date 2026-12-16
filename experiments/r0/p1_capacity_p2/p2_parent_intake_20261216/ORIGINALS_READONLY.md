# A/EQ 与 CAL 私有存档｜本轮只读核件

本页只复核已能访问的三份存档。未搜索原服务器、PC 作业目录、未取私人作业日志，未执行旧脚本或任何实验；不存在找到事前确认件的结论。私有压缩包不入 Git。

|原件名|SHA-256|本轮从实物直接核到的范围|
|---|---|---|
|P2-2_L2_reference_raw.zip|`f54941f7e84a7168190b9e7fbb9b4616ca3d7e9c89e5e35ee8d31ca8e75ced19`|ZIP 名单有唯一顶层 `0.eq.npy`、`0.result.json`、`0.supplement.json`、`solve0.log` 与 `solve0_retry.log`。目录列表看不到另命名的顶层 A CG EQ 向量，不外推到别处或别种格式。历史错配及复算见 [EQ_A_LINEAGE](../eq_lineage_20261216/EQ_A_LINEAGE.md)。|
|A_EQ_LU_candidate_20261216.zip|`cbb84088876c6734b2e90465e1ed1b17ff725ac9e11604d61128e5958ea059ba`|整包字节与已登记候选一致。候选复算不能补旧进程 ID、事前协议或旧 `grid_L1` 归属。|
|P2-CAL_v04_reference_raw.zip|`92f649d522c1085c76ec3f3090df7881be8170dd3d770a1f59fecc40b504191f`|有 `RUN_MANIFEST.json`、`SEED_SCAN.md`、`SOURCE_HISTORY_SHA256SUMS`、`freeze_manifest.py`、`manifest.log`、最终同名 `run_cal.sh`。原 `SEED_SCAN.md` 声明：主分支代码索引查询和两处已知本机工作树文本扫描，后者排除 ZIP 等；Git 历史仅覆盖本机可用 refs 的指定路径；没有另行用户消息分配具体号段。它是原扫描声明，不是额外审批，也不证明全域/原始时间顺序。|

执行范围：`sha256sum` 三包，`unzip -Z1` 列两份原包目录，`unzip -p … calibration/SEED_SCAN.md` 读已知必要原件。最后一次原作业追索及 R1/R2 的两张独立候选见 [RECOVERY](RECOVERY.md)。现有证据只够记录并分项送审；旧混用链和非正序不追认。
