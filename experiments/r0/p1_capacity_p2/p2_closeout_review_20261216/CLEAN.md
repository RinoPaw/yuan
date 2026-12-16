# 397b523 独立干净检出｜14:12 批次

**P2 HOLD；A 仍待签，R1–R4 留空。** 仅固定版本的源件、清单与纸面复核。未运行方案、引擎、Reinor、追索脚本或 G1/G2；未推送、未发种、不读正式 32，不改物理、旧 FAIL/PASS-COND 或阴性。

- **检出与差异。** 云端新建独立 Git 目录，抓当时 `main` 后钉定 `397b5231b2e574613391fb3d41ed4148f292535d` 并 detached 稀疏取 P2。父 `e2e4d249490e601a8173df9b344bbc61b035f00a`，全仓树 `f4596fa2164928846f7f0b05c422f8e0618df16b`、P2 树 `53ca7f4f17c1745a208d5cd0abed7b1056574f26`。P2 322 个跟踪文件，前后干净。旧十八组 **152/152**、[新组](../p2_entry_signoff_20261216/SHA256SUMS) **8/8**，共 **160/160 清单项**；新清单自身 SHA-256 `e54801b8c427cb4c0a0f0b50b878502bb742f503995ff9ecff7f1df5bbf7d215`。与父相比只加 8 份 Markdown＋1 清单，父、CAL、工程协议均未变。没有发现清单或已运行算例差异。
- **[A 和删项设计](../p2_entry_signoff_20261216/RULES.md)。** A 待签语句只许可未来分期受理结构，固定 S/G、事前锚和逐阶段清单，不预批 E3/E4 资格、B–D、签收人或任何 R 票。硬错原判与缺证停审分开，首票后或见结果后不能用重签洗旧批。核到[隔离稿](../p2_entry_signoff_20261216/ISOLATION.md)的三种记录（I/T/L）及覆盖有效引用闭包的删项反查：同字节、同哈希、同签署主体不能单独证明权威名单、实际启动、独立性或合法放行。没有取得真实的 F/S、早锚、隔离结果或门级回执。
- **[E4 27/9 范围](../p2_entry_signoff_20261216/E4.md)。** 核原生计量以两端的空口数记 `M_legal=9`，实际双锚合法提议键 18，不能混写。观察器先读前态，四票的 (M_port,M_pair,M_legal) 积分为 **(27,3,27)** 或 **(9,1,9)**；真实零接受的独立计数例才有常态 **(36,4,36)**。这三项是纸面证据：前两者同终态与成拆次数并不定积分；旧记录每段 271–850 次，不把纸面零接受例塞进去；无原生独立累计、无接受不改物理证据或有计数重置时，残段仍不能签零。未加载原包、未重演旧物理或比较真实 RNG。
- **[恢复形态不判新生产](../p2_entry_signoff_20261216/READING.md)。** 三条玩具史都恢复占用 (1,1)，但“本地生产/外来补入/迁入孔洞”的账分别是 (0,1,1)、(1,0,0)、(0,1,0)。静态代码仅枚举标签，不运行元胞自动机或任何动力学；新产物出现也仍需因果对照和同件真用，未晋级 G2/G3。
- **[Leo 只读规格](../p2_entry_signoff_20261216/LEO_SPEC.md)。** 文本含伪代码不是已实现的脚本；未运行、未在本机搜档、未另发 Leo。已经交给 Rino 的上轮索取正文与本轮实际取证分开。按版本指纹辅助定位，不以同哈希或旧名认作实际读取；ABSENT_IN_SCOPE、NOT_CHECKED、INACCESSIBLE、DECLINED、UNKNOWN 均不得混写。G1/G2 与后续执行票未因此变更。
- **外库独立。** Git 核对[目录记录](../p2_entry_signoff_20261216/CATALOGUE.md)的字节与链接；[本轮外库现场](CATALOGUE.md)独立核 TSV/PDF 指纹未变、#298 PENDING、#323–328 VERIFIED，对应正文命中 8/10/5/9/16/20，#328 短语 `trace equivalence` 20。目录索引、论文证据级与代码/实验结果分别记。

## 复现命令

Bash、Git 2.56.1、Python 3.12.16。实际抓取 `main` 后核短号转完整提交；以下用完整提交可在主分支更新后重跑。后两段是本轮静态命令，三段在同一 shell 中执行，不访问私库、设备或引擎。

```bash
set -euo pipefail
W=$(mktemp -d "$PWD/clean-397b5.XXXXXXXX")
SHA=397b5231b2e574613391fb3d41ed4148f292535d
P=experiments/r0/p1_capacity_p2
git init -q "$W/src"; cd "$W/src"
git remote add origin https://github.com/RinoPaw/yuan.git
git -c protocol.version=2 fetch --filter=blob:none --depth=2 --no-tags origin "$SHA"
git sparse-checkout init --no-cone
git sparse-checkout set --no-cone "/$P/"
git checkout --detach FETCH_HEAD
git rev-parse HEAD HEAD^ 'HEAD^{tree}' HEAD:"$P"
git ls-tree -r HEAD "$P" | wc -l
cd "$P"
```

