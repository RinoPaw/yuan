# e40d102 独立干净检出｜13:55 批次

**P2 HOLD；A 仅为推荐候选，四票留空。** 仅复核固定 Git 与纸面例；未发原件索取，未做真实承诺/隔离比对、未读取正式 32，也未发种或启链、G1/G2。不改旧 FAIL/PASS-COND、阴性或物理。

- **版本与清单。** 云端新建独立 Git 目录，钉 `e40d1023943342aea31b5e39124d0ac5751aa86a`，detached 稀疏取 P2。父 `ec8a5665dc6d50075a1e7146dbfa0c1585472056`，全仓树 `d1152f38442fdd56d2ce6e5c4ddf5b9f3b87d124`、P2 树 `bf9d1b658440bbb47871b3f9d125290ba36e8ea5`。P2 304 个跟踪文件，前后干净。旧十六组 **136/136**、[本组](../p2_entry_decision_20261216/SHA256SUMS) **8/8**，合计 **144/144 清单条目**；本组清单自身 SHA-256 `c2e61e7389df3d2493099e9380c4d49129bed125a994c8fbc80b56d8e1e1e261`。仅新增 8 份 Markdown＋1 份清单，父、CAL、工程协议无变。无散列差异，清单范围以外及历史实际执行不由此证明。
- **[A 的候选范围](../p2_entry_decision_20261216/DECISION.md)。** A 只裁前瞻分期受理结构，B 保留完整清单而仍需解决后裁冲突，C 暂缓。A 若另批，只能在首票/新结果前锁唯一实际 48 槽候选、输入与独立先验锚；仍不批准用号或执行。新 E3 的父范围正式签收后，才另裁 E4 号段、封有效清单、单批 R4。计划、签收权和 R 票分开，旧顺序未追认；当前没有真实封存物、零交集回执或发放许可。
- **[隔离与时戳](../p2_entry_decision_20261216/ISOLATION.md)。** 历史 48 槽和已见开发档互斥，不能推出对权威正式 32 零交集。合成例的字符串 `0007` 与 `7` 不同，但整数解析后可同值；受控核阅需要相同入口规范和权威版本，仅输出范围内的隔离状态，不把正式号、盲值或逐号摘要公开。封存能绑定字节，不能同时认证真实来源、零交集或使用授权。复跑[文献块](../p2_entry_decision_20261216/READING.md)，同值重复见证可去重，两个不同有效摘要停为 `UNRESOLVED_UNIQUE`；回执最迟时刻须严格早于首票最早时刻，否则 `UNRESOLVED_TIME`；实读不等则 `MISMATCH_RUNTIME`；只有先锁未获批仍 `PREBOUND_NOT_APPROVED`。未将合成例连接到真实时戳服务或名单。
- **[问法未发送](../p2_entry_decision_20261216/LEO.md)。** 文件是给定范围的技术草稿；本次没有发件、实际回件或本机搜索。无回复与未查均不写查无，查无只限已核范围。注意表中 01:02:58 UTC 只作档案定位线索：已核 CAL 清单的精确字段是 `utc_frozen_before_random=2026-12-16T01:02:58.663014+00:00`，[上一轮只读检查](../p2_entry_decision_20261216/CLEAN.md)未在 `launch.log` 正文核到有时区的实际启动戳；不能把此数写成确证起跑 UTC 或补签历史。
- **[RNG 边界](../p2_entry_decision_20261216/E4.md)。** 48×(312+1)＝**15,024 个保存的入口数值**，不代表抽取了 15,024 个随机字。9,648 是字段形状检查。七选一模与反向映射在同一整倍数支持上均均匀，但除余数 3 外产生不同提议子键；某内格无效票可共用原字、末 RNG 和物理投影。这是条件反例，不识别历史 C++ 映射或证明逐耗字/历史顺序。未重读旧原包或运行重建。 
- **独立文献现场。** Git 只含[馆藏归档声明](../p2_entry_decision_20261216/CATALOGUE.md)。本轮[权威库复核](CATALOGUE.md)另核 `quick_check=ok`、#328 原件 SHA-256 `ae96057582c0543b12e1bbe2034424c07c0c0bb012dd74e59f20c6da399cdf86` 和正文 `text:"trace equivalence"` 命中 20；#298 PENDING，#323–328 VERIFIED。与干净 Git、精读等级和试验证据分开。

