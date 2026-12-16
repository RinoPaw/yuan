# 70e667b 独立干净检出｜14:58 批次

**P2 HOLD、R1–R4 空，A 无新增输入继续停审。** 仅固定 Git、纸面静态和原有四项 Leo 合成补测；不读、不动正式 32，不执行实际计划、隔离或封存，不启动 G1/G2/G3，不改物理、旧 FAIL/PASS-COND 或阴性。

- **检出。** 从新 Git 目录取当时 main 再钉完整提交 `70e667b9fee9a858286237f92a98b7e2a846d7d5`，detached 稀疏检出 P2。父 `edc61dfb2567a76498ef351456c6a4c8820191f1`，全仓树 `f268b4c5d7c885aca8fd2c99dc96c58273ed7e83`、P2 树 `0bf12ea70127869ccdc607a67d1bc1a1e4d19573`；P2 跟踪文件 361，前后干净。旧 **187/187**、[新组](../g2_material_and_observer_20261216/SHA256SUMS) **8/8**，合计 **195/195 清单项**；新清单自身 SHA-256 `0f9fea6e2cfe0dc06b934b202d4af8e123ea4943424f958ae6aa4fd6d4f59aa9`。提交只新增 8 份 Markdown 加 1 清单，冻结协议、G2 候选和两份 Leo 源件未变。清单通过对应这些归档字节，不等于全部 361 个文件或科学门通过。
- **[观察器](../g2_material_and_observer_20261216/OBSERVER.md)。** 原静态块通过，独立复算六帧五组的净差 `0,3,2,5,0`、对象错 `0,3,2,5,6`；抵消组帧帧总数相同仍有 3 FP 和 3 FN，精确率与召回率均为 3/4。出生迟报 3 帧可得事件 TP=0、FP=FN=1；不能把“最后看到”改为按时命中。部分识别区间 [9,14]、等概率抽两窗校正值 52/54/48/48/42/44（均值 48）复现；是给定真值的夹具，不是原生误报率或自动校正许可证。
- **[G2](../g2_material_and_observer_20261216/G2.md)／[G3](../g2_material_and_observer_20261216/G3.md)／[Beer 阅读](../g2_material_and_observer_20261216/READING.md)。** 原生参考账字面吻合 `ΔM=X_M, ΔF=X_F−C, ΔW=X_W+C, ΔA=C+S, ΔB=成−拆`，区域穿越与反应分别留账。纸面甲乙虽均两次出生段／两次真用且 ΔM=0，分别为一个载体复活或两个不同来源载体；用途聚合都为 1 仍可 FP=FN=1。G3 的内生、脚手架在 `y=s` 下读数相同，打破绑定只是区分纸面模型；也不把跨母史双向汇总当同一历史返向再生。Beer 归档静态块复现留存/换代 `(2,0,0)/(0,2,2)` 同净差、同出生集合可有离异来源。没有运行格点、损伤或闭合动力学，没有新 G2 或 G3 阳性，旧 STATIC_NEGATIVE 保留；断档仍 UNKNOWN、不可比端点 NA_STRUCTURAL。
- **Leo：仅四项旧补充合成夹具。** checker SHA `d3a1beb9416a0424713277acfba1580bb48caa3a67147661e3f67be184924ff0`、合成测试 SHA `4cae4ce25fcbc13fff09845e87263bb274efa8c8323b7a558a1aa7bfc84bbedd`。云端临时范围实际 **4/4，零跳过**：拒读同字节符号链接；权限拒绝不等于缺失；错名称不认同指纹；不同名称的同指纹与 ZIP 重名分开。旧 14 没重跑，未访问实际计划或本机/Windows，未发送问法或运行结果，不构成实际证物绑定。
- **A 停点与索引范围。** 本轮没有新增裁定、实际隔离原件、入口变化或可推翻旧判的反例；不重新审同一输入或当作裁定/执行。Git 只核上一轮[索引记录](../g2_material_and_observer_20261216/CATALOGUE.md)的归档字节与算术：5,585 词框、低信心阈触发 PDF 页 3/4/5/8/11；#319/#320 暂存原生层 24+12=36 页，均不计正式正文块。#329 空号记录不能当已分配。现场权威查询另证；本检查不重跑 OCR、未发布索引、未重核许可，也不由检查结果提高旧判级。

## 命令

Git 2.56.1、Python 3.12.16、Bash 5.2.37。实际先取当时 main；下面改成直接取相同完整提交以便独立复现。第二段从检出的 P2 目录运行，第三段只使用临时合成。

