# 98bc389 独立干净检出｜15:13 批次

**P2 HOLD、R1–R4 空，A 无新输入停审。** 固定 Git 和静态合成，并跑已有索引/Leo 夹具；不读动正式 32，不执行隔离、封存、实物计划或 G1/G2/G3，不修改机制、旧 FAIL/PASS-COND 或阴性。

- **检出、清单。** 新 Git 目录取当时 main，再钉 `98bc38961bbb732697c5b4f7d091881379a8127a`，detached 稀疏检出 P2。父 `2ccf6de1a8cd7318adbd9aca2b482f222304c842`，全仓树 `b364344a36f43ffa7a8fa71d8c6c89234bee7e37`，P2 树 `2aa43b96844d1fa681c8a2c0982efaad824adc61`，381 跟踪文件，前后干净。旧 **204/204** ＋ [新组](../g2_midsegment_g3_scaffold_20261216/SHA256SUMS) **9/9** ＝ **213/213 清单项**；新清单 SHA-256 `191610a3da0c6d1e2386fea8ccb5cd36ad968e84454781e8e64958bd99a3ccbf`。只新增 8 Markdown、1 Python、1 清单，未改父/CAL/工程协议、冻结 G2 候选、旧索引及两份 Leo 源件；不是对全部 381 文件或科学门签收。
- **[G2](../g2_midsegment_g3_scaffold_20261216/G2.md)／[观察器](../g2_midsegment_g3_scaffold_20261216/OBSERVER.md)。** G2 纸面复算：同终点 x 和同用票 s=5，x 或 y 的中途开关决定该真用属于自发重开还是原燃料段；t=2、h=3 时 s=5 合格、s=6 窗外。不能由单个中段票跨越未证后的换回或逆活；相等累计接受计数只有在同一连续且计数完整、单调无重置的原账才证区间无接受。观察器原静态块复现真实段/载体/真用段 `(1,1,1)` 与错接读数 `(3,2,2)`，每帧总数不变。六帧同边际 .1 且两两独立时，两个对称构造真达任一错的 [.45,.55] 两端、全错的 [0,.01] 两端；精确分数又复算。偏差界另要求 **错判蕴含某帧该类错误**；只把帧数错定义为 E 时构造 q=0 仍会错接，界不适用。IID 也不证错误与真值独立。
- **[G3](../g2_midsegment_g3_scaffold_20261216/G3.md)／[文献静态反例](../g2_midsegment_g3_scaffold_20261216/READING.md)。** 四格纸面输出独立对上 `1111/0111/0101`，原观测档共值不能判来源；外部读取 y 后代写 x 能与内生产生同读出。只在共同合法对照锁定、原生末环与来源可辨时可作比较，缺证 UNKNOWN 或 BLOCKED，反事实臂不得接本臂。三种修复来源的原静态块也复现同为 100 功能步；不能拿任务结果判新生或回边。没有运行原模型、阿原、真实重放，没给 G2/G3 阳性，旧 STATIC_NEGATIVE 不动。
- **[索引补测](../g2_midsegment_g3_scaffold_20261216/INDEX_PLAN.md)：9/9，零跳过。** 固定旧泵 SHA `ec9f79e74637b1118a3bca491115a8e3cf27e546559775ec2f504b8f8d920d64` 与补测 SHA `968cc47ed52bfe642be9c430a12004653dcfa5d36c7495e9465f7ac98f820bf4`。用自造 QA 证件和暂存代验证缺证、代/文本换版、原页未手审、审核别名、锁内漂移与切换后有条件回退。旧泵的协作锁不能保证对象不可变；补测的切后检查不能排除真实非协作读端曾见坏代，不等价于签名、生产权限、跨机器并发或掉电实证。旧 8 个测试未额外重跑；新套件只按固定源码加载合成测试泵。不接受实际库目录。
- **Leo 四项旧合成补测：4/4，零跳过。** checker SHA `d3a1beb9416a0424713277acfba1580bb48caa3a67147661e3f67be184924ff0`、测试 SHA `4cae4ce25fcbc13fff09845e87263bb274efa8c8323b7a558a1aa7bfc84bbedd`。旧 14 未重跑，无真实计划、本机/Windows、真回执或发送。
- **A、库现场。** 本轮无新裁定/实物隔离原件/入口变化/具体推翻反例，不审或执行 A。Git 只核[上轮现场报告](../g2_midsegment_g3_scaffold_20261216/CATALOGUE.md)归档，不把私库当前状态从 Git 或合成库推出来。独立现场另证，本任务未查扫描原页、出版许可或发布正文索引。复算和清单没有差异。

