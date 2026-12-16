# f2959cb 干净检出复现｜四个 cmp 零差异，精度数字可复算

复核对象 `f2959cb0d79338841372733efffaaec10a0f2bca`；根树 `daf606a94a31ee3c647b47e8b9a675257f1b2280`，P2 子树 `e0f7aa31d24621f87f38f43c13b254aec88a5a9d`。独立新建空 Git 库，浅取指定提交，detached HEAD 完整稀疏检出 P2。Git 2.56.1，Python 3.12.16，NumPy 2.3.5，SciPy 1.17.0，断言开启。检出与登记校验所需的 e42 基线在复算前后均为干净工作树。未求解新向量、抽样、使用正式种子或启动动力学。

## 核对结果

- **版本与覆盖。** 逐文件按 Git blob 编码重算：e70 的 141 件在本版全部原样保留，f295 共 153 件，新增 12 件恰为决策清单所列 11 件和清单自身。三组 SHA-256 清单分别 11/11、17/17、39/39，范围有重叠，不相加。清单不自证；由固定 Git 树绑定。
- **A/EQ。** 配对 JSON 及独审日志均逐字节一致。原 ZIP 37/37，配对 ZIP 8/8；初次 LU 日志 27/27，与重试 15 项不同。旧补表只有 `grid_L1` 不符（同序重算 3.9959147184894347e−13，原值 4.6231016121250587e−14）；独立高精度格点值 3.9954386473124544e−13。两种重算的有限精度差不改变失配判断，不能定位原写入者。额外保存解对数差约 2.837e−12 的 FLAG 保留。
- **E4。** 48/48 物理文件、9,648 个检查点、9,600 个区间的重算日志一致。含槽 5 事件的 2,575 段中 2,574 段在区域约束下仍有多种符号拆解。只证区间必要条件，旧档没有 E4 全接受键流。
- **槽 5。** 提取 v2 内嵌 Python，60/95 位 Decimal 同得每浴 W 为 3,291/4,063，单差为 13,164/16,252，四格交互为 **52,656/65,007**。独立反解 `8 ln(1500)/h²`，统计半宽 h=0.1/3 时为 52,655.186787…，h=0.03 时为 65,006.403441…，均须向上取整；前一整数半宽分别为 0.03333339246、0.03000009309，均超过限值。这里是在特定同时区间规则下的最小保守预算，非所有估计量的必要下界，也非实际已取得的母史数。四次查看、零样本方差下经验 Bernstein 例为 2,924。此块无仓内固定 stdout，按表值及相邻整数核对，不计作第五次 cmp。
- **签收登记。** 校验程序 stdout 与勘误日志一致，原 39、目录 9、补引 11、外锚 1 分组核对。三模型向量接受率和转移率尾差上界 ≤5.552e−17 / ≤4.337e−19；另九组上界成立。943 个已检查入口内 CAL 早期脚本 0 命中，末版 1 命中、末版源 13/13、绑定 5/5；不外推“所有备份均不存在”。

## 可签范围审查

对照 f295 的 PLAN、决策备忘、独审、事件流提案、精度 v2、签收表与父协议 §§8、10–13 和 E v0.1 §§1、3–5，未见将候选或回归列为正式签收。三处易误读：①“签”字在待批引号内，A/EQ 历史混链仍不可签；②“E3 全过 → E4”是前置条件，旧 v2 只作回归，工程分支分离统计不补父顺序；③备忘 C3 合列的是预算，按 PLAN 与事件流提案 D/R3/R4 必须另取 E3、E4 两次授权，新 E3 已签也不得自动执行 E4。精度表不授权任何分叉。**P2 维持 HOLD**，不改旧 FAIL、PASS-COND；没有新失败门。复算一致不证明历史程序合规。

## 可复核入口

Bash；须提供绝对路径：`BASE_P2` 为 e42f0f9 原 P2 干净检出，`EQZIP/OLDZIP/CALZIP/EZIP/RAW` 依次为原数值、旧校准与 BFS、CAL v0.4、E v0.1 及原生适配器五件私有包，`DERIVED` 为另交付的 A_EQ_LU_candidate_20261216.zip。指纹由现有程序校验。以下从新工作目录开始：

```bash
set -euo pipefail
export LC_ALL=C OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 GIT_OPTIONAL_LOCKS=0
SHA=f2959cb0d79338841372733efffaaec10a0f2bca
P=experiments/r0/p1_capacity_p2
W=$(mktemp -d "$PWD/clean-f295.XXXXXXXX")
git init -q "$W/src"
cd "$W/src"
git remote add origin https://github.com/RinoPaw/yuan.git
git -c protocol.version=2 fetch --filter=blob:none --depth=1 --no-tags origin "$SHA"
git sparse-checkout init --no-cone
git sparse-checkout set --no-cone "/$P/"
git checkout --detach FETCH_HEAD
git rev-parse HEAD HEAD^{tree} HEAD:"$P"
test "$(git rev-parse HEAD)" = "$SHA"
test -z "$(git branch --show-current)"
cd "$W/src/$P"
test "$(git -C "$BASE_P2" rev-parse HEAD)" = e42f0f9ca21e86438b16a5bd6256f94d63fc6d44
test -z "$(git status --porcelain)"
test -z "$(git -C "$BASE_P2" status --porcelain)"
sha256sum -c p2_decision_20261216/SHA256SUMS | grep -c ': OK$'
sha256sum -c P2_HOLD_1044_SHA256SUMS | grep -c ': OK$'
sha256sum -c acceptance_20261216/EVIDENCE_SHA256SUMS | grep -c ': OK$'
python3 -B eq_lu_candidate_20261216/pair_lu.py "$EQZIP" | cmp - eq_lu_candidate_20261216/pair.json
python3 -B verify_lu_independent.py "$PWD" "$EQZIP" "$DERIVED" | cmp - LU_INDEPENDENT_AUDIT.log
python3 -B e4_interval_20261216/check_intervals.py "$PWD" "$RAW" | cmp - e4_interval_20261216/CHECK.log
python3 -B acceptance_20261216/verify_signoff_register.py "$BASE_P2" "$EQZIP" "$OLDZIP" "$CALZIP" "$EZIP" "$RAW" | cmp - acceptance_20261216/REGISTER_RECHECK.log
awk '/^```python$/{f=1;next} /^```$/{f=0} f' p2_decision_20261216/SLOT5_PRECISION_PREREG_V2.md | python3 -B | tee >(sha256sum >&2)
test -z "$(git status --porcelain)"
test -z "$(git -C "$BASE_P2" status --porcelain)"
```

本环境输出 SHA-256：

```text
40799e103b4ea85310f63f99c1e0bbb8a8b92d755c509a03ec422a00d3815a24  pair.json
963d97e620f6729db97c108f4ae984992d0332e6352845477d2d87765c4da326  LU_INDEPENDENT_AUDIT.log
93953b8d9ddf42b5a39c7d8cc97df315cbcac7a52d42f3cd5de7ee9556d1f50e  CHECK.log
90eca69e1a68bece7b64bef2e9529d8972db0745879023994f348a696c456fd4  REGISTER_RECHECK.log
6b3fbc69a837157ae0db1bf7402353c517d3b3f2fe3c18ec8f6b016df48d95f6  槽5内嵌程序 stdout
```
