# a1911d6 独立干净检出｜13:23 批次

**P2 HOLD、S1 槽 5 负筛未决；1317 号段资格与签收授权待裁，R1–R4 留空。** 仅静态复核；未发种、未启新链或 G1/G2，不改正式 32、物理、旧 FAIL/PASS-COND 与阴性。

- **版本和清单。** 云环境新建独立 Git 目录，从远端钉住 `a1911d6541567630fed04cdc38eab8c7b6c68ebf`，detached 稀疏检出 P2。父 `b6c40132090ff355236f037410b7c72da365c153`，全仓树 `75fc882ea466a77b7ea282592c2832e30fede72a`，P2 树 `c8bd0c47e7b72ead824b64081325a5f65a8d8db6`。前后状态干净，P2 有 266 个跟踪文件，此提交只新增 8 份 Markdown＋1 份清单，未改父和工程协议。旧十二组 **102/102**、[本组](../p2_minimal_close_20261216/SHA256SUMS) **8/8**，合计 **110/110 个清单条目**，本组清单自身 SHA-256 `7495dc46d0e1fbeedfe9d3240753268f168d8a3c735f84e5c39df4e52387d02d`。无散列差异，实验签收仍独立。
- **[跨浴 0/2/3 倍](../p2_minimal_close_20261216/W.md)。** 逐格有理校验 θ=−1、0、1、2 及右端 1131/542 的权重非负、两侧边际不变、跨浴 00/01/10/11 仍为乘积。单浴内部各自 39 条联合 IID(q=29/300)，两浴全零的独立乘积为 .000359870974628；构造给 0、.000719741949256 和 .001079612923884，分别为 0、2、3 倍；同族右端还能给 .001110819447514。它们是同一倾斜族的见证，不是实际引擎估计或所有兼容浴间耦合的上界。实际双向偏差、母史资格与联合律尚缺，不把 29/300 当成已证实际下限。
- **[14.72% 的条件](../p2_minimal_close_20261216/READING.md)。** 若 32 个预定窗均合格、潜在指标 IID、31 个已证零、1 个仅读出未知，按最多一中算 96% 单侧 Q 上界 **14.716465938%**，独立以有理数夹在 .1471646593 与 .1471646594；另有已证 1/300 偏差才可外扩理想 P 上界到 **15.049799272%**。在 q₀ 的二项尾 .170996432>.04，不能排除 10%。允许一个未知时 49 个完整独立的预定样本仍不够，50 个的尾值才≤.04；这只是固定设计敏感度，不可看结果后补抽。若缺的是资格或目标窗本身未定义，连 31+1 的潜在完整样本假设也还差证据。未知不填零、不删样，不改原 S1。
- **[1317 待批](../p2_minimal_close_20261216/RULES.md)。** [上一轮](../p2_receipt_and_tail_20261216/RULES.md)与本版均只把 E3 号段资格列作候选，不发 R3、不预裁 E4。新增候选把签收人原件核验放到 R3 前：身份、门级范围、期限和撤回状态待核；执行者不自核自签。Rino 裁资格和另发执行票，独立人员验技术，获明示权限者签门，三者不互代。档中未见 1317 已生效的授权或签收回执，不推断其他渠道。按[最小关闭路径](../p2_minimal_close_20261216/CLOSURE.md)，原门差件照列，S1/G2 未决不被塞进 P2 的正收条件。
- **文献另核。** Git 只核[目录记录](../p2_minimal_close_20261216/CATALOGUE.md)文件与链接，不含私库。独立[现场目录](CATALOGUE.md)实核 SQLite `quick_check=ok`、#328 正文 `text:"trace equivalence"` 命中 20、PDF SHA-256 `ae96057582c0543b12e1bbe2034424c07c0c0bb012dd74e59f20c6da399cdf86`；#298 PENDING，#323–328 VERIFIED。命中数与研究证据等级分开。

## 复现命令

Bash，Git 2.56.1、Python 3.12.16。三段在同一 shell 依次运行，不访问私库或运行仿真；后两段仅执行已审读的有理数计算与清单核验。