```bash
set -euo pipefail
export GIT_OPTIONAL_LOCKS=0 GIT_NO_LAZY_FETCH=1
D=p2_entry_signoff_20261216
test "$(git rev-parse HEAD)" = 397b5231b2e574613391fb3d41ed4148f292535d
test -z "$(git branch --show-current)"
test -z "$(git status --porcelain --untracked-files=all)"
test -z "$(git diff --name-only HEAD^ HEAD -- PROTOCOL.md calibration_v04/PROTOCOL.md engineering_v01/PROTOCOL.md)"
for d in p2_evidence_route_20261216 p2_bias_independence_20261216 p2_decision_audit_20261216 p2_review_20261216 p2_followup_20261216; do
    (cd "$d"; printf '%s ' "$d"; sha256sum -c --strict SHA256SUMS | wc -l)
done
sha256sum -c --strict p2_decision_20261216/SHA256SUMS | wc -l
for d in p2_first_hit_usage_20261216 p2_exact_review_20261216 p2_scope_and_sharpness_20261216 p2_evidence_boundaries_20261216 p2_evidence_owners_20261216 p2_receipt_and_tail_20261216 p2_minimal_close_20261216 p2_parent_intake_20261216 p2_precommit_and_receipt_20261216 p2_custody_and_runtime_20261216 p2_entry_decision_20261216 p2_gate_interpretation_20261216 "$D"; do
    (cd "$d"; printf '%s ' "$d"; sha256sum -c --strict SHA256SUMS | wc -l; sha256sum SHA256SUMS)
done
awk '/^```python$/{f=1;next} /^```$/{f=0} f' "$D/E4.md" | python3 -I -B
awk '/^~~~python$/{f=1;next} /^~~~$/{f=0} f' "$D/READING.md" | python3 -I -B
test -z "$(git status --porcelain --untracked-files=all)"
```

```bash
python3 -I -B - <<'PY'
from itertools import combinations
from pathlib import Path
import re
D=Path("p2_entry_signoff_20261216")
s=(D/"RULES.md").read_text()
assert all(x in s for x in ("本句不确认实物已封存","六对均须通过","任何会改变放行结论的解释","本批","R1：空；R2：空；R3：空；R4：空"))
assert all(x in (D/"ISOLATION.md").read_text() for x in ("整个引用闭包","I：受控隔离复核","T：事前唯一登记与见证","L：使用门绑定","PASS_ISOLATION_ONLY","不能运行"))
assert all(x in (D/"LEO_SPEC.md").read_text() for x in ("尚未写成可执行脚本、未运行、未另发给 Leo","ABSENT_IN_SCOPE","NOT_CHECKED","INACCESSIBLE","DECLINED","UNKNOWN_REFERENCE","FOUND_PENDING_REVIEW"))
assert "271–850" in Path("e4_interval_20261216/E4_INTERVAL_REVIEW.md").read_text()
native=Path("native_engineering_20261216/v2/native_l8_run.cpp").read_text()
assert "enumerate==2*p" in native and "if(on)ob.step(om);" in native
assert native.index("if(on)ob.step(om);")<native.index("const auto nk=n::sample_key06")
# Different acceptance schedules can have the same endpoint and edge count.
U,B=(9,1,9),(0,0,0)
def integral(start,end,first,second):
    assert start<first<second<=end
    pre=[B if first<t<=second else U for t in range(start+1,end+1)]
    return tuple(sum(a) for a in zip(*pre))
assert integral(0,4,1,2)==(27,3,27) and integral(0,4,1,4)==(9,1,9)
assert sorted({integral(0,4,f,d)[0] for f,d in combinations(range(1,5),2)})==[9,18,27]
assert tuple(4*a for a in U)==(36,4,36)  # only the independent-counter zero-acceptance case
for f in D.glob("*.md"):
    for l in re.findall(r'\]\(([^)]+)\)',f.read_text()):
        assert l.startswith(("http","#")) or (f.parent/l.partition("#")[0]).exists(),(f,l)
print("S/G still candidate; I/T/L separate; Leo spec not run; occupancy dwell 27/9/36; scope-only")
PY
test -z "$(git status --porcelain --untracked-files=all)"
```

与基线复现分开的本批合成核对：本批脚本草案只运行 `python3 -I -B leo_readonly.py --self-test`，14/14；另以 AST 核对固定表的 18 项 SHA 全同上一批规格。该测试没有调用实际查档计划；未触碰 Leo 本机、正式号或真实旧档。真实同作业和 CAL 时序凭证的判级仍由另行可核证据决定。
