# 932ca0f 独立干净检出｜14:21 批次

**P2 HOLD，A 未裁，R1–R4 留空。** 只读检出、纸面复算与云端临时合成自测。未用真实查档计划、未读正式 32 或 Leo 的本机、未实做回执验证、未启动动力学或 G1/G2；旧 FAIL/PASS-COND 与阴性不动。

- **检出与清单。** 全新 Git 目录取当时的 `main`，钉定 `932ca0ff58b18691cf6c90f96229b8d43d9006ce`，detached 稀疏取 P2。父 `397b5231b2e574613391fb3d41ed4148f292535d`、全仓树 `c582518ae2f126745e9fb467b7571eebac369b10`、P2 树 `1a3536775439920141fd7086c016531190276511`。333 个 P2 跟踪文件，前后干净。旧十九组 **160/160**、[新组](../p2_closeout_review_20261216/SHA256SUMS) **10/10**，合计 **170/170 条清单记录**；新清单自身 SHA-256 `bb4bec3f1374f93cd3cd22719b597ba3834a36ba0f1891346d83358a17863ad9`。新增 9 份 Markdown、1 份 Python 草案、1 份清单；父/CAL/工程协议无差异。未见与归档断言的结果差异。
- **[E4 残段](../p2_closeout_review_20261216/E4.md)。** 四票中先成后拆的六个日程给积分集合 {9,18,27}，前后态和成拆数可相同；分别遗漏任一中间锚，均还能构造积分不同的相容成对轨迹。这是纸面族内的可识别性边界，非真实 E4 的锚数下界。合法槽 6 与内格无效槽 4 可以耗同样数量的原字，未证明共享实际字流/库或历史 RNG。区间只在可信起止和覆盖锚齐时核本段，拒绝原案不恢复；不以局部值补完整 D。
- **[Sayama/evoloop](../p2_closeout_review_20261216/READING.md)。** 只复算四邻点演示中的剪枝轨迹：单环 **[4]** 保留，带一枝的真环 **[5,3,1,0]** 消失；论文寿命与代长的归一换算 **1.46 / 1.33**。没有运行作者模型或阿原，不把检测器漏报、形态寿命或存壳读作新生产、真用或 G2。
- **[只读脚本](../p2_closeout_review_20261216/LEO.md)。** 审源后仅运行 `--self-test`，云端 POSIX 临时合成夹具 **14/14 OK，零跳过**。测试覆盖固定条目、同名异版、查无/未查/权限/未知分别、拒绝目录与文件链接、ZIP 定点读、重复成员与预算；没有真实计划、Leo 设备、Windows 实测、实际日志谱系或原件查找。指纹相符只给版本候选，不保证生产路径安全、真实作业绑定或科学证据通过，不将合成通过写成上线批准。
- **[回执 9 案仅静态](../p2_closeout_review_20261216/ISOLATION.md)。** 表内 9 个主负向量读到 **7 REJECT、2 HOLD**；登记时间重叠是另列 HOLD 变体，基准与预检是另列正对照。这是规格与预期标签的静态计数，不是运行了签名验证器、不表示真实零交集。R3 只引用 E4 的固定 S、不应消费它；资格、前检、事后实际消费及签收不能互代。
- **外库另证。** Git 只核[目录记录](../p2_closeout_review_20261216/CATALOGUE.md)。[本轮权威库现场](CATALOGUE.md)另核 328 条无数字重漏、305 条正文可搜、16,616 块、本地已登记路径无断链；#181 需 OCR，#319/320 有原件但未入正文索引。#328 正文 `trace equivalence` 20、#298 PENDING。无外部 PDF/FTS 内容被当作 Git 派生结果，未改判级。

## 复现命令

Bash、Git 2.56.1、Python 3.12.16。实际先抓当时的 `main` 并断言目标提交，下面直接钉完整号以避主分支变动。先跑前两段，再可选第三段合成自测；第三段只在本机允许临时夹具创建时运行，绝不传真实 JSON 计划或根目录。

