# bd2598a 独立干净检出｜13:29 批次

**P2 HOLD，父入口适用范围、完整/分期冻结和签收授权均待裁；R1–R4 留空。** 本轮只读 Git、校验散列与做静态算术，未触及正式 32、物理、G1/G2、新链或既有阴性/FAIL/PASS-COND。

- **检出与清单。** 云端新建独立 Git 目录，远端完整提交 `bd2598a87b6a0a04616a2a60f067fb2ca64d0827` detached 稀疏取 P2；父 `a1911d6541567630fed04cdc38eab8c7b6c68ebf`、全仓树 `7eab182c96cc06be3f40b4a6ae7c23fca6684a24`、P2 树 `a41c963efc56ef38ac070219ff05991c89617759`。前后状态干净，P2 276 个跟踪文件，本提交只增 9 份 Markdown＋1 个清单。旧十三组 **110/110**、[本组](../p2_parent_intake_20261216/SHA256SUMS) **9/9**，合计 **119/119 个清单条目**；新清单自身 SHA-256 `c433a180c5894362e1bcf645a9664655decc4c988343b2362ec283a7891484f8`。归档字节一致不证明真实运行、事前时序或门级签收。
- **[分期待裁](../p2_parent_intake_20261216/FATHER.md)。** 父、CAL、工程三份协议 blob 对上固定父提交，均未在本提交改变。父原顺序要求完整清单事前齐；E4 又需新 E3 合法签收后另裁号段。坚持原口径而冲突未解时停在入口；如 Rino 另批狭义前瞻分期，仍须不可变父框架＋每段查重后的完整清单＋各段放行。空 E4 栏不算完成冻结，分期不代 B–D、原号资格、R 票或签收。在检出范围未见批准回执，不推断其他渠道；也未将历史技术原件的相容性当成既往授权。
- **[接受流格式](../p2_parent_intake_20261216/E4.md)。** 独立 `struct` 验固定小端 `<IBBBBb` 为 **9 B**，包含原生提议时钟 t、slot、anchor、o、u、带符号 sign；边界 t=1,000,000 的一行往返字节一致。sign 须由原键、合法前态重建后对账，不作状态转移选择输入。段 `<IIQQQ32s` 为 **64 B**，链式摘要始于第 33 字节（零基偏移 32）；两行末偏移 18 B，零接受段可以保持偏移。48×201＝9,648 个快照、48×200＝9,600 个段；每票都假设接受时原流最多 432,000,000 B，索引 614,400 B，未计头/快照/包装，不是实测。保留原始时序及双锚原键，不能按键去重；先成后拆可使段末净值为零而接受行仍有两笔。
- **证明范围。** 两个中间票分别是合法槽 2 拒绝和槽 7 空票，可以有相同接受流投影；同一合法提议的拒绝随机数也不唯一。接受流＋起态＋计时只能看见未接受间隙和驻留，不重建拒绝/无效类别、候选键、抽值或 RNG 消耗。这里并未断言随机检查点相同。独立合法/逆向/物质/能量/区域双账重放还需真实全流、分段封存及外部完整性凭证；若提交侧计数、散列与两份输出都经共模预筛，字节一致仍不能证明无漏。旧 E4 区间不能补出历史接受键。当前无 R4、无新逐事件流，不能由格式样例签 E4/P2/G1/G2。
- **已档算例与文献。** [RECHECK](../p2_parent_intake_20261216/RECHECK.md) 的跨浴 0/2/3 倍、14.72% 条件上界、换位/回路接受和同件归属，以及[文献映射](../p2_parent_intake_20261216/READING.md) 的 243 个干预表纸面等价与效应分解均静态复现。权威库不在 Git 内；[本轮外库现场](CATALOGUE.md) 另核 SQLite `quick_check=ok`、#328 v3 正文 `text:"trace equivalence"` 20 段、PDF SHA-256 `ae96057582c0543b12e1bbe2034424c07c0c0bb012dd74e59f20c6da399cdf86`，与[前批馆藏记录](../p2_parent_intake_20261216/CATALOGUE.md)对上。#298 仍 PENDING，#323–328 VERIFIED 不等于核读结论通过。

## 复现命令

Bash、Git 2.56.1、Python 3.12.16。三段依次在同一 shell 运行。下列代码仅逐字节核对归档、复算标准库纸面例及样例编码，不读私库、不运行引擎或动力学。

