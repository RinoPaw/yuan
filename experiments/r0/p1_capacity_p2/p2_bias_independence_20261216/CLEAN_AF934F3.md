# af934f3 干净检出复核｜2026-12-16

**结论：算术复现，排除结论未成立，P2 HOLD。** 只复核归档和静态代码块；未取正式种子、解新 LU、重跑 CAL/E 或启动 G1/G2。旧阴性、50k FAIL、125k PASS-COND 不变。

## 观察到的结果与差异

- **干净程度。** 在新空目录只展开 P2，detached `af934f3a024dc82df29a00397508509234c777cd`，全仓树 `09ffeb0a4bb837688308c52577b909264b47e345`、P2 子树 `42cd73517863c452b9dffa6b1c1f59fcf19ce8de`，181 件，前后 `git status --porcelain` 均空。比对另一份干净直系父 `9bc6e44e70b019f967411cdbc83444fb1ed97df2` 的全仓递归树，差异仅新增本次审计目录 8 份 Markdown 和 1 份 SHA256SUMS。四组清单依次 8/8、8/8、7/7、11/11。旧 11 件清单相对 P2 根运行；误在子目录运行会找不到文件。它未覆盖后来补入的决策单和独审，另核两 SHA-256（`d0626ebd…`、`ca6802c2…`）与[早先记录](../p2_review_20261216/CLEAN_C9E3A5E.md)一致。
- **权限。** [旧决策页](../p2_decision_20261216/RINO_ONE_PAGE_DECISION.md) L3、[待批表](../p2_review_20261216/P2_PENDING.md) L3/5/25–34 和 [af934f3 决策页](../p2_decision_audit_20261216/RULES_ONE_PAGE.md) L14 一致。A–D 只供审议，R1 LU、R2 CAL、R3 E3、R4 E4 均空。所审归档未见绑定版本、SHA、范围与 UTC 的新执行回执或先行 E3 签收回执。旧表“只准／仅批”描述另获批准后的上限；不能从命令式措辞、旧批准或规则建议推导出已放行。旧 A/EQ 混用链、工程事后前置和技术回归均不升级。
- **槽 5。** 按 [NEGATIVE_NUMBERS](../p2_decision_audit_20261216/NEGATIVE_NUMBERS.md) 的固定窗、联合 IID 且假定全零，单浴 N=32 的单侧 95% 实现概率上界为 **8.936819899%**，单侧 96% 为 **9.569616060%**。后者若再有整窗偏差上限 1/300 才得到理想目标上界 **9.902949393%**。两浴各自 α=.025、.020、.020 并加偏差，严格低于 10% 的最小 N 分别为 **36、38、39**；最后一列 N=38、39 对应 10.115942442%、9.877481757%。独立复核最小性用整数幂比较，阈值恰等不算排除。一次命中时原表 15.049799% 包含假定偏差，未加时为 14.716466%。**没有采集这些母史。** 1% 校准预算不证明偏差界；表头“首次排除”须读作满足前提且全零时的算术门槛。整窗偏差未证，本轮不作假设；证据缺失、窗不全、非联合独立或非全零均未决，不能判 G1。见[整窗审计](WINDOW_BIAS_AUDIT.md)。
- **两两独立。** [READING_NEXT](../p2_decision_audit_20261216/READING_NEXT.md) 的二次包络与取等分布均复现。另核 X 取 0、4、5 的组概率为 (27,90,8)/125，阶乘矩为 16/5、248/25；按 X 均匀放置命中后边际 1/10、两位同中 1/100。因此两两独立允许全零 **27/125=21.6%**，联合独立为 **3.433684%**。q=29/300 时两两独立上界分别为 7621/33750（32）、55327/300000（39）。均是数学反例，未检验真实流的依赖性。
- **只读旧包，非新执行。** 受控包 SHA-256 `74299a3cf18c4323f6edbf75f42a7202114639be3322f4bc83b6b4f14eede55b`。60 份 physical 的检查点数依次为 252、1,206、8,442，末时钟总和分别为 120 万、600 万、4,200 万；累计 720 万、4,920 万。A3/DRIVE 峰依次 12、13、12、14、15、12、14、13；仅核时标/覆盖，非逐事件流，更非前置签收。
- **外部索引。** [af934f3 记录](../p2_decision_audit_20261216/CATALOGUE_RECHECK.md) 为 324 条，清单 SHA-256 前缀 `363ec9d6`。与[本批独立库回读及 SQL](BEREND_CATALOGUE_325.md)对账：新增 #325 后为 325 条、`965ba820`，#324 正文 `informative cluster size` 仍 10，#323 / #298 正文 `molecular crowding` 仍 8 / 0；#298 期刊版保持 PENDING。#325 正文 `linear programming` 5 段，只属新库。Git 单独检出不含 SQLite 或原件，不能代替外部库回读。

## 复现命令

Bash / Git 2.56.1 / Python 3.12.16；下列抽取仅限已审过的固定 SHA，无 `-O`。另备只读受控包绝对路径 `RAW` 和父版仓库根 `OLD`，两者不入库。取回指定 SHA 后离线核验。

```bash
set -euo pipefail
P=experiments/r0/p1_capacity_p2
S=af934f3a024dc82df29a00397508509234c777cd
W=$(mktemp -d "$PWD/clean-af.XXXXXXXX")
git init -q "$W/src"; cd "$W/src"
git remote add origin https://github.com/RinoPaw/yuan.git
git -c protocol.version=2 fetch --no-tags --depth=1 --filter=blob:none origin "$S"
git sparse-checkout init --no-cone; git sparse-checkout set --no-cone "/$P/"
git checkout --detach FETCH_HEAD; test "$(git rev-parse HEAD)" = "$S"
test -z "$(git status --porcelain)"; test -z "$(git branch --show-current)"
export GIT_NO_LAZY_FETCH=1 GIT_OPTIONAL_LOCKS=0
git rev-parse HEAD 'HEAD^{tree}' HEAD:"$P"; git ls-files -- "$P" | wc -l
test "$(git -C "$OLD" rev-parse HEAD)" = "$(git cat-file -p HEAD | awk '/^parent / {print $2}')"
diff -u <(git -C "$OLD" ls-tree -r HEAD) <(git ls-tree -r HEAD) || test $? = 1
cd "$P"
for d in p2_decision_audit_20261216 p2_review_20261216 p2_followup_20261216; do
    (cd "$d"; sha256sum -c SHA256SUMS; sha256sum SHA256SUMS)
done
sha256sum -c p2_decision_20261216/SHA256SUMS
sha256sum p2_decision_20261216/{RINO_ONE_PAGE_DECISION,DECISION_MEMO_INDEPENDENT_AUDIT}.md
cd p2_decision_audit_20261216
grep -nF 'R1 LU＝空；R2 CAL＝空；R3 E3＝空；R4 E4＝空' RULES_ONE_PAGE.md
sed -n '3p;5p;25,34p' ../p2_review_20261216/P2_PENDING.md
for f in NEGATIVE_NUMBERS.md READING_NEXT.md; do
    awk '/^```python$/{f=1;next} /^```$/{f=0} f' "$f" | python3 -B
done
export RAW
awk '/^python3 -B - /{f=1;next} /^PY$/{f=0} f' STOP_LIMIT_RECHECK.md | python3 -B
test -z "$(git status --porcelain)"
```
