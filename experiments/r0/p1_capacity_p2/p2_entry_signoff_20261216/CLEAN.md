# e2e4d24 独立干净检出｜14:04 批次

**P2 HOLD；S/G 仍是事前框架候选，R1–R4 在档空。** 仅静态核验和读档；未做真实名单比对、承诺、签收、外发或运行。正式 32、物理、G1/G2、旧 FAIL/PASS-COND 和阴性不动。

- **检出与清单。** 新 Git 目录抓取当时的主分支并钉定 `e2e4d249490e601a8173df9b344bbc61b035f00a` 后 detached 稀疏取 P2。父 `e40d1023943342aea31b5e39124d0ac5751aa86a`、全仓树 `2a5f6b6a4084cd07ff95fb5f8e0d53b3d3b78278`、P2 树 `cf7b67a91abdb4ac3b9be09f24a379c9ca972709`。工作区前后干净，P2 313 个跟踪文件。旧十七组 **144/144**、[新组](../p2_gate_interpretation_20261216/SHA256SUMS) **8/8**，合计 **152/152 个清单条目**；新清单自身 SHA-256 `9f48306286509f344c9aa6faca053ad039fcab4f61cc15fc7457b854cf7afba1`。仅新增 8 份 Markdown＋1 份清单，父/CAL/工程协议均不改。没有散列或静态结果差异。
- **[同锁 S/G](../p2_gate_interpretation_20261216/DECISION.md)。** A 只供选择分期受理结构；选 A 仍须真实独立事前锚，除唯一候选载荷 S，也锁放行解释 G。6 对原始物理与接受键逐字节一致，252 个检查点和 6 次独立回放齐，仍要明确权限的独立人签父范围新 E3。原始锚确有差异即 FAIL；漏项或权限待证是未判定；都停。终态同不能事后把第六对改为规范边等价或按 5/6；即便种子字节不变也改变谁可进入 E4。Rino 仍须后裁同一个 S、再冻实际子清单、另批 R4；不存在技术 PASS 自动放行。
- **[隔离、时序、实读分证](../p2_gate_interpretation_20261216/ISOLATION.md)。** 两个真正事前时戳不证唯一有效登记；相同路径和摘要陈述不证当时实读；换权威 F 版本、映射宽度、别名表或实际来源即拒其覆盖。受控比较只交 `PASS_ISOLATION_ONLY` 或 HOLD 及来源/规范化绑定，不证明独立随机根、无其他历史开发号冲突或获准用号。R3 引用 S 是约束后置选择，不实际用 E4 号。全是待交件设计，未读正式号、未盖章或封存。
- **[E4 缺段](../p2_gate_interpretation_20261216/E4.md)。** 四票纸面例复算前态积分 **27 vs 9**，两条路径端点与成拆数相同；不声称混入票号的滚动摘要或 RNG 检查点相同。完整、来源可信的区间岛只验本段逐接受和增量，不能回填前档或跨缺段接续哈希。只有两端独立可信的累计接受计数相同、且冻结核保证未接受不改物理时，才可判该段零接受并计算状态驻留；无行、同终态或同净账不足。接受流、同入口 RNG 或技术回放均不恢复真实拒绝键/抽值/实际耗字或历史前置。
- **[预注册小例](../p2_gate_interpretation_20261216/READING.md)。** 两个独立 1/20 的候选事后择过得 39/400，固定一项仍 1/20；只允许事前固定项继续/停时，无条件交集上界保留，而已续批条件误过可为 1。上述均是玩具概率，未给 P2 技术门赋错误率。**[Leo 索取单](../p2_gate_interpretation_20261216/LEO.md)** 的归档状态是已提供给 Rino 复制、无 Leo 外发；本次也未发送，不把准备的私有附件和文本当作已发请求、收到回执或获得原件。
- **私库另证。** Git 只核[归档目录声明](../p2_gate_interpretation_20261216/CATALOGUE.md)。同批[权威库现场核验](CATALOGUE.md)另核 `quick_check=ok`、#328 v3 SHA-256 `ae96057582c0543b12e1bbe2034424c07c0c0bb012dd74e59f20c6da399cdf86`、正文 `text:"trace equivalence"` 命中 20；#298 PENDING、#323–328 VERIFIED。命中数与 Git 完整性、核读或实验结果分开。

## 复现命令

Bash，Git 2.56.1、Python 3.12.16。实际从当时的 `main` 取短号并核对完整提交；第一段直接取完整提交，主分支移动后仍可复用。后两段是本轮运行的命令，按同一 shell 依次执行，不调用私库、真实时戳服务、受保护清单或引擎。