```bash
set -euo pipefail
W=$(mktemp -d "$PWD/clean-bd259.XXXXXXXX")
SHA=bd2598a87b6a0a04616a2a60f067fb2ca64d0827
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
D=p2_parent_intake_20261216
test "$(git rev-parse HEAD)" = bd2598a87b6a0a04616a2a60f067fb2ca64d0827
test -z "$(git branch --show-current)"
test -z "$(git status --porcelain --untracked-files=all)"
test -z "$(git diff --name-only HEAD^ HEAD -- PROTOCOL.md calibration_v04/PROTOCOL.md engineering_v01/PROTOCOL.md)"
for d in p2_evidence_route_20261216 p2_bias_independence_20261216 p2_decision_audit_20261216 p2_review_20261216 p2_followup_20261216; do
    (cd "$d"; printf '%s ' "$d"; sha256sum -c --strict SHA256SUMS | wc -l)
done
sha256sum -c --strict p2_decision_20261216/SHA256SUMS | wc -l
for d in p2_first_hit_usage_20261216 p2_exact_review_20261216 p2_scope_and_sharpness_20261216 p2_evidence_boundaries_20261216 p2_evidence_owners_20261216 p2_receipt_and_tail_20261216 p2_minimal_close_20261216 "$D"; do
    (cd "$d"; printf '%s ' "$d"; sha256sum -c --strict SHA256SUMS | wc -l; sha256sum SHA256SUMS)
done
awk '/^~~~python$/{f=1;next} /^~~~$/{f=0} f' "$D/RECHECK.md" | python3 -I -B
awk '/^~~~python$/{f=1;next} /^~~~$/{f=0} f' "$D/READING.md" | python3 -I -B
test -z "$(git status --porcelain --untracked-files=all)"
```

```bash
P=experiments/r0/p1_capacity_p2
test "$(git rev-parse HEAD^:"$P"/PROTOCOL.md)" = 35994eef405d33b7d1caf0463806e61273080ac7
test "$(git rev-parse HEAD^:"$P"/calibration_v04/PROTOCOL.md)" = d51c20987813e3e09fa0ff9b5306a4fb9b65d978
test "$(git rev-parse HEAD^:"$P"/engineering_v01/PROTOCOL.md)" = 3780ade87ffdec396b73676391660dd919110e4f
python3 -I -B - <<'PY'
from fractions import Fraction as F
from pathlib import Path
import re
from struct import Struct

row,ix=Struct("<IBBBBb"),Struct("<IIQQQ32s")
assert row.size==9 and ix.size==64
p=row.pack(1_000_000,6,63,3,8,-1)
assert p.hex()=="40420f00063f0308ff" and row.unpack(p)==(1_000_000,6,63,3,8,-1)
stream=row.pack(1,6,1,0,6,1)+row.pack(3,6,1,0,6,-1)
digest=bytes(range(32))
segment=ix.pack(0,5000,2,len(stream),21,digest)
assert segment[32:]==digest and ix.unpack(segment)==(0,5000,2,18,21,digest)
assert ix.unpack(ix.pack(1,10_000,2,len(stream),21,digest))[3]==18
assert len(list(row.iter_unpack(stream)))==2
assert 48*(1_000_000//5000+1)==9648 and 48*(1_000_000//5000)==9600
assert 48*1_000_000*row.size==432_000_000 and 9600*ix.size==614_400
# Abstract projection only: no claim these two histories have the same RNG checkpoints.
key=(1,6,1,0,6,1)
x=("rejected","legal slot2",F(3,4))
y=("void","slot7",None)
f=lambda rows: b"".join(row.pack(*r[1]) for r in rows if r[0]=="accepted")
assert x!=y and f((("accepted",key),x))==f((("accepted",key),y))
# e^(12/20) > 1+12/20 > 4/3; both 3/4 and 7/8 reject the example's legal proposal.
assert 1+F(12,20)>F(4,3) and F(3,4)<F(7,8)
old=Path("p2_scope_and_sharpness_20261216/FINAL_APPROVAL_1240.md")
new=Path("p2_parent_intake_20261216")
assert re.findall(r'^\| R([1-4]) / ([^|]*?) \|',old.read_text(),re.M)==[(str(i),"空") for i in range(1,5)]
s=(new/"FATHER.md").read_text()
assert all(x in s for x in ("维持原完整冻结顺序","狭义前瞻分期冻结","未明示时不把分期口径当获准","不批准 B–D 或任何 R 票"))
for f in new.glob("*.md"):
    for l in re.findall(r'\]\(([^)]+)\)',f.read_text()):
        assert l.startswith(("http","#")) or (f.parent/l.partition("#")[0]).exists(),(f,l)
print("row/segment 9/64; two lost-proposal branches; 9648/9600; 432000000/614400; votes pending")
PY
test -z "$(git status --porcelain --untracked-files=all)"
```
