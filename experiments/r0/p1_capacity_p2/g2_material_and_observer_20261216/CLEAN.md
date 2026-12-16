# edc61df 独立干净检出｜14:46 批次

**P2 HOLD、R1–R4 空，A 同输入停审。** 本轮仅固定 Git、纸面观察器和旧 Leo 补充合成夹具，不读正式 32、不跑实物计划、不启 G1/G2/G3，不修改物理、旧 FAIL/PASS-COND 或阴性。

- **检出与条目。** 新 Git 目录抓当时 `main` 后核完整提交 `edc61dfb2567a76498ef351456c6a4c8820191f1`，detached 稀疏取 P2。父 `667627be7260045fb6b96a2b2efe5378474b8352`，全仓树 `5718db6016f71f48b94fabc1e0f347076aac2571`、P2 树 `e7fc83c59cdc5cd6febfd910e4679a23912fee97`；P2 352 个跟踪文件，前后干净。旧二十一组 **179/179**、[新组](../g2_adversarial_g3_spec_20261216/SHA256SUMS) **8/8**，合计 **187/187 清单项**；新清单自身 SHA-256 `8905411f08f2759799123d511176f938607b5f59597f642a0788cf04cb28b6a4`。新增 8 份 Markdown＋1 清单；父/CAL/工程协议、冻结 G2 候选及两份 Leo 源件未变。清单和合成输出未见差异；不是重新判旧证据。
- **[合成观察器](../g2_adversarial_g3_spec_20261216/OBSERVER.md)。** 原静态块五组逐行复现：真实 12 个体·帧，死壳 D 净 +3，双框 K 净 +2，D+K 净 +5（每帧 +5/6；相对 +5/12≈41.7%）。D+M 总量净 0 仍有 3 假活与 3 漏检，末帧首次可见的后续“仍见”删失，不补 0。D+K 的形态假真用 2 对物理真 1；真实双体正对照用同样可见框轨迹却有真实 (2,2)。仅为有指定真值的离线夹具；没有实测误报率，也不说明两个形状一定同一或不同个体。
- **[G2](../g2_adversarial_g3_spec_20261216/G2.md)／[G3](../g2_adversarial_g3_spec_20261216/G3.md) 静态范围。** 真生产、较晚同件真用、匹配前态下的直接使能和同一历史的多约束再生各需独立证据。N/D6/J 分记，断轨保留已证物理票但归属可 UNKNOWN；不可比参照 NA_STRUCTURAL，不填零。G3 仍是 `execute=false` 规格，要原生有向生成边、跨实例同史接替、两尺度和预锁描述审计；图有环、留存、不同史拼接或真实用途均不补回边，旧 STATIC_NEGATIVE 原样留。未运行这些因果纸面反例对应的引擎试验。
- **旧 Leo 仅四项合成补测。** 固定 checker SHA-256 `d3a1beb9416a0424713277acfba1580bb48caa3a67147661e3f67be184924ff0`，旧补测文件 `4cae4ce25fcbc13fff09845e87263bb274efa8c8323b7a558a1aa7bfc84bbedd` 均对上。云端 POSIX 临时夹具实际 **4/4 OK，零跳过**；同字节链接拒读、权限拒绝不当查无、同指纹错名称不认命中、相同指纹的不同名称和重复 ZIP 成员分开。旧 14 未重跑；未传实物 JSON、未查本机/Windows 或外发，不证明实物来源绑定。
- **A 和目录范围。** 本轮没有新裁定、真实隔离原件、实际入口变化或推翻旧判的反例，既有 A 判断不重审。固定 Git 的[目录/OCR 记录](../g2_adversarial_g3_spec_20261216/CATALOGUE.md)只核归档声明；权威库现场另核，不在本干净检出中重做 OCR、PDF 下载或索引更新。源论文数字人工生命类比和文本覆盖不提升任何实验判级。

## 复现命令

Git 2.56.1、Python 3.12.16、Bash。实际先取当时 `main` 再钉提交；下列第一段直接抓完整号以便以后复现。第二段源件与静态代码；末段仅允许在云端临时合成范围写夹具，不接受实物计划。