```bash
set -euo pipefail
W=$(mktemp -d "$PWD/clean-a1911.XXXXXXXX")
SHA=a1911d6541567630fed04cdc38eab8c7b6c68ebf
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
D=p2_minimal_close_20261216
test "$(git rev-parse HEAD)" = a1911d6541567630fed04cdc38eab8c7b6c68ebf
test -z "$(git branch --show-current)"
test -z "$(git status --porcelain --untracked-files=all)"
test -z "$(git diff --name-only HEAD^ HEAD -- PROTOCOL.md engineering_v01/PROTOCOL.md)"
for d in p2_evidence_route_20261216 p2_bias_independence_20261216 p2_decision_audit_20261216 p2_review_20261216 p2_followup_20261216; do
    (cd "$d"; printf '%s ' "$d"; sha256sum -c --strict SHA256SUMS | wc -l)
done
sha256sum -c --strict p2_decision_20261216/SHA256SUMS | wc -l
for d in p2_first_hit_usage_20261216 p2_exact_review_20261216 p2_scope_and_sharpness_20261216 p2_evidence_boundaries_20261216 p2_evidence_owners_20261216 p2_receipt_and_tail_20261216 "$D"; do
    (cd "$d"; printf '%s ' "$d"; sha256sum -c --strict SHA256SUMS | wc -l; sha256sum SHA256SUMS)
done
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
B=[F(comb(n,k))*q**k*(1-q)**(n-k) for k in range(n+1)]
G=[F(1),-2*B[0]/B[1],B[0]/B[2]]+[F(0)]*(n-2)
weights=[x*y for x,y in product(G,repeat=2)]
assert (min(weights),max(weights))==(F(-542,1131), F(1))
for t,want in [(F(-1),0),(F(0),1),(F(1),2),(F(2),3),(F(1131,542),F(1673,542))]:
    assert min(1+t*x for x in weights)>=0
    J={(k,l):B[k]*B[l]*(1+t*G[k]*G[l]) for k,l in product(range(n+1),repeat=2)}
    assert all(sum(J[k,l] for l in range(n+1))==B[k] for k in range(n+1))
    assert all(sum(J[k,l] for k in range(n+1))==B[l] for l in range(n+1))
    def prob_hit(k,on): return F(k,n) if on else 1-F(k,n)
    for x,y in product(range(2),repeat=2):
        assert sum(w*prob_hit(k,x)*prob_hit(l,y) for (k,l),w in J.items())==q**(x+y)*(1-q)**(2-x-y)
    assert J[0,0]==want*B[0]**2
print("cross-labeled 00/01/10/11 verified; double-zero ratios 0/1/2/3/1673:542")
alpha,b=F(1,25),F(1,300)
def cdf1(n,p): return (1-p)**(n-1)*(1+(n-1)*p)
lo,hi=F('0.1471646593'),F('0.1471646594')
assert cdf1(32,lo)>alpha>cdf1(32,hi)
assert cdf1(49,q)>alpha>=cdf1(50,q)
assert cdf1(32,q)>alpha
assert F('0.1504979926') < lo+b and hi+b < F('0.1504979928')
print("exact 96% one-unknown upper bracket",float(lo),float(hi),"and conditional p",float(lo+b),float(hi+b))
old=Path("p2_scope_and_sharpness_20261216/FINAL_APPROVAL_1240.md")
d=Path("p2_minimal_close_20261216")
assert re.findall(r'^\| R([1-4]) / ([^|]*?) \|',old.read_text(),re.M)==[(str(i),"空") for i in range(1,5)]
assert all(x in (d/"RULES.md").read_text() for x in ("R3 不在本次放行","E4 不预裁","四票仍空","未见授权或新门回执"))
for f in d.glob("*.md"):
    for l in re.findall(r'\]\(([^)]+)\)',f.read_text()):
        assert l.startswith(("http","#")) or (f.parent/l.partition("#")[0]).exists(),(f,l)
print("pending rules and all new relative links verified")
PY
test -z "$(git status --porcelain --untracked-files=all)"
```