```bash
set -euo pipefail
W=$(mktemp -d "$PWD/clean-70e667b.XXXXXXXX")
SHA=70e667b9fee9a858286237f92a98b7e2a846d7d5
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
D=g2_material_and_observer_20261216
test "$(git rev-parse HEAD)" = 70e667b9fee9a858286237f92a98b7e2a846d7d5
test -z "$(git branch --show-current)"
test -z "$(git status --porcelain --untracked-files=all)"
test -z "$(git diff --name-only HEAD^ HEAD -- PROTOCOL.md calibration_v04/PROTOCOL.md engineering_v01/PROTOCOL.md G2_CANDIDATE_V01_FROZEN.md p2_closeout_review_20261216/leo_readonly.py g2_observer_classification_20261216/test_leo_extra.py)"
for d in p2_evidence_route_20261216 p2_bias_independence_20261216 p2_decision_audit_20261216 p2_review_20261216 p2_followup_20261216; do
    (cd "$d"; printf '%s ' "$d"; sha256sum -c --strict SHA256SUMS | wc -l)
done
sha256sum -c --strict p2_decision_20261216/SHA256SUMS | wc -l
for d in p2_first_hit_usage_20261216 p2_exact_review_20261216 p2_scope_and_sharpness_20261216 p2_evidence_boundaries_20261216 p2_evidence_owners_20261216 p2_receipt_and_tail_20261216 p2_minimal_close_20261216 p2_parent_intake_20261216 p2_precommit_and_receipt_20261216 p2_custody_and_runtime_20261216 p2_entry_decision_20261216 p2_gate_interpretation_20261216 p2_entry_signoff_20261216 p2_closeout_review_20261216 g2_observer_classification_20261216 g2_adversarial_g3_spec_20261216 "$D"; do
    (cd "$d"; printf '%s ' "$d"; sha256sum -c --strict SHA256SUMS | wc -l; sha256sum SHA256SUMS)
done
awk '/^```python$/{f=1;next} /^```$/{f=0} f' "$D/OBSERVER.md" | python3 -I -B
test -z "$(git status --porcelain --untracked-files=all)"
awk '/^~~~python$/{f=1;next} /^~~~$/{f=0} f' "$D/READING.md" | python3 -I -B
python3 -I -B - <<'PY'
from pathlib import Path
from fractions import Fraction as F
import hashlib,re
D=Path("g2_material_and_observer_20261216")
S=(12,15,14,17,12); L=(12,)*5; FP=(0,3,2,5,3); FN=(0,0,0,0,3)
assert tuple(s-l for s,l in zip(S,L))==tuple(p-n for p,n in zip(FP,FN))==(0,3,2,5,0)
assert tuple(p+n for p,n in zip(FP,FN))==(0,3,2,5,6)
assert tuple((F(s-p,s),F(l-n,l)) for s,l,p,n in zip(S,L,FP,FN))==((1,1),(F(4,5),1),(F(6,7),1),(F(12,17),1),(F(3,4),F(3,4)))
# Models of counts only; these do not implement any dynamics/proposal/acceptance rule.
def ledger(xs,c,s,birth,death):
    x_m,x_f,x_w=xs
    return (x_m,x_f-c,x_w+c,c+s,birth-death)
def material_account(birth, use, in_out):
    births=len(birth); carriers=len(set(birth))
    return ((births,len(use),0,*ledger((in_out-in_out,0,0),0,1,2,1)),(carriers,births-carriers,in_out,in_out))
assert material_account(("x","x"),("u1","u2"),0)==((2,2,0,0,0,0,1,1),(1,1,0,0))
assert material_account(("x","y"),("u1","u2"),1)==((2,2,0,0,0,0,1,1),(2,0,1,1))
truth={("x","t_x")}; report={("y","t_z")}
assert len(truth)==len(report)==1 and len(report-truth)==len(truth-report)==1
ys=((1,1),(0,0),(1,0),(0,1))
assert [y for y,s in ys]==[1,0,1,0] and [s for y,s in ys]==[1,0,0,1]
assert all(y==s for y,s in ys[:2]) and all(y!=s for y,s in ys[2:])
assert ledger((0,0,0),1,-1,3,1)==(0,-1,1,0,2)
native=Path("native_engineering_20261216/v2/l8_reference.hpp").read_text()
assert all(k in native for k in ("V d{X[0],X[1]-C,X[2]+C,C+S}", "cross2[z]+reaction2[z]", "now.B-init.B==birth-death"))
pages=[(383,16),(671,19),(494,45),(489,40),(530,42),(507,19),(692,9),(22,3),(651,11),(669,5),(477,32)]
assert sum(n for n,_ in pages)==5585 and [i for i,(n,k) in enumerate(pages,1) if F(k,n)>F(1,20)]==[3,4,5,8,11]
assert 291+17+19+1==328 and 24+12==36
assert all(t in (D/"G2.md").read_text() for t in ("NA_STRUCTURAL","UNKNOWN","STATIC_NEGATIVE","execute=false"))
assert "至少一慢一快" in (D/"G3.md").read_text()
assert "execute=false" in (D/"G3.md").read_text() and "父入口 A 无新输入继续停审" in (D/"G3.md").read_text()
assert all(t in (D/"README.md").read_text() for t in ("A 无新输入停审","R1–R4 留空","不执行隔离或封存","不发新文献编号"))
for f,w in [("p2_closeout_review_20261216/leo_readonly.py","d3a1beb9416a0424713277acfba1580bb48caa3a67147661e3f67be184924ff0"),
            ("g2_observer_classification_20261216/test_leo_extra.py","4cae4ce25fcbc13fff09845e87263bb274efa8c8323b7a558a1aa7bfc84bbedd")]:
    assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==w
for f in D.glob("*.md"):
    for url in re.findall(r'\]\(([^)]+)\)',f.read_text()):
        assert url.startswith(("http","#")) or (f.parent/url.partition("#")[0]).exists(),(f,url)
print("ledger and role-accounting toys, frame/event mismatch, confounded G3, recorded OCR arithmetic and archive scopes: OK")
PY
test -z "$(git status --porcelain --untracked-files=all)"
```

```bash
TMPDIR=/tmp python3 -I -B g2_observer_classification_20261216/test_leo_extra.py p2_closeout_review_20261216/leo_readonly.py
test -z "$(git status --porcelain --untracked-files=all)"
```
