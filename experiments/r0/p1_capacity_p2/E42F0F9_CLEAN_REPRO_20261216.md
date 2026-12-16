# e42f0f9 干净检出复核：重放与原日志逐字节一致，保留 HOLD

**范围**：新建临时 Git 库，固定 detached HEAD `e42f0f9ca21e86438b16a5bd6256f94d63fc6d44`，仅完整检出 `experiments/r0/p1_capacity_p2/`。仓库树 `857c64c6bca79acfc5354e6f0fc54052162ef2e1`，P2 子树 `a5125e1338cfad19a81998126d3cb56c9a6af993`。检查前后 `git status --porcelain` 均为空。Git 2.56.1，Python 3.12.16，NumPy 2.3.5，SciPy 1.17.0。只读原产物、复用该提交中的静态核验程序，未调用求解器、RNG 或原运行器，未取独立新样本。

## 重放结果与差异

- **EQ**：原包内 37 件哈希相符。三模型各 27 项均复现各自初次 EQ 日志。A 的保存向量与 LU 日志 `solve0.log` **27/27** 一致；与重试 CG 的 `0.result.json` 仍有 **15/27** 项不同。补表 3 项中仅 `grid_L1` 不同：保存向量重算 `3.9959147184894347e-13`，旧表 `4.6231016121250587e-14`。理论 Gibbs 的通道对数偏差 `3.552713678800501e-15` 和代入存量数值向量的 `2.8368418725222e-12` 各自复现，后者保留 FLAG。模型 1、2 的 EQ 摘要和补表无差异；三模型 DRIVE 可复算项各 18/18 一致。详细差异见固定版本的 [原日志](eq_lineage_20261216/audit_saved_eq.log)。不把混合来源认作单次配对，也不推定已找回 CG 向量。
- **E3**：ON 六臂逐条重放已接受事件 8,625 / 8,508 / 10,167 / 12,186 / 11,059 / 10,613，合计 **61,158**；状态、接受数和事件滚动哈希共核 6×21=126 行。六对 ON/OFF 的 `.physical` 和 `.trace` 逐字节相同（共 252 条配对快照，OFF 不重复计样）。[日志](engineering_order_20261216/SAVED_ORDER.log) 中每臂 `observer 21/21` 按代码指终态观察器汇总的 21 个字段（1+3+1+8+8），与 21 个事件哈希时点分开。未重生成拒绝提案或 RNG。
- **E4**：48×201=**9,648** 个保存检查点含初态，状态/整数账本断言和六臂终值汇总均通过。v1 包中 78/78 件输出与 v2 清单相符。未保存 E4 完整事件流，不能逐事件重建区间内史或由日志证明外部前置事先签收。v2 只作工程回归。
- **完整性**：原证据清单 39/39，`F36_SIGNOFF_AUDIT.md` 对旧签收目录另列的七个锚点 7/7，跟进清单 12/12。三项按固定提交分列，原 39 项未自行覆盖签收目录。两个 `cmp` 均返回 0；新增重放差异为零，历史差异保留。P2 维持 HOLD，旧 FAIL / PASS-COND 不改。

## 可复核命令

Bash，先设置两个外部归档的**绝对路径**（未随仓库发布）。仅克隆仓库可验三组清单，原始数据重放另需以下两件。

```text
f54941f7e84a7168190b9e7fbb9b4616ca3d7e9c89e5e35ee8d31ca8e75ced19  $EQZIP (P2-2_L2_reference_raw.zip)
74299a3cf18c4323f6edbf75f42a7202114639be3322f4bc83b6b4f14eede55b  $RAW (Yuan-P2-native-adapter-20261216.tar.gz)
```

```bash
set -eu
export LC_ALL=C
SHA=e42f0f9ca21e86438b16a5bd6256f94d63fc6d44
P=experiments/r0/p1_capacity_p2
W=$(mktemp -d "$PWD/clean-e42.XXXXXXXX")
echo "$W"
git init -q "$W/src"
cd "$W/src"
git remote add origin https://github.com/RinoPaw/yuan.git
git -c protocol.version=2 fetch --filter=blob:none --depth=1 --no-tags origin "$SHA"
git sparse-checkout init --no-cone
git sparse-checkout set --no-cone "/$P/"
git checkout --detach FETCH_HEAD
test "$(git rev-parse HEAD)" = "$SHA"
test -z "$(git branch --show-current)"
test -z "$(git status --porcelain)"
git rev-parse HEAD HEAD^{tree} HEAD:"$P"
cd "$W/src/$P"
test -z "$(git status --porcelain)"
sha256sum "$EQZIP" "$RAW"
sha256sum -c acceptance_20261216/EVIDENCE_SHA256SUMS > "$W/evidence.log"
sha256sum -c HOLD_FOLLOWUP_SHA256SUMS > "$W/followup.log"
grep -E '^[a-f0-9]{64}  acceptance_20261216/' F36_SIGNOFF_AUDIT.md > "$W/seven.sha256"
sha256sum -c "$W/seven.sha256" > "$W/seven.log"
test "$(grep -c ': OK$' "$W/evidence.log")" -eq 39
test "$(grep -c ': OK$' "$W/followup.log")" -eq 12
test "$(grep -c ': OK$' "$W/seven.log")" -eq 7
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B eq_lineage_20261216/audit_saved_eq.py "$EQZIP" > "$W/eq.log"
python3 -B engineering_order_20261216/verify_saved_order.py "$PWD" "$RAW" > "$W/order.log"
cmp eq_lineage_20261216/audit_saved_eq.log "$W/eq.log"
cmp engineering_order_20261216/SAVED_ORDER.log "$W/order.log"
sha256sum "$W/"{eq,order,evidence,seven,followup}.log
test -z "$(git status --porcelain)"
```

重放输出 SHA-256（日志存到检出目录以外；后面三项是校验输出的摘要）：

```text
2f2ad96a1e7dbb1e65efb08c40c87a76eb981819e265373784521eabe304847e  eq.log
9fe01e1871a4cebb92aadf39d3670ef2185fd310e4e88292404e96c29c1d749f  order.log
d8b875e68eb450fd054aebd433f9585002856c3f62301b3c3b5cbc54ae3b6357  evidence.log
d6c0611c693fb76145b57dce1f78d5b9cb24534125a7e1df39de27f387ca9b6f  seven.log
270a0936a085be799b852761011344f5b110751f6c63cf08ff8e1994ce4aa0c9  followup.log
```
