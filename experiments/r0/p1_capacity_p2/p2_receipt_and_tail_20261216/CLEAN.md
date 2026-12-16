# 2dc019c 独立干净检出｜13:11 批次

**P2 HOLD，S1 槽 5 负筛未决，R1–R4 在档留空。** 只做读取、静态断言和散列复核，不运行新链、G1/G2，不改正式 32、物理、旧 FAIL/PASS-COND 或结构性阴性。

- **固定版本与散列。** 云环境重附后新建独立 Git 目录，取当时的 `main` 并核定 `2dc019cacd4b123c078553addec52b543bfd97ea`，detached 稀疏检出 P2。父 `dc33042eaf9d7433ed82907d18c22ba3f1cf6631`、全仓树 `06f1be1d5e040d863848f49f12c8c2ddb47fa516`、P2 树 `e934364b3e2eef1357223092472356abeb3f9acd`。P2 248 个跟踪文件，前后状态干净。旧十组 **86/86**、[本组清单](../p2_evidence_owners_20261216/SHA256SUMS) **8/8**，合计 **94/94** 个清单条目；本组清单自身 SHA-256 `71ae721c276e8f0e708e1043f8782fc945b2f410106dea4047e952710b073a97`。增量是 8 份 Markdown 和 1 份清单；父/工程协议无差异。散列通过不替代实验正收。
- **[极值资格](../p2_evidence_owners_20261216/EXTREMUM.md)。** 在**同一浴、同一完整窗端点、预定等权母史**的抽象问题中，接受边际误差证书与理想零假设后才得 q≥29/300，眼下尚未认证真实 q。令标签两两独立，若同质边际可为 q₀，则全零最大值 32 条为 7621/33750（22.580741%），39 条为 55327/300000（18.442333%），均有达到构造。若强制边际不全相等且平均仍≥q₀，每个向量严格小于对应值，只保留这些值的**上确界**。独立枚举原命中总数与两位掩码，ε=1/1000 的全零质量分别为 20630047/91462500、149770189/813000000，并核固定平均与二阶矩减少 2ε²。未把它作实际频次、实现偏差或 S1 签收。未证两浴独立时不能把 δ² 当联合界；两浴全零都等于某一同一事件时交集可达 δ，自由耦合可使并集达 2δ。双浴都全零的 N=78 数值 112241/1080000 另需含跨浴的逐对独立及统一合并口径。
- **[短窗与 W](../p2_evidence_owners_20261216/W.md)。** 有符号尾段加减包络、边界等号及小窗“大→零”和“小→大”反例复算一致。仅合格正负完整包络可过偏差关；小窗差的布尔判定没有搬到百万票。实际输入律、相同来源读出与整窗证书仍未齐；9.903%/双浴各39只是条件算术。
- **[账本共模](../p2_evidence_owners_20261216/LEDGER.md) 与[号段](../p2_evidence_owners_20261216/RULES.md)。** 四类共模例是纸面测试向量；逐行一致不能排共用未审导出、身份映射、时窗或排序去重。本检出无新 G2 数据或验收。核 [1240 原表](../p2_scope_and_sharpness_20261216/FINAL_APPROVAL_1240.md#L11-L16) 及本版：E3 原号资格只供裁定、不签 R3；本版排除预批 E4 的入口，须待 E3 新签收，再裁 E4 资格并另批 R4。R1–R4 留空，未见本提交有签发回执，不推断其他渠道。旧混用与事后前置不追认。
- **[文献小例](../p2_evidence_owners_20261216/READING.md) 与私库分开。** Random123 的均匀排列例 TV=151/256，共浴构造全零 50.039614081% 对联合 IID 3.433683820%，完整原始字支持反例下界 1−2⁻⁶⁴，均为静态复算，不给当前引擎的跨母史证明。[另行现场权威库复核](CATALOGUE.md) 报 `quick_check=ok`，#328 v3 原件 SHA-256 `ae96057582c0543b12e1bbe2034424c07c0c0bb012dd74e59f20c6da399cdf86`，正文短语 `trace equivalence` 命中 20 片段。Git 检出仅核文件中归档声明；私有 PDF/TSV/FTS 与 Git 静态复现分开。20 只证正文可检索。

## 复现命令

Bash，Git 2.56.1、Python 3.12.16。本轮先取 `main` 后断言钉住的提交；下列可直接抓钉住的全长提交，主分支更新后仍可复用。各段同一 shell 依次运行，不读取私库、不发种或运行任何原生引擎。

```bash
set -euo pipefail
W=$(mktemp -d "$PWD/clean-2dc01.XXXXXXXX")
SHA=2dc019cacd4b123c078553addec52b543bfd97ea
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
D=p2_evidence_owners_20261216
Q=p2_evidence_boundaries_20261216
test "$(git rev-parse HEAD)" = 2dc019cacd4b123c078553addec52b543bfd97ea
test -z "$(git branch --show-current)"
test -z "$(git status --porcelain --untracked-files=all)"
test -z "$(git diff --name-only HEAD^ HEAD -- PROTOCOL.md engineering_v01/PROTOCOL.md)"
for d in p2_evidence_route_20261216 p2_bias_independence_20261216 p2_decision_audit_20261216 p2_review_20261216 p2_followup_20261216; do
    (cd "$d"; printf '%s ' "$d"; sha256sum -c --strict SHA256SUMS | wc -l)
done
sha256sum -c --strict p2_decision_20261216/SHA256SUMS | wc -l
for d in p2_first_hit_usage_20261216 p2_exact_review_20261216 p2_scope_and_sharpness_20261216 "$Q" "$D"; do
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
from math import comb, prod
from pathlib import Path
import re
q,e=F(29,300),F(1,1000)
u,v=e/(1-q),e/q
for n,a,p0 in [(32,3,F(7621,33750)),(39,4,F(55327,300000))]:
    m=n*q
    s=n*(n-1)*q*q
    law={0:p0,a:m-s/a,a+1:(s-(a-1)*m)/(a+1)}
    assert min(law.values())>=0 and sum(law.values())==1
    by_count={}
    # Enumerate old weight k, original bits x,y and post-mask bits i,j.
    for k,w in law.items():
        for x,y in product(range(2),repeat=2):
            left=k-x-y
            if not 0<=left<=n-2: continue
            prob=w*F(comb(n-2,left),comb(n,k))
            px=F(1) if x else u
            py=1-v if y else F(0)
            for i,j in product(range(2),repeat=2):
                k2=left+i+j
                by_count[k2]=by_count.get(k2,F(0))+prob*(px if i else 1-px)*(py if j else 1-py)
    assert sum(by_count.values())==1 and sum(k*w for k,w in by_count.items())==m
    assert sum(k*(k-1)*w for k,w in by_count.items())==s-2*e*e
    assert by_count[0]==p0*(1-u)
    assert by_count[0]<=p0-2*e*e/(a*(a+1))<p0
    print(n,'attained homogeneous',p0,'heterogeneous at epsilon',e,by_count[0])
delta=F(55327,300000)
assert 0<delta**2<delta<2*delta<1
assert F(1)-F(prod((8,7,6,5)),8**4)==F(151,256)
T=10**6
assert (1+F(T,T-1))>2 and F(1,T)<F(1,300)
old=Path('p2_scope_and_sharpness_20261216/FINAL_APPROVAL_1240.md')
new=Path('p2_evidence_owners_20261216/RULES.md')
assert re.findall(r'^\| R([1-4]) / ([^|]*?) \|',old.read_text(),re.M)==[(str(i),'空') for i in range(1,5)]
assert all(x in new.read_text() for x in ('未批准 R3','E4 此刻既不表决号段','R1–R4 均空','其后才请 Rino 裁 E4 号段'))
for f in new.parent.glob('*.md'):
    for l in re.findall(r'\]\(([^)]+)\)',f.read_text()):
        assert l.startswith(('http','#')) or (f.parent/l.partition('#')[0]).exists(),(f,l)
print('pending tickets, E4 deferral, all new relative links: OK')
PY
test -z "$(git status --porcelain --untracked-files=all)"
```