```bash
set -euo pipefail
W=$(mktemp -d "$PWD/clean-932ca.XXXXXXXX")
SHA=932ca0ff58b18691cf6c90f96229b8d43d9006ce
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
D=p2_closeout_review_20261216
test "$(git rev-parse HEAD)" = 932ca0ff58b18691cf6c90f96229b8d43d9006ce
test -z "$(git branch --show-current)"
test -z "$(git status --porcelain --untracked-files=all)"
test -z "$(git diff --name-only HEAD^ HEAD -- PROTOCOL.md calibration_v04/PROTOCOL.md engineering_v01/PROTOCOL.md)"
for d in p2_evidence_route_20261216 p2_bias_independence_20261216 p2_decision_audit_20261216 p2_review_20261216 p2_followup_20261216; do
    (cd "$d"; printf '%s ' "$d"; sha256sum -c --strict SHA256SUMS | wc -l)
done
sha256sum -c --strict p2_decision_20261216/SHA256SUMS | wc -l
for d in p2_first_hit_usage_20261216 p2_exact_review_20261216 p2_scope_and_sharpness_20261216 p2_evidence_boundaries_20261216 p2_evidence_owners_20261216 p2_receipt_and_tail_20261216 p2_minimal_close_20261216 p2_parent_intake_20261216 p2_precommit_and_receipt_20261216 p2_custody_and_runtime_20261216 p2_entry_decision_20261216 p2_gate_interpretation_20261216 p2_entry_signoff_20261216 "$D"; do
    (cd "$d"; printf '%s ' "$d"; sha256sum -c --strict SHA256SUMS | wc -l; sha256sum SHA256SUMS)
done
awk '/^```python$/{f=1;next} /^```$/{f=0} f' "$D/E4.md" | python3 -I -B
awk '/^~~~python$/{f=1;next} /^~~~$/{f=0} f' "$D/READING.md" | python3 -I -B
test -z "$(git status --porcelain --untracked-files=all)"
python3 -I -B - <<'PY'
from ast import parse,walk,FunctionDef
from collections import Counter
from itertools import combinations
from pathlib import Path
import re

d=Path("p2_closeout_review_20261216")
s=(d/"ISOLATION.md").read_text()
part=s.split("|案|实际合成变更|应拒原因与分类|",1)[1].split("正对照：",1)[0]
rows=[x for x in part.splitlines() if x.startswith("|") and not x.startswith("|---")]
first=[re.search(r'\*\*(REJECT|HOLD) / ([A-Z0-9_]+)\*\*',x).groups() for x in rows]
assert len(first)==9 and Counter(x[0] for x in first)=={"REJECT":7,"HOLD":2}
assert len({x[1] for x in first})==9
assert "HOLD / ORDER_UNPROVEN" in part
assert all(word in s for word in ("OBSERVED_ISOLATION_BINDING_ONLY","E4_BINDING_PRECHECK_ONLY","没有运行验证器"))
tree=parse((d/"leo_readonly.py").read_text())
assert sum(isinstance(n,FunctionDef) and n.name.startswith("test_") for n in walk(tree))==14
# Integer toy histories only; omission of each interior time can hide distinct dwell sums.
def proj(f,g):
    return tuple((int(f<=t<g),int(t>=f)+int(t>=g)) for t in range(5))
hist={pair:proj(*pair) for pair in combinations(range(1,5),2)}
for t in (1,2,3):
    assert any(all(a[j]==b[j] for j in range(5) if j!=t) and
               sum(x for x,_ in a[:-1])!=sum(x for x,_ in b[:-1])
               for a,b in combinations(hist.values(),2))
assert {9*sum(not x for x,_ in a[:-1]) for a in hist.values()}=={9,18,27}
for f in d.glob("*.md"):
    for l in re.findall(r'\]\(([^)]+)\)',f.read_text()):
        assert l.startswith(("http","#")) or (f.parent/l.partition("#")[0]).exists(),(f,l)
print("nine primary receipt vectors 7 REJECT/2 HOLD; additional overlap HOLD; no validator run")
PY
test -z "$(git status --porcelain --untracked-files=all)"
```

```bash
TMPDIR=/tmp python3 -I -B p2_closeout_review_20261216/leo_readonly.py --self-test
test -z "$(git status --porcelain --untracked-files=all)"
```
