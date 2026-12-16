# e19abc7 独立干净检出｜13:36 批次

**P2 HOLD，分期办法待裁，R1–R4 留空。** 本轮仅只读和静态复算，不发问法、不发种、不启链，不改正式 32、物理、G1/G2 状态或历史 FAIL/PASS-COND 与阴性。

- **检出与散列。** 云端新建独立 Git 目录，从远端钉完整提交 `e19abc7a71ffc97d9fec7e7378ab10af11d3479b`，detached 稀疏检出 P2。父 `bd2598a87b6a0a04616a2a60f067fb2ca64d0827`，全仓树 `b95c9e3f9f673f6644a9cfe41139f2709da80a6e`、P2 树 `430b1d09cfedb74b289a166777de9978de9de700`。前后状态干净，P2 285 个跟踪文件。旧十四组 **119/119**、[本批](../p2_precommit_and_receipt_20261216/SHA256SUMS) **8/8**，合计 **127/127 清单条目**；本批清单自身 SHA-256 `ad6b30272900ea72efe4417fbe6e23df9a7b419ead581645e116c2de9b8fa17b`。仅新增 8 份 Markdown 和 1 份清单，未改父/CAL/工程协议。未见散列或有理算例差异。
- **[48 槽只证结构](../p2_precommit_and_receipt_20261216/FREEZE.md)。** 3 模型×2 浴×每格 8 个 k，无重复；固定首波六格的 k=0 对应序位 0/8/16/24/32/40，E3+首波 720 万、全量 4920 万只作静态算术。两份合格 E3 可以有不同回执，封存的候选载荷仍同；回执只入授权壳，不成为种子盐。换序、号冲突、仅工程回执、未获 R4 或资格拒绝都停，不输出替补。符号样例复跑不证明实际候选载荷、唯一生成快照或先验时间锚已经冻结，更不预准 E4；父入口分期仍待裁。
- **[问法未发](../p2_precommit_and_receipt_20261216/RECOVERY.md)。** 两段是一轮只读索取的草稿，档头明确“尚未发送”。本核验无外部联系或原作业目录读取。A/EQ 要同一作业的向量、摘要、格点补表及读入证据；CAL 要首票前查重、冻结及前置回执。没有回复/未核持有人仍 UNKNOWN；不能把未获授权或无原件针对此范围以外冒充 ABSENT。缺件仅可能触发 R1/R2 另请核准。
- **[合法重放不等于原生同序](../p2_precommit_and_receipt_20261216/READING.md)。** 同偏序六个顺序中仅 `bca` 在 c 无效；`abc` 连各前缀单步侧查均过。这仅证有合法解释，不能在缺顺序原件时签历史实际为 `abc`。同起终态和键数轨迹 0→1→0 的两条纸面接受史，目标键仍可接受 1 或 0 次。钉前版 `bd2598a:…/RECHECK.md`（SHA-256 `408419c010f0742c559bd3b4e331eddcdb05aad951e7969cd56fce3e4fd2b6dc`）复跑跨浴 0/2/3、14.72% 条件算术与换位/回路反例，输出均一致。
- **[物理留痕范围](../p2_precommit_and_receipt_20261216/E4.md)。** 原生 v2 源码只对 100,000 票开文本 `.trace`；1M E4 的快照有原滚动值与 RNG 状态，没有 D 候选 9 B/64 B 全流。核旧滚动值初始常量 1469598103934665603，逐个字段扩 64 位、低字节先混，不直接对打包行做 FNV；候选 sign 不进入旧滚动值。状态驻留积分的接受票按前态计。可信接受流可以核受理轨迹与相应账本；拒绝键、随机消耗、原生检查确实逐票运行还需独立证据及同一实际执行语义，合法可重放不倒填前置或签收。
- **权威库另核。** Git 固定版只有[馆藏报告](../p2_precommit_and_receipt_20261216/CATALOGUE.md)。本轮[私库现场](CATALOGUE.md)独立核 SQLite `quick_check=ok`、#328 正文 `text:"trace equivalence"` 20 片段及原件 SHA-256 `ae96057582c0543b12e1bbe2034424c07c0c0bb012dd74e59f20c6da399cdf86`；#298 PENDING，#323–328 VERIFIED。命中数和精读、方法或工程验收分开。

## 命令

Bash、Git 2.56.1、Python 3.12.16。三段在同一 shell 中依次运行；本轮直接用完整提交，不借当前 `main`、旧检出或私库。FREEZE/READING 代码按本提交提取，RECHECK 按档内命令再钉其父文件，额外只复算符号结构、测量投影与源码常量，不启动引擎或重做历史实验。

