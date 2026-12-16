# 2ccf6de 独立干净检出｜15:06 批次

**P2 HOLD，R1–R4 空，A 无新输入继续停审。** 本轮固定 Git、离线纸面复算及两组纯合成夹具；不读或动正式 32，不执行真实计划、隔离、封存，不启 G1/G2/G3，不改物理或旧 FAIL/PASS-COND 与阴性。

- **检出。** 新 Git 目录取当时 main，钉 `2ccf6de1a8cd7318adbd9aca2b482f222304c842` 后 detached 稀疏检出 P2，前后干净。父 `70e667b9fee9a858286237f92a98b7e2a846d7d5`、全仓树 `1e8f508b6afde9b0388b82b7f324f4b0e6f41e56`、P2 树 `2b19d6f60f4c9cc8cf673f50962e02ab42a34402`，P2 跟踪文件 371。旧 **195/195** 加[新组](../g2_identification_g3_rehearsal_20261216/SHA256SUMS) **9/9**，合计 **204/204 清单项匹配**。新清单自身 SHA-256 `36059a8ea71c303db5353ef4a378cde56c31cec1a38562b66bec573b714b1d94`。父差异仅新增 8 Markdown、1 Python、1 清单；冻结协议、G2 候选、两份 Leo 源件未变。不是 371 项全部逐文件审校。
- **[G2](../g2_identification_g3_rehearsal_20261216/G2.md) 与[观察器](../g2_identification_g3_rehearsal_20261216/OBSERVER.md)。** 同窗的 2×2 标签换位与回路具同占位终点，取 a 位的旧／新来源却互换。仅为抽象合法空位移动核对，不证原生键接受、轨迹或 RNG。条件率的 `(E,J)=(1,1)/(2,2)` 两合规补全都等于 1，不能拆开各端造“锐下界” 1/2。观察器原静态块正常：两标签的同件错接、延迟区间跨窗、共模与互斥帧错均可复算；六帧同 .1 边际时 `P(任一错)` 可为 .1/.6，IID 的 .468559 不可替代。给定指定合成校准界，净偏差 −4 至 +6 pp、反推率 [0.10,0.225]；不当作阿原误差界或改判。NA_STRUCTURAL、UNKNOWN 与已证零仍分开。
- **[G3](../g2_identification_g3_rehearsal_20261216/G3.md) 与[阅读](../g2_identification_g3_rehearsal_20261216/READING.md)。** 独立实现纸面六种连接预期：同史同臂时序候选、跨史/臂/重置拒接、断段未决和外源不入内部边。Beer 阅读附带的三条符号史均有两个存活读数，生成来源分别为无、脚手架、双向候选，按原静态块复现。单向真用、跨史拼边、外源复位仍为负控；只核检测逻辑，没有审定生产依赖、跨周转时间尺度或实测闭合。原边一步开通新 A／另一具名边仍为 STATIC_NEGATIVE。
- **[索引整代夹具](../g2_identification_g3_rehearsal_20261216/INDEX_PLAN.md)。** 固定脚本 SHA `ec9f79e74637b1118a3bca491115a8e3cf27e546559775ec2f504b8f8d920d64`，阅读后在云端临时目录执行 **8/8，零跳过**。正例合成 328／305／305 切到 328／307／341，旧读者仍读旧代，回退复原；质检未决、重页漏页、源错、QA 回执无绑定、manifest/FTS 不一致及陈旧发布或回滚均被相应测试拒绝。脚本不收实际目录，没读取或改动真实 DB、PDF 或索引。合成切换不等于生产验收、崩溃耐久或真实 QA。
- **Leo 旧四项补测。** 固定 checker SHA `d3a1beb9416a0424713277acfba1580bb48caa3a67147661e3f67be184924ff0`、补测 SHA `4cae4ce25fcbc13fff09845e87263bb274efa8c8323b7a558a1aa7bfc84bbedd`，临时夹具 **4/4，零跳过**。旧 14 不重跑，不接触 Leo 实物 JSON、本机或原件，不以合成测试给真实回执。
- **A 和目录。** 没有新增 A 裁定、真实隔离证件、入口变化或新区分反例，不重审、审批或执行。[上一轮目录](../g2_identification_g3_rehearsal_20261216/CATALOGUE.md)只是 Git 内报告；权威库现场另查。合成结果不加到正式可搜数，不把图版/缩图、首屏或原生层当全文 QA，不占 #329。哈希与静态复算未见差异。

