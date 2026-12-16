# dc33042 干净检出复核｜13:03 批次

**P2 HOLD、S1 负筛未决，R1–R4 归档留空。** 静态复核完成；未用正式种子、未启新链、G1/G2 或改写旧阴性和 FAIL/PASS-COND。

## 对账结果

- **固定版本。** 云环境重附后，在独立 Git 目录抓取时 `main` 正是 `dc33042eaf9d7433ed82907d18c22ba3f1cf6631`，核定后 detached 稀疏检出 P2。父 `c631a99d7d6817bfcb52e7c91e9ab959d2ed675a`，全仓树 `2a6b24b1e9cd0bd7842d15f2584342d80dcf22ff`，P2 树 `0f76758967f29323438659f20200a62e10e3c0a3`。前后状态干净，P2 239 个跟踪文件。与父相比仅新增 9 个 Markdown/清单文件，父和工程协议无改。
- **清单。** 旧九组 9+8+8+8+7+11+9+9+9＝**78/78**；[本组清单](../p2_evidence_boundaries_20261216/SHA256SUMS) **8/8**，合计 **86/86 个清单条目**，本组清单自身 SHA-256 `04bc27dbcaea0ca5719b9791294b7826f6d2dfd392bb9b910d05ae57d095a3af`。两批各列相对链接可解析；历史 #327 的错名仍按旧文献勘误处理，未回写旧档。清单通过只证列明文件的字节一致。
- **[全零极值](../p2_evidence_boundaries_20261216/PAIRWISE_EXTREMUM.md)。** 给定边际 29/300、浴内仅两两独立，N＝32 和 39 的可达最大值分别为 7621/33750（22.580741%）和 55327/300000（18.442333%），经有理数矩、构造及整数上包络复算。若另证全部 78 个标签逐对独立，同边际下双浴同时全零的数学可达最大值为 112241/1080000（10.392685%）。仅分别证明浴内两两独立时不能套 N＝78 或 δ²；两浴各有全零概率 δ＝55327/300000 的构造，其交集可达 δ，并集可达 2δ。异质边际的二阶修正和固定向量的最优值有别。以上均不估实际引擎概率；q=29/300 来自尚待证明的误差假设。
- **[W 证书](../p2_evidence_boundaries_20261216/W_CERTIFICATE_REVIEW.md)。** 逐票精确线、H/N/U 吸收包络、双向最坏差、重叠和不交未知质量的区别、拆桥余量 1/3,000,000 都重跑一致；严格比较 u<â 的离散网格接受率是 ceil(mâ)/m（复核有理示例）。这些是技术算式；真正的随机输入律、起点及来源判读等价、整窗包络仍缺。Kiefer 正式版映射的玩具差 1/200、3/800、9/3200 复现，证前两窗超、第三窗入 1/300；不外推到真实百万票。两两独立反例阻断二项资格，9.903%/39 仍为条件算术。
- **[真用](../p2_evidence_boundaries_20261216/TRUE_USE_THREE_CHECKS.md)。** 首两票的 128 倍计数 (16,4)→(16,11)/(24,3)，两干预各增 7/128。漏一票再复制另一票的逻辑用例重算，总条数相等但多重集合不等。没有实际 G2 全票入口、独立差分和运行读集证书，无通过或执行含义。
- **[E3/E4 待裁](../p2_evidence_boundaries_20261216/DECISION_E3_E4.md)。** [1240 原表](../p2_scope_and_sharpness_20261216/FINAL_APPROVAL_1240.md#L11-L16) 四票每票一行，均空；本提交仅新增裁定候选，没找到签收或授权回执，不推断其他渠道。原工程档已注明跨批重复是回归验证、不增独立样本。核 E3 12×10 万，E4 48×100 万，累计首波 720 万、全量 4920 万；这两段分别需号段裁定和 R3/R4 另批，R4 还须等 E3 正收及上游证据。无正收追认，不复用旧批准。规则升格需实际回执。
- **文献单独复核。** Git 核到 #328 归档记录；私库正文不在检出范围。同期[权威库只读复核](CATALOGUE.md)用 `PRAGMA quick_check` 得 `ok`；`doc_id='328'` 正文 `text:"trace equivalence"` 命中 **20**，PDF SHA-256 `ae96057582c0543b12e1bbe2034424c07c0c0bb012dd74e59f20c6da399cdf86`，与版本记录一致。#298 不用 #323 替代。20 仅表示索引片段，非算法证据。

## 复现命令

Git 2.56.1、Python 3.12.16。实际先抓 `main` 后核定短号，以下钉完整提交，便于远端主分支更新后复用。三段在同一 Bash 中依次运行；不运行模拟、试验或分配随机根，不读取私库。

```bash
set -euo pipefail
W=$(mktemp -d "$PWD/clean-dc330.XXXXXXXX")
SHA=dc33042eaf9d7433ed82907d18c22ba3f1cf6631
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
D=p2_evidence_boundaries_20261216
Q=p2_scope_and_sharpness_20261216
test "$(git rev-parse HEAD)" = dc33042eaf9d7433ed82907d18c22ba3f1cf6631
test -z "$(git branch --show-current)"
test -z "$(git status --porcelain --untracked-files=all)"
test -z "$(git diff --name-only HEAD^ HEAD -- PROTOCOL.md engineering_v01/PROTOCOL.md)"
for d in p2_evidence_route_20261216 p2_bias_independence_20261216 p2_decision_audit_20261216 p2_review_20261216 p2_followup_20261216; do
    (cd "$d"; printf '%s ' "$d"; sha256sum -c --strict SHA256SUMS | wc -l)
done
sha256sum -c --strict p2_decision_20261216/SHA256SUMS | wc -l
for d in p2_first_hit_usage_20261216 p2_exact_review_20261216 "$Q" "$D"; do
    (cd "$d"; printf '%s ' "$d"; sha256sum -c --strict SHA256SUMS | wc -l; sha256sum SHA256SUMS)
done
python3 -I -B "$Q/six_case_guard.py"
awk '/^~~~python$/{f=1;next} /^~~~$/{f=0} f' "$Q/W_REUSE_REVIEW.md" | python3 -I -B
awk '/^~~~python$/{f=1;next} /^~~~$/{f=0} f' "$D/W_CERTIFICATE_REVIEW.md" | python3 -I -B
awk '/^~~~python$/{f=1;next} /^~~~$/{f=0} f' "$D/NEXT_PRIMARY_KIEFER.md" | python3 -I -B
awk '/^```python$/{f=1;next} /^```$/{f=0} f' "$D/PAIRWISE_EXTREMUM.md" | python3 -I -B
test -z "$(git status --porcelain --untracked-files=all)"
```

```bash
python3 -I -B - <<'PY'
from collections import Counter
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import re
from re import findall

for name in ('p2_exact_review_20261216/RINO_RULES_FINAL.md',
             'p2_scope_and_sharpness_20261216/FINAL_APPROVAL_1240.md'):
    assert findall(r'^\| R([1-4]) / ([^|]*?) \|',Path(name).read_text(),re.M)==[(str(i),'空') for i in range(1,5)]

q=F(29,300)
for n,want in [(32,F(7621,33750)),(39,F(55327,300000)),(78,F(112241,1080000))]:
    m=n*q
    s=m+n*(n-1)*q*q
    laws=[]
    for i,j in combinations(range(1,n+1),2):
        a,b=(j*m-s)/(i*(j-i)),(s-i*m)/(j*(j-i))
        z=1-a-b
        if min(a,b,z)>=0: laws.append((z,i,j))
    z,i,j=max(laws)
    assert z==want and z==(s-(i+j)*m+i*j)/(i*j)
    assert all((x-i)*(x-j)>=i*j*(x==0) for x in range(n+1))
    print(n, 'sharp pairwise P(all zero)', z, 'support', (0,i,j))

delta=F(55327,300000)
for both in (F(0),delta):
    zero=(both,delta-both,delta-both,1-2*delta+both)
    assert min(zero)>=0 and sum(zero)==1
    assert zero[0]+zero[1]==zero[0]+zero[2]==delta
    print('two-bath intersection', both, 'union', sum(zero[:3]))
old_pairs = [(F(1,4),F(1,2)),(F(1,4),F(1,16)),(F(3,8),F(1,2))]
birth = [(F(1,2)*b,F(1,2)*b*(1-b-d)) for b,d in old_pairs]
assert [tuple(128*x for x in arm) for arm in birth]==[(16,4),(16,11),(24,3)]
assert [sum(arm)-sum(birth[0]) for arm in birth[1:]]==[F(7,128)]*2
assert len(('ra','rb'))==len(('rb','rb')) and Counter(('ra','rb'))!=Counter(('rb','rb'))
print('two 7/128 nulls and count-masking counterexample: OK (static)')
e3=set(range(2026121673,2026121679))
e4=set(range(2026121625,2026121673))
assert len(e3)==6 and len(e4)==48 and not (e3 & e4)
assert 2*len(e3)*10**5+6*10**6==7_200_000
assert 2*len(e3)*10**5+len(e4)*10**6==49_200_000
assert '固定工程种子重复只验证修正' in Path('native_engineering_20261216/v2/REVIEW_ADDENDUM.md').read_text()
print('R1-R4 empty; old reuse documented; arithmetic checked, no execution permission')
PY
test -z "$(git status --porcelain --untracked-files=all)"
```