```bash
set -euo pipefail
W=$(mktemp -d "$PWD/clean-e19ab.XXXXXXXX")
SHA=e19abc7a71ffc97d9fec7e7378ab10af11d3479b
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
D=p2_precommit_and_receipt_20261216
test "$(git rev-parse HEAD)" = e19abc7a71ffc97d9fec7e7378ab10af11d3479b
test -z "$(git branch --show-current)"
test -z "$(git status --porcelain --untracked-files=all)"
test -z "$(git diff --name-only HEAD^ HEAD -- PROTOCOL.md calibration_v04/PROTOCOL.md engineering_v01/PROTOCOL.md)"
for d in p2_evidence_route_20261216 p2_bias_independence_20261216 p2_decision_audit_20261216 p2_review_20261216 p2_followup_20261216; do
    (cd "$d"; printf '%s ' "$d"; sha256sum -c --strict SHA256SUMS | wc -l)
done
sha256sum -c --strict p2_decision_20261216/SHA256SUMS | wc -l
for d in p2_first_hit_usage_20261216 p2_exact_review_20261216 p2_scope_and_sharpness_20261216 p2_evidence_boundaries_20261216 p2_evidence_owners_20261216 p2_receipt_and_tail_20261216 p2_minimal_close_20261216 p2_parent_intake_20261216 "$D"; do
    (cd "$d"; printf '%s ' "$d"; sha256sum -c --strict SHA256SUMS | wc -l; sha256sum SHA256SUMS)
done
awk '/^```python$/{f=1;next} /^```$/{f=0} f' "$D/FREEZE.md" | python3 -I -B
awk '/^~~~python$/{f=1;next} /^~~~$/{f=0} f' "$D/READING.md" | python3 -I -B
awk '/^~~~sh$/{f=1;next} /^~~~$/{f=0} f' "$D/RECHECK.md" | bash
test -z "$(git status --porcelain --untracked-files=all)"
```

```bash
python3 -I -B - <<'PY'
from hashlib import sha256
from itertools import permutations,product
from pathlib import Path
from struct import pack
import json,re

D=Path("p2_precommit_and_receipt_20261216")
plan=tuple((m,b,k) for m,b,k in product(range(3),range(2),range(8)))
assert len(plan)==len(set(plan))==48
assert [8*(2*m+b)+k for m,b,k in plan if k==0]==[0,8,16,24,32,40]
assert 12*10**5+6*10**6==7_200_000
assert 12*10**5+len(plan)*10**6==49_200_000
h=sha256(json.dumps(plan,separators=(",",":")).encode()).hexdigest()
for mark in ("receipt-A","receipt-B"):
    digest=sha256(json.dumps((mark,plan),separators=(",",":")).encode()).hexdigest()
    assert digest!=h  # envelope identity may vary; do not use its digest as a seed salt
def legal(order):
    s=set()
    for event in order:
        if event=="c" and "b" in s and "a" not in s:
            return False
        s.add(event)
    return True
assert ["".join(p) for p in permutations("abc") if not legal(p)]==["bca"]
assert legal("abc")
# Residence mass with accepted proposals 2 and 4, total H=6; accepted proposal uses prior state.
assert sum([11,11,7,7,9,9])==2*11+2*7+2*9
s=Path("native_engineering_20261216/v2/native_l8_run.cpp").read_text()
assert "U hash=1469598103934665603ULL" in s
assert "for(int k=0;k<8;k++)" in s and "h*=1099511628211ULL" in s
assert "if(steps==100000){tr.open" in s and "if(tr.is_open())" in s
assert "(rng()>>11)*0x1.0p-53" in s
def roll(buf):
    h=1469598103934665603
    for b in buf: h=((h^b)*1099511628211)%(1<<64)
    return h
fields=(1234,6,2,0,6)
assert roll(b"".join(pack("<Q",x) for x in fields)) != roll(pack("<IBBBBb",*fields,1))
assert all(x in (D/"RECOVERY.md").read_text() for x in ("尚未发送","ABSENT","INACCESSIBLE","DECLINED","UNKNOWN","R1–R4 空"))
old=Path("p2_scope_and_sharpness_20261216/FINAL_APPROVAL_1240.md")
assert re.findall(r'^\| R([1-4]) / ([^|]*?) \|',old.read_text(),re.M)==[(str(i),"空") for i in range(1,5)]
for f in D.glob("*.md"):
    for l in re.findall(r'\]\(([^)]+)\)',f.read_text()):
        assert l.startswith(("http","#")) or (f.parent/l.partition("#")[0]).exists(),(f,l)
print("48 symbolic tuples; order ambiguity; pre-state measure; v2 roll source; unsent drafts; empty votes")
PY
test -z "$(git status --porcelain --untracked-files=all)"
```