## 复现命令

Git 2.56.1、Python 3.12.16、SQLite 3.55.0、Bash 5.2.37。实际取当时 main；以下直接取钉定完整提交。第二段在检出的 P2 目录运行。第三段仅创建自有合成临时夹具，不传任何实际计划、外部目录或正式文献。

```bash
set -euo pipefail
W=$(mktemp -d "$PWD/clean-2ccf6de.XXXXXXXX")
SHA=2ccf6de1a8cd7318adbd9aca2b482f222304c842
P=experiments/r0/p1_capacity_p2
git init -q "$W/src"; cd "$W/src"
git remote add origin https://github.com/RinoPaw/yuan.git
git -c protocol.version=2 fetch --filter=blob:none --depth=2 --no-tags origin "$SHA"
git sparse-checkout init --no-cone
git sparse-checkout set --no-cone "/$P/"
git checkout --detach FETCH_HEAD
git rev-parse HEAD HEAD^ 'HEAD^{tree}' HEAD:"$P"
git ls-tree -r HEAD "$P" | wc -l
git diff --name-status HEAD^ HEAD
cd "$P"
```

```bash
set -euo pipefail
export GIT_OPTIONAL_LOCKS=0 GIT_NO_LAZY_FETCH=1
D=g2_identification_g3_rehearsal_20261216
test "$(git rev-parse HEAD)" = 2ccf6de1a8cd7318adbd9aca2b482f222304c842
test -z "$(git branch --show-current)"
test -z "$(git status --porcelain --untracked-files=all)"
test -z "$(git diff --name-only HEAD^ HEAD -- PROTOCOL.md calibration_v04/PROTOCOL.md engineering_v01/PROTOCOL.md G2_CANDIDATE_V01_FROZEN.md p2_closeout_review_20261216/leo_readonly.py g2_observer_classification_20261216/test_leo_extra.py)"
for d in p2_evidence_route_20261216 p2_bias_independence_20261216 p2_decision_audit_20261216 p2_review_20261216 p2_followup_20261216; do
    (cd "$d"; printf '%s ' "$d"; sha256sum -c --strict SHA256SUMS | wc -l)
done
sha256sum -c --strict p2_decision_20261216/SHA256SUMS | wc -l
for d in p2_first_hit_usage_20261216 p2_exact_review_20261216 p2_scope_and_sharpness_20261216 p2_evidence_boundaries_20261216 p2_evidence_owners_20261216 p2_receipt_and_tail_20261216 p2_minimal_close_20261216 p2_parent_intake_20261216 p2_precommit_and_receipt_20261216 p2_custody_and_runtime_20261216 p2_entry_decision_20261216 p2_gate_interpretation_20261216 p2_entry_signoff_20261216 p2_closeout_review_20261216 g2_observer_classification_20261216 g2_adversarial_g3_spec_20261216 g2_material_and_observer_20261216 "$D"; do
    (cd "$d"; printf '%s ' "$d"; sha256sum -c --strict SHA256SUMS | wc -l; sha256sum SHA256SUMS)
done
awk '/^```python$/{f=1;next} /^```$/{f=0} f' "$D/OBSERVER.md" | python3 -I -B
test -z "$(git status --porcelain --untracked-files=all)"
awk '/^~~~python$/{f=1;next} /^~~~$/{f=0} f' "$D/READING.md" | python3 -I -B
python3 -I -B - <<'PY'
from pathlib import Path
from fractions import Fraction as F
import hashlib,re
D=Path("g2_identification_g3_rehearsal_20261216")
# Abstract occupied/empty grid witness, no native calls, weights or RNG.
xy={"a":(1,2),"b":(0,2),"c":(1,3),"d":(0,3)}
def reassign(walk):
    at={"a":"x","b":"y"}
    for i,j in walk:
        assert sum(abs(a-b) for a,b in zip(xy[i],xy[j]))==1 and i in at and j not in at
        at[j]=at.pop(i)
    return at
swap=reassign([("a","c"),("b","a"),("c","d"),("d","b")])
loop=reassign([("a","c"),("c","d"),("d","c"),("c","a")])
assert set(swap)==set(loop)=={"a","b"} and (loop["a"],swap["a"])==("x","y")
assert {(e,F(j,e)) for e,j in [(1,1),(2,2)]}=={(1,1),(2,1)}
assert 1-F(9,10)**6==F(468559,10**6)
assert [(s*F(1,5)+f*F(4,5)-F(1,5)) for s,f in ((F(4,5),0),(F(9,10),F(1,10)))]==[F(-1,25),F(3,50)]
assert (F(18,100)-F(1,10))/F(4,5)==F(1,10)
assert F(18,100)/F(4,5)==F(9,40)
# Conditions layered for six types from the archived G3 design; not a G3 measurement.
def bind(same_history,same_arm,continuous,in_scope,before=True):
    if not same_history or not same_arm or continuous is False or not before:
        return "REJECT_JOIN"
    if continuous is None:
        return "UNKNOWN"
    return "CANDIDATE_JOIN" if in_scope else "EXTERNAL"
assert [bind(*x) for x in [(1,1,True,1),(0,1,True,1),(1,0,True,1),(1,1,False,1),(1,1,None,1),(1,1,True,0)]]==[
    "CANDIDATE_JOIN","REJECT_JOIN","REJECT_JOIN","REJECT_JOIN","UNKNOWN","EXTERNAL"]
for file, tokens in {
    "README.md":("R1–R4 空","A 无新输入停审","不发布正式索引"),
    "G2.md":("NA_STRUCTURAL","UNKNOWN","STATIC_NEGATIVE","execute=false","联合"),
    "G3.md":("不能把反事实臂的箭头接成本臂","父入口 A 无新输入停审","不启 G1/G2/G3"),
    "INDEX_PLAN.md":("绝非真实新增","已固定旧代","QA_RECEIPT_UNBOUND","ROLLBACK_POINTER_MOVED"),
    "CATALOGUE.md":("16,616→16,616","#329 SQLite 行数仍为 0")
}.items():
    assert all(x in (D/file).read_text() for x in tokens),file
for file,want in [
    (str(D/"test_index_stage.py"),"ec9f79e74637b1118a3bca491115a8e3cf27e546559775ec2f504b8f8d920d64"),
    ("p2_closeout_review_20261216/leo_readonly.py","d3a1beb9416a0424713277acfba1580bb48caa3a67147661e3f67be184924ff0"),
    ("g2_observer_classification_20261216/test_leo_extra.py","4cae4ce25fcbc13fff09845e87263bb274efa8c8323b7a558a1aa7bfc84bbedd")
]:
    assert hashlib.sha256(Path(file).read_bytes()).hexdigest()==want,file
for file in D.glob("*.md"):
    for url in re.findall(r'\]\(([^)]+)\)',file.read_text()):
        assert url.startswith(("http","#")) or (file.parent/url.partition("#")[0]).exists(),(file,url)
print("label-only 2x2 movement, coupled ratios, six G3 paper joins, archive scope: OK")
PY
test -z "$(git status --porcelain --untracked-files=all)"
```

```bash
set -euo pipefail
D=g2_identification_g3_rehearsal_20261216
TMPDIR=/tmp python3 -I -B "$D/test_index_stage.py"
TMPDIR=/tmp python3 -I -B g2_observer_classification_20261216/test_leo_extra.py p2_closeout_review_20261216/leo_readonly.py
python3 -I -B -c 'import sqlite3; print(sqlite3.sqlite_version)'
test -z "$(git status --porcelain --untracked-files=all)"
```

本轮新增的合成暂存补测另列于 [质量回执与并发隔离](INDEX_PLAN.md)，不加进固定 Git 的 204 条散列，也不能从其通过推真实发布合格。[权威库与 #181 逐页版面归档](CATALOGUE.md)另核；未发布、未占号。无新真实证件、输入或裁定继续停做 A、旧数值、既审回执与重复查档。