## 复现命令

Bash、Git 2.56.1、Python 3.12.16。以下三段同一 shell 顺序运行。后两段只执行已读的静态代码；没有工具外发、真实承诺服务、正式号、种源或动力学接口。

```bash
set -euo pipefail
W=$(mktemp -d "$PWD/clean-e40d1.XXXXXXXX")
SHA=e40d1023943342aea31b5e39124d0ac5751aa86a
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
D=p2_entry_decision_20261216
test "$(git rev-parse HEAD)" = e40d1023943342aea31b5e39124d0ac5751aa86a
test -z "$(git branch --show-current)"
test -z "$(git status --porcelain --untracked-files=all)"
test -z "$(git diff --name-only HEAD^ HEAD -- PROTOCOL.md calibration_v04/PROTOCOL.md engineering_v01/PROTOCOL.md)"
for d in p2_evidence_route_20261216 p2_bias_independence_20261216 p2_decision_audit_20261216 p2_review_20261216 p2_followup_20261216; do
    (cd "$d"; printf '%s ' "$d"; sha256sum -c --strict SHA256SUMS | wc -l)
done
sha256sum -c --strict p2_decision_20261216/SHA256SUMS | wc -l
for d in p2_first_hit_usage_20261216 p2_exact_review_20261216 p2_scope_and_sharpness_20261216 p2_evidence_boundaries_20261216 p2_evidence_owners_20261216 p2_receipt_and_tail_20261216 p2_minimal_close_20261216 p2_parent_intake_20261216 p2_precommit_and_receipt_20261216 p2_custody_and_runtime_20261216 "$D"; do
    (cd "$d"; printf '%s ' "$d"; sha256sum -c --strict SHA256SUMS | wc -l; sha256sum SHA256SUMS)
done
awk '/^~~~python$/{f=1;next} /^~~~$/{f=0} f' "$D/READING.md" | python3 -I -B
test -z "$(git status --porcelain --untracked-files=all)"
```

```bash
python3 -I -B - <<'PY'
from itertools import permutations
from pathlib import Path
import json
from fractions import Fraction as F

d=Path("p2_entry_decision_20261216")
decision=(d/"DECISION.md").read_text()
iso=(d/"ISOLATION.md").read_text()
leo=(d/"LEO.md").read_text()
assert all(x in decision for x in ("只批准不可变父框架","E4 后裁","不发号或排程","均留空"))
assert all(x in iso for x in ("未读正式 32","未做真实承诺或集合比较","未留时间锚","授权复核人","D∩F=∅"))
assert all(x in leo for x in ("草稿，尚未发出","本轮未发消息","未查本机","仅已查范围","未覆盖"))
# Toy identifiers only; apparent disjoint strings are not proof under the real integer mapping.
assert not ({"0007","8"} & {"7","9"})
assert {int(x,10) for x in ("0007","8")} & {int(x,10) for x in ("7","9")} == {7}
# Without canonical field boundaries, cryptographic strength cannot fix ambiguous encoding.
assert "".join(("1","23"))=="".join(("12","3"))
assert json.dumps((1,23))!=json.dumps((12,3))
assert 10<12 and not 12<12
assert len({"digest-X","digest-X"})==1<len({"digest-X","digest-Y"})
# No RNG draw: algebra on the size of the ideal 64-bit word support only.
m=7*((2**64)//7)
assert (m+2)==2**64 and m%7==0
assert tuple(6-x for x in range(7))==tuple(reversed(range(7)))
assert [x for x in range(7) if x==6-x]==[3]
assert 48*(312+1)==15_024
print("A candidate; toy alias and time/canonical boundaries; 7-way inversion; 15,024 saved numbers; drafts unsent")
PY
test -z "$(git status --porcelain --untracked-files=all)"
```