## 复现命令

Git 2.56.1、Python 3.12.16、SQLite 3.55.0、Bash 5.2.37。实际取当时 main，后钉完整码；下例直接抓该提交。第二段从 P2 目录运行，末段只写新建的合成临时夹具。

```bash
set -euo pipefail
W=$(mktemp -d "$PWD/clean-98bc389.XXXXXXXX")
SHA=98bc38961bbb732697c5b4f7d091881379a8127a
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
D=g2_midsegment_g3_scaffold_20261216
test "$(git rev-parse HEAD)" = 98bc38961bbb732697c5b4f7d091881379a8127a
test -z "$(git branch --show-current)"
test -z "$(git status --porcelain --untracked-files=all)"
test -z "$(git diff --name-only HEAD^ HEAD -- PROTOCOL.md calibration_v04/PROTOCOL.md engineering_v01/PROTOCOL.md G2_CANDIDATE_V01_FROZEN.md p2_closeout_review_20261216/leo_readonly.py g2_observer_classification_20261216/test_leo_extra.py)"
for d in p2_evidence_route_20261216 p2_bias_independence_20261216 p2_decision_audit_20261216 p2_review_20261216 p2_followup_20261216; do
    (cd "$d"; printf '%s ' "$d"; sha256sum -c --strict SHA256SUMS | wc -l)
done
sha256sum -c --strict p2_decision_20261216/SHA256SUMS | wc -l
for d in p2_first_hit_usage_20261216 p2_exact_review_20261216 p2_scope_and_sharpness_20261216 p2_evidence_boundaries_20261216 p2_evidence_owners_20261216 p2_receipt_and_tail_20261216 p2_minimal_close_20261216 p2_parent_intake_20261216 p2_precommit_and_receipt_20261216 p2_custody_and_runtime_20261216 p2_entry_decision_20261216 p2_gate_interpretation_20261216 p2_entry_signoff_20261216 p2_closeout_review_20261216 g2_observer_classification_20261216 g2_adversarial_g3_spec_20261216 g2_material_and_observer_20261216 g2_identification_g3_rehearsal_20261216 "$D"; do
    (cd "$d"; printf '%s ' "$d"; sha256sum -c --strict SHA256SUMS | wc -l; sha256sum SHA256SUMS)
done
awk '/^```python$/{f=1;next} /^```$/{f=0} f' "$D/OBSERVER.md" | python3 -I -B
test -z "$(git status --porcelain --untracked-files=all)"
awk '/^~~~python$/{f=1;next} /^~~~$/{f=0} f' "$D/READING.md" | python3 -I -B
python3 -I -B - <<'PY'
from pathlib import Path
from fractions import Fraction as F
from itertools import product
import hashlib,re
D=Path("g2_midsegment_g3_scaffold_20261216")
# Accepted-ticket symbols: same endpoint x and use tick, different prior active segment.
def use_x(cycle_target):
    opening={"x":(1,"fuel"),"y":(2,"spontaneous")}
    del opening[cycle_target] # tick 3
    opening[cycle_target]=(4,"spontaneous")
    t,origin=opening["x"]; s=5; h=4
    return t,origin,int(0<s-t<=h)
assert use_x("x")== (4,"spontaneous",1)
assert use_x("y")== (1,"fuel",1)
assert [int(0<s-2<=3) for s in (5,6)]==[1,0]
assert sum((1,0))==sum((0,1))==1
# G3 formal rows: all visible at y=s=1, no support assumed in physical world.
ys=list(product((0,1),repeat=2))
R=[[1 for y,s in ys],[int(y or s) for y,s in ys],[s for y,s in ys]]
assert R==[[1,1,1,1],[0,1,1,1],[0,1,0,1]]
assert len({r[-1] for r in R})==1 and len({tuple(r) for r in R})==3
assert [y for y,s in ys]==[int(bool(y)) for y,s in ys] # distinct external executor may read y
pi,p=F(1,5),F(1,10)
laws=[{0:F(55,100),1:F(30,100),2:F(15,100)},{0:F(45,100),1:F(54,100),6:F(1,100)}]
assert tuple(1-d[0] for d in laws)==(F(9,20),F(11,20))
assert all((sum(x*f for x,f in d.items())/6,sum(x*(x-1)*f for x,f in d.items())/30)==(p,p*p) for d in laws)
assert tuple(d.get(6,0) for d in laws)==(0,p*p)
q=1-(1-p)**6
assert -min(pi,q)==-pi and min(1-pi,q)==F(468559,10**6)
for file,tokens in {
    "README.md":("R1–R4 空","无新输入继续停审 A","不发布正式索引"),
    "G2.md":("NA_STRUCTURAL","BLOCKED","STATIC_NEGATIVE","execute=false","联合"),
    "G3.md":("本臂同一连续段","UNKNOWN","BLOCKED","不启 G1/G2/G3"),
    "OBSERVER.md":("Ŷ≠Y","帧间 IID 不等于错误与真值独立","推导根本不适用"),
    "INDEX_PLAN.md":("不证明","NO_INDEPENDENT_QA","不可变封存","POSTCHECK_POINTER_MOVED_NO_ROLLBACK"),
}.items():
    assert all(t in (D/file).read_text() for t in tokens),file
for file,want in [
    (str(D/"test_index_stage_extra.py"),"968cc47ed52bfe642be9c430a12004653dcfa5d36c7495e9465f7ac98f820bf4"),
    ("g2_identification_g3_rehearsal_20261216/test_index_stage.py","ec9f79e74637b1118a3bca491115a8e3cf27e546559775ec2f504b8f8d920d64"),
    ("p2_closeout_review_20261216/leo_readonly.py","d3a1beb9416a0424713277acfba1580bb48caa3a67147661e3f67be184924ff0"),
    ("g2_observer_classification_20261216/test_leo_extra.py","4cae4ce25fcbc13fff09845e87263bb274efa8c8323b7a558a1aa7bfc84bbedd")
]:
    assert hashlib.sha256(Path(file).read_bytes()).hexdigest()==want,file
for file in D.glob("*.md"):
    for url in re.findall(r'\]\(([^)]+)\)',file.read_text()):
        assert url.startswith(("http","#")) or (file.parent/url.partition("#")[0]).exists(),(file,url)
print("segment/time fixtures, causal control truth tables, pairwise sharp extrema, archive scope: OK")
PY
test -z "$(git status --porcelain --untracked-files=all)"
```

```bash
set -euo pipefail
D=g2_midsegment_g3_scaffold_20261216
TMPDIR=/tmp python3 -I -B "$D/test_index_stage_extra.py" g2_identification_g3_rehearsal_20261216/test_index_stage.py
TMPDIR=/tmp python3 -I -B g2_observer_classification_20261216/test_leo_extra.py p2_closeout_review_20261216/leo_readonly.py
python3 -I -B -c 'import sqlite3;print(sqlite3.sqlite_version)'
test -z "$(git status --porcelain --untracked-files=all)"
```