```bash
set -euo pipefail
W=$(mktemp -d "$PWD/clean-e2e4d.XXXXXXXX")
SHA=e2e4d249490e601a8173df9b344bbc61b035f00a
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
D=p2_gate_interpretation_20261216
test "$(git rev-parse HEAD)" = e2e4d249490e601a8173df9b344bbc61b035f00a
test -z "$(git branch --show-current)"
test -z "$(git status --porcelain --untracked-files=all)"
test -z "$(git diff --name-only HEAD^ HEAD -- PROTOCOL.md calibration_v04/PROTOCOL.md engineering_v01/PROTOCOL.md)"
for d in p2_evidence_route_20261216 p2_bias_independence_20261216 p2_decision_audit_20261216 p2_review_20261216 p2_followup_20261216; do
    (cd "$d"; printf '%s ' "$d"; sha256sum -c --strict SHA256SUMS | wc -l)
done
sha256sum -c --strict p2_decision_20261216/SHA256SUMS | wc -l
for d in p2_first_hit_usage_20261216 p2_exact_review_20261216 p2_scope_and_sharpness_20261216 p2_evidence_boundaries_20261216 p2_evidence_owners_20261216 p2_receipt_and_tail_20261216 p2_minimal_close_20261216 p2_parent_intake_20261216 p2_precommit_and_receipt_20261216 p2_custody_and_runtime_20261216 p2_entry_decision_20261216 "$D"; do
    (cd "$d"; printf '%s ' "$d"; sha256sum -c --strict SHA256SUMS | wc -l; sha256sum SHA256SUMS)
done
awk '/^~~~python$/{f=1;next} /^~~~$/{f=0} f' "$D/READING.md" | python3 -I -B
test -z "$(git status --porcelain --untracked-files=all)"
```

```bash
python3 -I -B - <<'PY'
from fractions import Fraction as F
from pathlib import Path
import re

d=Path("p2_gate_interpretation_20261216")
text=lambda n:(d/n).read_text()
assert all(s in text("DECISION.md") for s in ("G_sha","逐字节一致","硬证实差异＝FAIL","未判定","R1／R2／R3／R4 全空"))
assert all(s in text("ISOLATION.md") for s in ("PASS_ISOLATION_ONLY","实际启动绑定记录","F_v1","F_v2","实读/语义绑定失效"))
assert all(s in text("README.md") for s in ("在 Rino 的原会话提供索取单","无 Leo 外发"))
assert all(s in text("E4.md") for s in ("零接受例外","停留历时和积分不同","此例不声称原滚动哈希"))
# Exact-match fixture: all six comparisons, not eventual physical-state equality alone.
def engineering_fact(pairs):
    if any(x is False for x in pairs): return "FAIL_OBSERVED_DIFFERENCE"
    if len(pairs)!=6 or any(x is not True for x in pairs): return "UNRESOLVED_MISSING"
    return "TECHNICAL_MATCH_ONLY"
assert engineering_fact([True]*5+[False])=="FAIL_OBSERVED_DIFFERENCE"
assert engineering_fact([True]*5+[None])=="UNRESOLVED_MISSING"
assert engineering_fact([True]*6)=="TECHNICAL_MATCH_ONLY"
assert 6*2*(100_000//5000+1)==252
# Symbolic metrics in the written example; no attempt to simulate any physics.
def window(on, off):
    pre=[9 if t<=on or t>off else 0 for t in range(1,5)]
    return (pre,sum(pre))
assert window(1,2)==([9,0,9,9],27)
assert window(1,4)==([9,0,0,0],9)
assert 1+F(1)>F(4,3)  # exp(-1)<3/4; both legal synthetic proposals reject
# Even good timing cannot bind a different protected-list version or parser.
good={"F":"toy-F1","S":"toy-S","parser":"toy-R","hi":2}
assert not (good["F"]=="toy-F2" and good["hi"]<3)
assert not (good["parser"]=="toy-other-schema" and good["hi"]<3)
for f in d.glob("*.md"):
    for l in re.findall(r'\]\(([^)]+)\)',f.read_text()):
        assert l.startswith(("http","#")) or (f.parent/l.partition("#")[0]).exists(),(f,l)
print("fixed G: discrepancy/missing/match; pre-state 27/9; alternate read rejected; copy to Rino, no Leo send")
PY
test -z "$(git status --porcelain --untracked-files=all)"
```
