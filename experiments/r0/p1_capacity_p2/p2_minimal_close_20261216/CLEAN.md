# b6c4013 独立干净检出｜13:17 批次

**P2 HOLD；S1 槽 5 负筛未决，E3 资格待裁，R1–R4 在档留空。** 仅静态复核，不运行新链、G1/G2，不动正式 32、物理、旧判级或结构性阴性。

- **检出和散列。** 新建 Git 目录从远端直接取完整提交 `b6c40132090ff355236f037410b7c72da365c153`，detached 稀疏检出 P2；父 `2dc019cacd4b123c078553addec52b543bfd97ea`，全仓树 `dcd36208de62361d23cf09cc328957549b559944`、P2 树 `bfe4966b8996239434a72d400d30995017f06923`。前后干净，257 个 P2 跟踪文件。旧十一组 **94/94**、[新增清单](../p2_receipt_and_tail_20261216/SHA256SUMS) **8/8**，总计 **102/102 个清单条目**；新增清单自身 SHA-256 `49d9e636a75e14e5ab29fd8c2e17289e5a31b8eecfdcc59df90886c5eead8089`。本批仅增加 8 份 Markdown + 1 份清单，无父/工程协议差异。散列一致只证明列明文件相同。
- **[两浴反例](../p2_receipt_and_tail_20261216/EXTREMUM.md)。** 每浴 39 个标签内部联合 IID、各边际 29/300，且跨浴每对仍独立，两浴全零也能依赖。独立核倾斜函数 g 在命中数 0/1/2 的三个系数 1、−542/1131、73441/623181；逐格核权重非负、两浴边际不变及任意跨浴两位置的 00/01/10/11。单浴全零 b₀≈0.018970265539；完全独立时联合 b₀²≈0.000359870975，反例两符号给联合 **0** 或 **2b₀²≈0.000719741949**。这些是构造，不是该限制下全局极值或真实实测；逐浴 Bonferroni 不要求两浴独立，但逐项校准前提仍必需。22.58%/18.44% 仍是同浴两两独立且等权平均≥q₀的条件尖界，q₀ 下限尚未取证。
- **[W 证书](../p2_receipt_and_tail_20261216/W.md)与[缺页](../p2_receipt_and_tail_20261216/READING.md)。** 有符号配对三夹具、保留率尾段界、两票块、误删拒绝及误重抽根反例复算通过；三包实际输入律、来源等价、整窗证明仍缺。旧小窗或旧根结果不能代替目标构建。纸面缺页模型对同一缺口的两个相容后继给 UNKNOWN；31 FALSE 加 1 UNKNOWN 的样本命中范围 [0,1]，不能报全零。静态断言不签物理、不排除 W。
- **[裁定次序](../p2_receipt_and_tail_20261216/RULES.md)。** 现稿分 E3 号段资格、R3 启动、技术复核、门级签收四层。只有 Rino 明确裁定才允许在候选清单纳入指定旧号，执行另签；Leo 审核不自动授予签收权限。E4 本次不表决，待新 E3 正收且回执范围、构建足以覆盖下一案，方可另裁 E4 号段和 R4。旧脚本 flag、同哈希、收到通知或旧 v2 不能替代前置或授权。本检出未见批准回执，不推断别处；R1–R4 均空。
- **文献单列。** Git 固定档核的是 [#328 记录](../p2_receipt_and_tail_20261216/CATALOGUE.md)与散列清单；不含私库原件和 FTS。[本轮私库现场](CATALOGUE.md) 另核 `quick_check=ok`，正文列 `text:"trace equivalence"` 对 `doc_id='328'` 命中 **20**，PDF SHA-256 `ae96057582c0543b12e1bbe2034424c07c0c0bb012dd74e59f20c6da399cdf86`。#298 仍 PENDING，#323–328 VERIFIED。命中数只表示可检索片段，非论证强度或实验复现。

## 复现命令

Bash，Git 2.56.1、Python 3.12.16。三段在同一 shell 依次运行，第二、三段用已审读静态脚本，不访问私库、原生引擎或仿真。

```bash
set -euo pipefail
W=$(mktemp -d "$PWD/clean-b6c40.XXXXXXXX")
SHA=b6c40132090ff355236f037410b7c72da365c153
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
D=p2_receipt_and_tail_20261216
P=p2_evidence_owners_20261216
test "$(git rev-parse HEAD)" = b6c40132090ff355236f037410b7c72da365c153
test -z "$(git branch --show-current)"
test -z "$(git status --porcelain --untracked-files=all)"
test -z "$(git diff --name-only HEAD^ HEAD -- PROTOCOL.md engineering_v01/PROTOCOL.md)"
for d in p2_evidence_route_20261216 p2_bias_independence_20261216 p2_decision_audit_20261216 p2_review_20261216 p2_followup_20261216; do
    (cd "$d"; printf '%s ' "$d"; sha256sum -c --strict SHA256SUMS | wc -l)
done
sha256sum -c --strict p2_decision_20261216/SHA256SUMS | wc -l
for d in p2_first_hit_usage_20261216 p2_exact_review_20261216 p2_scope_and_sharpness_20261216 p2_evidence_boundaries_20261216 "$P" "$D"; do
    (cd "$d"; printf '%s ' "$d"; sha256sum -c --strict SHA256SUMS | wc -l; sha256sum SHA256SUMS)
done
awk '/^```python$/{f=1;next} /^```$/{f=0} f' "$D/EXTREMUM.md" | python3 -I -B
awk '/^~~~python$/{f=1;next} /^~~~$/{f=0} f' "$D/W.md" | python3 -I -B
awk '/^~~~python$/{f=1;next} /^~~~$/{f=0} f' "$D/READING.md" | python3 -I -B
test -z "$(git status --porcelain --untracked-files=all)"
```

```bash
python3 -I -B - <<'PY'
from fractions import Fraction as F
from itertools import product
from math import comb
from pathlib import Path
import re
n,q=39,F(29,300)
p=[comb(n,k)*q**k*(1-q)**(n-k) for k in range(n+1)]
g=[F(1),-2*p[0]/p[1],p[0]/p[2]]+[F(0)]*(n-2)
assert max(map(abs,g))==1
print("tilt",g[:3],"single zero",format(float(p[0]),".12f"),
      "IID two-bath zero",format(float(p[0]**2),".12f"))
for s in (-1,1):
    H={(k,l):p[k]*p[l]*(1+s*g[k]*g[l]) for k,l in product(range(n+1),repeat=2)}
    assert min(H.values())>=0 and sum(H.values())==1
    assert all(sum(H[k,l] for l in range(n+1))==p[k] for k in range(n+1))
    assert all(sum(H[k,l] for k in range(n+1))==p[l] for l in range(n+1))
    def bit(k,x): return F(k,n) if x else 1-F(k,n)
    for x,y in product(range(2),repeat=2):
        assert sum(w*bit(k,x)*bit(l,y) for (k,l),w in H.items()) == q**(x+y)*(1-q)**(2-x-y)
    assert H[0,0]==(1+s)*p[0]**2
    print("sign",s,"joint zero",format(float(H[0,0]),".12f"))
old=Path("p2_scope_and_sharpness_20261216/FINAL_APPROVAL_1240.md")
new=Path("p2_receipt_and_tail_20261216/RULES.md")
assert re.findall(r'^\| R([1-4]) / ([^|]*?) \|', old.read_text(),re.M)==[(str(i),"空") for i in range(1,5)]
assert all(x in new.read_text() for x in ("E4 本轮不表决","R1–R4 仍空","Rino 另批一次","回执不是 R4"))
for f in new.parent.glob("*.md"):
    for l in re.findall(r'\]\(([^)]+)\)',f.read_text()):
        assert l.startswith(("http","#")) or (f.parent/l.partition("#")[0]).exists(),(f,l)
print("empty tickets, receipt scope, relative links: OK")
PY
test -z "$(git status --porcelain --untracked-files=all)"
```
