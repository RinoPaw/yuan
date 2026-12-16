# c631a99 干净检出复核｜12:51 批次

**P2 HOLD、S1 槽 5 负筛未决，R1–R4 归档仍空。** 干净检出 69/69 旧清单项、新增 9/9 一致；仅做静态验证，未发种或启链，正式 32 与旧阴性、FAIL、PASS-COND 不动。

## 对账

- **版本和散列。** 实际在云端全新 Git 目录从 GitHub 抓取 `main`，即时 `main=c631a99d7d6817bfcb52e7c91e9ab959d2ed675a`，核定后 detached 稀疏取 P2；父提交 `7281d7376267770c0e191c122e1e77e26a8e4d41`、全仓树 `5c7048614b401e858beb633e30121c3a4e2159b7`、P2 树 `4e14fd6831dc9b2e43e4b4d3d7cf38ef62151371`。前后干净，230 个 P2 跟踪文件；本批仅新增 8 个 Markdown、1 个静态脚本和 1 个清单。八旧组 51+9+9＝69/69，本组 9/9，**合计 78/78 个清单条目**；本组清单自身 SHA-256 `89d37f86a1f35101c52c83590750fea122809511a595f2f7d6ff26500d207d97`。文件一致不等于覆盖全部文件、实验通过或联合独立。
- **[W 的验收线](../p2_scope_and_sharpness_20261216/W_REUSE_REVIEW.md)。** 交错有理夹逼复现：初态零差且整笔 1/300 归逐票时，乘积保证线 `1−(299/300)^(1/1000000)` 严格位于 (3.338901259940501, 3.338901259940502)×10⁻⁹；3.34×10⁻⁹ 超过此充分线，不能推得真实偏差越线。直接路线两向差取最大，包络与拆桥不重复计。随机输入律、来源等价及全窗证书缺件，1% 校准风险不替代概率偏差证书。
- **[概率和检查器](../p2_scope_and_sharpness_20261216/SIX_CASE_CLASSIFICATION.md)。** q=29/300＝0.1−1/300，仅两两独立且同一边际时，N=32/39 全零分别最大 **7621/33750（22.580741%）/55327/300000（18.442333%）**。重新以整数二次上包络证明上界、均匀子集和精确矩验证达到，未把构造值直接写成上界。扩展到不同 qᵢ≥29/300：用相互独立且与全家命中标签独立的稀释门，概率 q/qᵢ；稀释后边际相同、仍两两独立、全零概率不降，故上述保守上界也适用该数学类。并不声称实际母史有这些假设。若实现已证偏差且 32/39 条完整母史联合独立同分布，空零最坏概率才分别是 3.864890%/1.897027%，对应 .04/.02 条件门；32 条条件排除界 9.902949%，39 条（每浴）9.877482%，均未解锁。静态守卫的 32/39 两组按预期挡错型、空引用、别名错地址，隐藏联合依赖仍给 REVIEW，不能据此签联合律。
- **[原号与票](../p2_scope_and_sharpness_20261216/FINAL_APPROVAL_1240.md)。** [父 §10](../PROTOCOL.md#L1499-L1527)要求排除已用号，明确例外是同一观察器对的开关共号；[工程 §2](../engineering_v01/PROTOCOL.md#L7-L8)原号段是原批计划。E3 原 2026121673–1678 六对 120 万；E4 原 2026121625–1672 48 条，首波只取六格 k=0，含 E3 720 万；全量 4920 万、余 42 条不缩减。纸面号段、预算和建议复验不构成跨批放行。应分票裁同格用途/新旧批次绑定及复用或修订新号。要计父门，先满足父 §13/P2-2 正序；新 E3 签收后排程前才审同构建 R4；仅工程回归不记正收。1225 版与 c631a99 版 R1–R4 第 11–14 行均空。本检出及新增档中未见逐票批准回执，不推断其他渠道不存在；本轮也未基于外部回执行动。规则批准不代签执行、不追认旧混用或事后前置。
- **[文献与错链](../p2_scope_and_sharpness_20261216/CATALOGUE_328_INTERVALMDP.md)。** 固定 Git 版核到 #328 作者公开 v3 的许可、原件散列和索引声明；在这份 Git 检出中没有私库 PDF 或正文索引。另行[权威库只读复核](CATALOGUE_RECHECK.md)实际核 SQLite `quick_check=ok`，正文列 `text:"trace equivalence"` 对 `doc_id='328'` 得 **20 片段**，原件 SHA-256 `ae96057582c0543b12e1bbe2034424c07c0c0bb012dd74e59f20c6da399cdf86`，#298 PENDING。20 代表可搜片段；不证明已读透、定理适用实际 W 或有任意转发许可。前档 #327 的 `NEXT_READING_1201.md` 路径仍不存在，原档不回写，校正目标 [READING_NEXT_1201.md](../p2_evidence_route_20261216/READING_NEXT_1201.md)有效。已审读并重跑本批文献两份数学小例（无论文实测复现）：等分 1/214/215 盒边界分别为 501/1000、357/107000、143/43000；行自由外包/同参约束分别 [4/25,9/25]/[6/25,1/4]。

## 可复现命令

Git 2.56.1、Python 3.12.16。本轮抓取 `main` 后选中固定提交；下列命令直接钉同一提交，便于主分支更新后重现。三段在同一 Bash 中依次运行。只运行审读过的标准库静态断言；不读私库、不跑原生引擎或动力学。

```bash
set -euo pipefail
W=$(mktemp -d "$PWD/clean-c631.XXXXXXXX")
SHA=c631a99d7d6817bfcb52e7c91e9ab959d2ed675a
P=experiments/r0/p1_capacity_p2
git init -q "$W/src"; cd "$W/src"
git remote add origin https://github.com/RinoPaw/yuan.git
git -c protocol.version=2 fetch --filter=blob:none --depth=2 --no-tags origin "$SHA"
git sparse-checkout init --no-cone
git sparse-checkout set --no-cone "/$P/"
git checkout --detach FETCH_HEAD
git rev-parse HEAD HEAD^ 'HEAD^{tree}' HEAD:"$P"
git ls-tree -r HEAD "$P" | wc -l
git diff --no-renames --name-status HEAD^ HEAD
cd "$P"
```

```bash
set -euo pipefail
export GIT_OPTIONAL_LOCKS=0 GIT_NO_LAZY_FETCH=1
D=p2_scope_and_sharpness_20261216
Q=p2_exact_review_20261216
test "$(git rev-parse HEAD)" = c631a99d7d6817bfcb52e7c91e9ab959d2ed675a
test -z "$(git branch --show-current)"
test -z "$(git status --porcelain --untracked-files=all)"
for d in p2_evidence_route_20261216 p2_bias_independence_20261216 p2_decision_audit_20261216 p2_review_20261216 p2_followup_20261216; do
    (cd "$d"; echo "$d"; sha256sum -c --strict SHA256SUMS | wc -l)
done
sha256sum -c --strict p2_decision_20261216/SHA256SUMS | wc -l
for d in p2_first_hit_usage_20261216 "$Q" "$D"; do
    (cd "$d"; echo "$d"; sha256sum -c --strict SHA256SUMS | wc -l; sha256sum SHA256SUMS)
done
grep -nE '^\| R[1-4] / 空 ' "$D/FINAL_APPROVAL_1240.md"
python3 -I -B "$D/six_case_guard.py"
awk '/^~~~python$/{f=1;next} /^~~~$/{f=0} f' "$D/W_REUSE_REVIEW.md" | python3 -I -B
test -z "$(git status --porcelain --untracked-files=all)"
awk '/^~~~python$/{f=1;next} /^~~~$/{f=0} f' "$D/NEXT_PRIMARY_1240.md" | python3 -I -B
awk '/^```python$/{f=1;next} /^```$/{f=0} f' "$D/CATALOGUE_328_INTERVALMDP.md" | python3 -I -B
```

另从有理数与号段定义独立复算，不运行发种或调度代码：

```bash
python3 -I -B - <<'PY'
from decimal import Decimal as D, getcontext
from fractions import Fraction as Q
from math import comb
from pathlib import Path
import re

T,b=10**6,Q(1,300)
getcontext().prec=55
print('d*',1-(D(299)/300)**D('1e-6'))
# Check exact lower/upper rational brackets with odd/even truncation.
def S(x,k):
    return sum((-1)**(j+1)*comb(T,j)*x**j for j in range(1,k+1))
assert S(Q('3.338901259940501e-9'),7)<b<S(Q('3.338901259940502e-9'),6)
assert S(Q('3.34e-9'),2)>b

q=Q(29,300)
for n,k,top,alpha in [(32,3,Q(7621,33750),Q(1,25)),(39,4,Q(55327,300000),Q(1,50))]:
    m,v=n*q,n*(n-1)*q*q
    law={k:m-v/k,k+1:(v-(k-1)*m)/(k+1)}
    law[0]=1-sum(law.values())
    assert min(law.values())>=0 and sum(law.values())==1
    assert sum(x*w for x,w in law.items())==m and sum(x*(x-1)*w for x,w in law.items())==v
    assert all((x-k)*(x-k-1)>=k*(k+1)*(x==0) for x in range(n+1))
    assert (v-2*k*m+k*(k+1))/(k*(k+1))==law[0]==top
    nmin=next(j for j in range(1,100) if (1-q)**j<alpha)
    assert n==nmin and (1-q)**n<alpha<top
    print(n, 'pairwise upper and attainable', top, 'IID zero', float((1-q)**n))
# Do not use the rounded percent or count as an unconditional pass.
print('32 alpha=.05 iid upper', 1-D('.05')**(D(1)/32))
print('32 alpha=.04 plus budget', 1-D('.04')**(D(1)/32)+D(1)/300)
print('39 alpha=.02 plus budget', 1-D('.02')**(D(1)/39)+D(1)/300)

eq = [2026121673+a for a in range(6)]
off = [2026121625+8*a+k for a in range(6) for k in range(8)]
first = off[::8]
assert len(set(eq+off))==54 and set(eq).isdisjoint(off)
assert first==[2026121625,2026121633,2026121641,2026121649,2026121657,2026121665]
assert len(eq)*2*10**5 + len(first)*T==7_200_000
assert len(eq)*2*10**5 + len(off)*T==49_200_000 and len(off)-len(first)==42
print('candidate E3=1.2M, E3+first=7.2M, total=49.2M; not an authorization')
old=Path('p2_exact_review_20261216')
cur=Path('p2_scope_and_sharpness_20261216')
for f in [old/'RINO_RULES_FINAL.md',cur/'FINAL_APPROVAL_1240.md']:
    assert re.findall(r'^\| R(\d+) / ([^|]+?) \|',f.read_text(),re.M)==[(str(i),'空') for i in range(1,5)]
for d in (old,cur):
    for f in d.glob('*.md'):
        for l in re.findall(r'\]\(([^)]+)\)',f.read_text()):
            assert l.startswith(('http','#')) or (d/l.partition('#')[0]).exists(), (f,l)
assert not Path('p2_evidence_route_20261216/NEXT_READING_1201.md').exists()
assert Path('p2_evidence_route_20261216/READING_NEXT_1201.md').is_file()
for title in ('BIAN_ABATE_CATALOGUE_328.md','CATALOGUE_328_INTERVALMDP.md'):
    f = old/title if (old/title).exists() else cur/title
    assert 'ae96057582c0543b12e1bbe2034424c07c0c0bb012dd74e59f20c6da399cdf86' in f.read_text()
print('R1-R4 empty; old #327 typo persists and corrected target resolves; Git records #328 digest')
PY
test -z "$(git status --porcelain --untracked-files=all)"
```
