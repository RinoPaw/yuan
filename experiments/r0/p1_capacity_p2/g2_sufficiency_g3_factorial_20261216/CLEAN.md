# 3200fca 独立干净检出｜15:27 批次

**P2 HOLD、R1–R4 空，A 无新输入停审。** 只固定 Git、纸面静态及纯合成夹具；不读动正式 32，不做实际隔离、封存、真实计划或 G1/G2/G3，不改机制、旧 FAIL/PASS-COND 或阴性。

- **检出。** 新 Git 目录取当时 main，钉定 `3200fca7820d3b2689b5159377a22c9a08af7949` 并 detached 稀疏检出 P2。父 `98bc38961bbb732697c5b4f7d091881379a8127a`、全仓树 `171b211ce8a84d23f5adcd390e4fd738215f296f`、P2 树 `99b510fd3a3196c89af08c7f0e53a1096af6dc53`，P2 392 跟踪文件，前后干净。旧 **213/213** ＋[新组](../g2_threeproof_g3_ablation_20261216/SHA256SUMS) **10/10** ＝ **223/223 清单项**；新清单自身 SHA-256 `f7311da9d70ee48c65601df58204c14905db18f22501dce94923a2408a237542`。提交仅新增 8 Markdown、2 Python、1 清单，不改冻结协议、候选或旧合成源件。不是 392 个文件的逐项原始取证。
- **[G2 三证](../g2_threeproof_g3_ablation_20261216/G2.md)。** 独立按字面投影复算，删载体/连续段 C、来源 M、原生窗 T 中任一项后，两对照各余下信息一致，但该联合读数分别是 1/0。独立实收 6+ 全窗采集可保住两条；若先用出生窗筛，固定 s=5 可变 0/1。这不要求三个物理传感器；若同一原账带有连续性或入口的代理信息，便不能当“删掉”。静态验证不证明真实观察器不泄漏、材料标签不改动力学，也不替代直接使能的等效末环比较。
- **[观察器](../g2_threeproof_g3_ablation_20261216/OBSERVER.md)。** 原静态块及独立 64 构型／15 对复算，原生 `1/1/1` 对视觉 `3/2/2`；六位边际均 .1 且逐对独立时，固定全错概率 w∈[0,.01] 的任一错锐界 `[.45+10w,.54+w]`，w=0/.005/.01 两端均复现。不能独立拼接任一错与全错的边际端点。把框数错当唯一错误会漏同件错接，不可据此给实测偏差或通过判门。
- **[G3](../g2_threeproof_g3_ablation_20261216/G3.md)：纸面 12/12，零跳过。** 五个 00/01/10/11 产物表、对比、双撤解释及来源分类通过；证实跨臂或重置断轨拒连接，不知道中段保 UNKNOWN，共同端点缺失 NA_STRUCTURAL，无法单独撤作用或等供料记 BLOCKED。两种均能替代时 00 无产并不证其各自必要；有晚用也不直接证明同一历史回边。文献附静态表也通过，未运行任何真实模型或给实验阳性。
- **[索引凭证](../g2_threeproof_g3_ablation_20261216/INDEX_QA.md) 7/7，Leo 旧补测 4/4，均零跳过。** 索引合成核逐文审查与整代批准分离，错代同计数（即使标签重填）、非权威锁、过期令牌及回退后重用父指针均停。仅内存符号夹具，不代表生产分布式锁、发布回执、真实 OCR 质检或正式库变动。Leo 测试只写新临时夹具，旧 14 未重跑，没传实际计划或访问本机/Windows，没发问法或作源绑定。
- **差异与外部范围。** 清单和输出无差异。另有一处不影响计算的文档节锚：[旧观察器复核](../g2_threeproof_g3_ablation_20261216/OBSERVER.md) 的“前轮正反索引”指向 98bc389 目录下的正文文件；章节“逐帧总数对，事件和同件链仍可错”的[正确对象](../g2_identification_g3_rehearsal_20261216/OBSERVER.md#1-逐帧总数对事件和同件链仍可错)在更早目录。保留旧字节，仅在此纠正定位。[上一轮 OCR](../g2_threeproof_g3_ablation_20261216/CATALOGUE.md)只是 Git 已归档的局部指标；296/303 字符各 1 编辑的 **0.34%/0.33%** 算术正确，不重做抄样、OCR 或完整页验收。当前正式库现场另查。A 没有新裁定、原件、入口变化或实质反例，不复审或执行。

## 复现命令

Git 2.56.1、Python 3.12.16、Bash 5.2.37。实际先取当时 main 再钉定；下例直接取同一提交。第二、第三段从检出的 P2 目录运行，只有 Leo 测试写合成临时文件。

```bash
set -euo pipefail
W=$(mktemp -d "$PWD/clean-3200fca.XXXXXXXX")
SHA=3200fca7820d3b2689b5159377a22c9a08af7949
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
D=g2_threeproof_g3_ablation_20261216
test "$(git rev-parse HEAD)" = 3200fca7820d3b2689b5159377a22c9a08af7949
test -z "$(git branch --show-current)"
test -z "$(git status --porcelain --untracked-files=all)"
test -z "$(git diff --name-only HEAD^ HEAD -- PROTOCOL.md calibration_v04/PROTOCOL.md engineering_v01/PROTOCOL.md G2_CANDIDATE_V01_FROZEN.md p2_closeout_review_20261216/leo_readonly.py g2_observer_classification_20261216/test_leo_extra.py)"
for d in p2_evidence_route_20261216 p2_bias_independence_20261216 p2_decision_audit_20261216 p2_review_20261216 p2_followup_20261216; do
    (cd "$d"; printf '%s ' "$d"; sha256sum -c --strict SHA256SUMS | wc -l)
done
sha256sum -c --strict p2_decision_20261216/SHA256SUMS | wc -l
for d in p2_first_hit_usage_20261216 p2_exact_review_20261216 p2_scope_and_sharpness_20261216 p2_evidence_boundaries_20261216 p2_evidence_owners_20261216 p2_receipt_and_tail_20261216 p2_minimal_close_20261216 p2_parent_intake_20261216 p2_precommit_and_receipt_20261216 p2_custody_and_runtime_20261216 p2_entry_decision_20261216 p2_gate_interpretation_20261216 p2_entry_signoff_20261216 p2_closeout_review_20261216 g2_observer_classification_20261216 g2_adversarial_g3_spec_20261216 g2_material_and_observer_20261216 g2_identification_g3_rehearsal_20261216 g2_midsegment_g3_scaffold_20261216 "$D"; do
    (cd "$d"; printf '%s ' "$d"; sha256sum -c --strict SHA256SUMS | wc -l; sha256sum SHA256SUMS)
done
awk '/^```python$/{f=1;next} /^```$/{f=0} f' "$D/OBSERVER.md" | python3 -I -B
test -z "$(git status --porcelain --untracked-files=all)"
awk '/^~~~python$/{f=1;next} /^~~~$/{f=0} f' "$D/READING.md" | python3 -I -B
python3 -I -B - <<'PY'
from pathlib import Path
from itertools import combinations,product
from math import comb
from fractions import Fraction as F
import hashlib,re
D=Path("g2_threeproof_g3_ablation_20261216")
# C=identity+segment, M=declared source class, T=(t,s,H,h).
def expected(claim, record):
    c,m,T=record
    t,s,H,h=T
    return int(c=="same_new_segment" and m==claim and t<=H-h and t<s<=t+h)
pairs=[
    (0,"old",(("same_new_segment","old",(1,6,11,5)),("other_old_segment","old",(1,6,11,5)))),
    (1,"entry_F",(("same_new_segment","entry_F",(6,7,9,2)),("same_new_segment","initial_F",(6,7,9,2)))),
    (2,"old",(("same_new_segment","old",(2,5,8,3)),("same_new_segment","old",(2,6,8,3)))),
]
for j,claim,(p,n) in pairs:
    assert p[:j]+p[j+1:]==n[:j]+n[j+1:]
    assert (expected(claim,p),expected(claim,n))==(1,0)
    assert p[j]!=n[j]
# Abstract acceptance logger invariant vs a birth-window-filtered variant.
assert [int(any(t<s<=t+3 for t in births)) for s,births in [(5,()),(5,(4,))]]==[0,1]
assert [int(1<=s<=8) for s in (5,5)]==[1,1]
# Compare atom-level pair probabilities and both extrema when the all-error tail is fixed.
atoms=list(product((0,1),repeat=6))
for w in (F(0),F(1,200),F(1,100)):
    mass_pairs=F(3,20)-15*w
    for x,q in [(2,F(45,100)+10*w),(5,F(54,100)+w)]:
        u=mass_pairs/comb(x,2); p1=F(3,5)-6*w-x*u; p0=1-w-u-p1
        size={0:p0,1:p1,x:u,6:w}
        weight=[F(size.get(sum(a),0),comb(6,sum(a))) for a in atoms]
        assert sum(weight)==1 and min(weight)>=0
        assert (1-weight[0],weight[-1])==(q,w)
        for i,j in combinations(range(6),2):
            assert sum(v for a,v in zip(atoms,weight) if a[i] and a[j])==F(1,100)
        for i in range(6):
            assert sum(v for a,v in zip(atoms,weight) if a[i])==F(1,10)
assert F(100,296)>F(33,100) and round(F(100,296),2)==F(34,100)
assert round(F(100,303),2)==F(33,100)
for file,tokens in {
    "README.md":("R1–R4 空","无新输入不重审 A","不发文献编号"),
    "G2.md":("NA_STRUCTURAL","BLOCKED","STATIC_NEGATIVE","execute=false","H 内全量 D6"),
    "G3.md":("NA_STRUCTURAL","BLOCKED","UNKNOWN","不签收 G3","A 不复审"),
    "OBSERVER.md":("必须停判","NA_STRUCTURAL","45 + 10w"),
    "CATALOGUE.md":("页 6/9 都未完成","16,616→16,616")
}.items():
    assert all(t in (D/file).read_text() for t in tokens),file
for name,want in [
    ("test_g3_arms.py","086e319b1993a689b5495c79425e043ad1cb85d74c8936b3b84b69218a023cc2"),
    ("test_index_receipts.py","7395921ef9e3179e8eb806b78a79c3bab760850e4c2c64850655d89df819346a")
]:
    assert hashlib.sha256((D/name).read_bytes()).hexdigest()==want,name
for f in D.glob("*.md"):
    for url in re.findall(r'\]\(([^)]+)\)',f.read_text()):
        assert url.startswith(("http","#")) or (f.parent/url.partition("#")[0]).exists(),(f,url)
wrong="../g2_midsegment_g3_scaffold_20261216/OBSERVER.md#1-逐帧总数对事件和同件链仍可错"
assert wrong in (D/"OBSERVER.md").read_text()
heading="## 1. 逐帧总数对，事件和同件链仍可错"
assert heading not in Path("g2_midsegment_g3_scaffold_20261216/OBSERVER.md").read_text()
assert heading in Path("g2_identification_g3_rehearsal_20261216/OBSERVER.md").read_text()
print("three proof deletions, logger toy, all 64 atoms/15 pair tables, archived OCR ratios; 1 known heading mismatch")
PY
test -z "$(git status --porcelain --untracked-files=all)"
```

```bash
set -euo pipefail
D=g2_threeproof_g3_ablation_20261216
python3 -I -B "$D/test_g3_arms.py"
python3 -I -B "$D/test_index_receipts.py"
TMPDIR=/tmp python3 -I -B g2_observer_classification_20261216/test_leo_extra.py p2_closeout_review_20261216/leo_readonly.py
test -z "$(git status --porcelain --untracked-files=all)"
```