```bash
set -euo pipefail
W=$(mktemp -d "$PWD/clean-edc61.XXXXXXXX")
SHA=edc61dfb2567a76498ef351456c6a4c8820191f1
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
D=g2_adversarial_g3_spec_20261216
test "$(git rev-parse HEAD)" = edc61dfb2567a76498ef351456c6a4c8820191f1
test -z "$(git branch --show-current)"
test -z "$(git status --porcelain --untracked-files=all)"
test -z "$(git diff --name-only HEAD^ HEAD -- PROTOCOL.md calibration_v04/PROTOCOL.md engineering_v01/PROTOCOL.md G2_CANDIDATE_V01_FROZEN.md p2_closeout_review_20261216/leo_readonly.py g2_observer_classification_20261216/test_leo_extra.py)"
for d in p2_evidence_route_20261216 p2_bias_independence_20261216 p2_decision_audit_20261216 p2_review_20261216 p2_followup_20261216; do
    (cd "$d"; printf '%s ' "$d"; sha256sum -c --strict SHA256SUMS | wc -l)
done
sha256sum -c --strict p2_decision_20261216/SHA256SUMS | wc -l
for d in p2_first_hit_usage_20261216 p2_exact_review_20261216 p2_scope_and_sharpness_20261216 p2_evidence_boundaries_20261216 p2_evidence_owners_20261216 p2_receipt_and_tail_20261216 p2_minimal_close_20261216 p2_parent_intake_20261216 p2_precommit_and_receipt_20261216 p2_custody_and_runtime_20261216 p2_entry_decision_20261216 p2_gate_interpretation_20261216 p2_entry_signoff_20261216 p2_closeout_review_20261216 g2_observer_classification_20261216 "$D"; do
    (cd "$d"; printf '%s ' "$d"; sha256sum -c --strict SHA256SUMS | wc -l; sha256sum SHA256SUMS)
done
awk '/^```python$/{f=1;next} /^```$/{f=0} f' "$D/OBSERVER.md" | python3 -I -B
test -z "$(git status --porcelain --untracked-files=all)"
python3 -I -B - <<'PY'
from pathlib import Path
import hashlib,re
from fractions import Fraction as F
D=Path("g2_adversarial_g3_spec_20261216")
rows=[(2,2,2,2,2,2),(2,2,3,3,3,2),(2,2,2,3,3,2),(2,2,3,4,4,2),(2,2,2,2,2,2)]
true=12
assert [sum(row)-true for row in rows]==[0,3,2,5,0]
assert F(sum(rows[3])-true,6)==F(5,6) and F(sum(rows[3])-true,true)==F(5,12)
assert rows[0]==rows[4] and 3-3==0  # dead shells and real misses cancel in the total
assert sum(max(0,b-a) for a,b in zip(rows[0],rows[0][1:]))==0
assert all(t in (D/"G3.md").read_text() for t in ("execute=false","同一持续历史","八格翻转","不重审同批 A"))
assert all(t in (D/"G2.md").read_text() for t in ("NA_STRUCTURAL","UNKNOWN","STATIC_NEGATIVE","分别"))
for f,w in [("p2_closeout_review_20261216/leo_readonly.py","d3a1beb9416a0424713277acfba1580bb48caa3a67147661e3f67be184924ff0"),
          ("g2_observer_classification_20261216/test_leo_extra.py","4cae4ce25fcbc13fff09845e87263bb274efa8c8323b7a558a1aa7bfc84bbedd")]:
    assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==w
for f in D.glob("*.md"):
    for l in re.findall(r'\]\(([^)]+)\)',f.read_text()):
        assert l.startswith(("http","#")) or (f.parent/l.partition("#")[0]).exists(),(f,l)
print("aggregate cancellation is not unbiased; G2/G3 design only; old checker and supplement unchanged")
PY
test -z "$(git status --porcelain --untracked-files=all)"
```

```bash
TMPDIR=/tmp python3 -I -B g2_observer_classification_20261216/test_leo_extra.py p2_closeout_review_20261216/leo_readonly.py
test -z "$(git status --porcelain --untracked-files=all)"
```

本轮新的 [观察器逐项度量](OBSERVER.md) 静态夹具另跑通过；空号查询和全页 OCR／内存 FTS 来自 [权威库现场](CATALOGUE.md)，不是本节 Git 证据。11 页临时生成候选不等于完整人工验收，#329 建议不等于已发号。已确备的真实原件、明确裁定或新的具体反例才重开受影响项；继续停止对 A、既有数值、已审回执及无新增原件的重复查档。
