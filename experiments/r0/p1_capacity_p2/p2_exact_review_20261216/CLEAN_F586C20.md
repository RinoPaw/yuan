# f586c20 独立复现｜2026-12-16

**P2 HOLD，槽 5 负筛未决。** 旧清单 51/51，新加 9/9，合计 60/60。关键数值一致，发现 1 处文献相对链接错名。只做静态复算和只读核验；不发种、不启动 G1/G2、不改历史阴性、FAIL 或 PASS-COND。

## 结果与差异

- **版本。** 新建 detached 稀疏检出 `f586c20ec03ffcf0f43d306da477bcdfda7eea81`，父 `347b1272b5790c4e025b2de1aa4a5470b68a852b`。全仓树 `97cb2aeb9ed5538906ea8586743f1edb1a627046`，P2 子树 `afa0ae46c661477ced8eec4fe93a3eada16b14ea`，前后工作区干净。增量仅 8 份 Markdown、1 份静态用例脚本、1 份散列清单。父批六组 9+8+8+8+7+11 项均通过；[新增清单](../p2_first_hit_usage_20261216/SHA256SUMS)自身 SHA-256 `a4e8895897b507102b7245e1f49fa984f09171237eccc11b26bfbe6251b48d6f`。60 指清单所列项，P2 共 210 个跟踪文件；散列相同只证明文件一致。
- **[独立性](../p2_first_hit_usage_20261216/INDEPENDENCE_LIMITS.md)。** 重跑归档脚本，另以阶乘矩复验：均匀放置 X 个命中时，E[X]/N=1/10、E[X(X−1)]/[N(N−1)]=1/100；整数支撑上 20·1[X=0]≤(X−4)(X−5)，在 0、4、5 取等。两两独立下 N=32、39 全零概率分别可达 27/125=21.6%、181/1000=18.1%，联合独立时为 3.433684%、1.642320%。这些是给定边际的数学反例。16 个故障用例中 10 个显式拦截；别名、类型与空白、隐含批次联合律各两例仅返回 REVIEW。**16 个均未决**，脚本断言成功只表示复现预期返回；人工复核标签无签收效力。
- **[同件使用](../p2_first_hit_usage_20261216/TRUE_USE_FORMAL.md)。** 仅首两票可生，下一票使用率 1/2。按基线、只减退出、只加速的顺序，乘 128 后两项贡献为 (16,4)、(16,11)、(24,3)，累计先退出率依次为 160/256、27/256、144/256。两干预的增量均为 7/128，分解为 (0,+7) 与 (+8,−1)。同一总增量无法鉴别两类机制，不能推翻一步直接开通的旧结构性阴性。
- **[逐票界](../p2_first_hit_usage_20261216/WINDOW_STATIC_PACKET.md)。** T=10⁶，同初态、全部 1/300 给该段时，统一充分线为 1−(299/300)^(1/T)；用归档有理数交错截断核界，另独立算得约 3.338901259940502×10⁻⁹。取 3.34×10⁻⁹ 时乘积上界为 0.003334428410328>1/300，不能用显示近似放行，也未证实际误差超限。随机输入律、来源等价、整窗误差及跨母联合独立均待证。9.903%/39 条仅作条件算术。
- **[决策单](../p2_first_hit_usage_20261216/RINO_FIVE_VERSION_ONE_PAGE.md)。** 第 11–14 行 R1–R4 各出现一次，状态均为“空”，与父版一致。本次增量未见批准回执。“建议批准”“另批”“签收后”均有前提，不表示 A–D 规则生效、已执行或已签收；旧混用链和事后前置未获追认。32 正式种子冻结。
- **外库与勘误。** [#327 原记录](../p2_first_hit_usage_20261216/MAZOUZ_CATALOGUE_327.md)第 11 行的 `NEXT_READING_1201.md` 路径不存在，正确链接是 [READING_NEXT_1201.md](../p2_evidence_route_20261216/READING_NEXT_1201.md)。原档及散列不回写。私有 PDF、TSV、FTS 不属于该检出；本轮 #328 前按原记录 SQL 在外库另核 327 条快照，TSV SHA-256 `9bc91c50bf673c9642e29e910e539873861a3f5e237aca78514a600ecf0a5354`。正文短语 `dynamic obstacles` (#327) 命中 16 段、`conditional probabilities` (#326) 命中 9 段，#325/#324/#323/#298 分别为 5/10/8/0；#298 仍 PENDING。命中数只证检索状态。后续快照见[本轮馆藏记录](BIAN_ABATE_CATALOGUE_328.md)，切换快照时须同步替换总条数及散列预期。

## 复现命令

Bash，Git 2.56.1、Python 3.12.16。在新目录运行；下列代码仅复现上述固定 Git 版本，不访问私有文献库。提取的 Python 段已在该版本逐行审读，仅做算术断言。

```bash
set -euo pipefail
W=$(mktemp -d "$PWD"/clean-f586.XXXXXXXX)
SHA=f586c20ec03ffcf0f43d306da477bcdfda7eea81
P=experiments/r0/p1_capacity_p2
git init -q "$W/src"
cd "$W/src"
git remote add origin https://github.com/RinoPaw/yuan.git
git -c protocol.version=2 fetch --filter=blob:none --depth=2 --no-tags origin "$SHA"
git sparse-checkout init --no-cone
git sparse-checkout set --no-cone "/$P/"
git checkout --detach FETCH_HEAD
test "$(git rev-parse HEAD)" = "$SHA"
cd "$P"
set -euo pipefail
export GIT_NO_LAZY_FETCH=1 GIT_OPTIONAL_LOCKS=0
D=p2_first_hit_usage_20261216
E=p2_evidence_route_20261216
git --version; python3 --version
test -z "$(git status --porcelain)"
test -z "$(git branch --show-current)"
git rev-parse HEAD HEAD^ 'HEAD^{tree}' HEAD:experiments/r0/p1_capacity_p2
git diff --no-renames --name-status HEAD^ HEAD
git ls-files | wc -l
for d in "$E" p2_bias_independence_20261216 p2_decision_audit_20261216 p2_review_20261216 p2_followup_20261216; do
    (cd "$d"; sha256sum -c --strict SHA256SUMS | wc -l)
done
sha256sum -c --strict p2_decision_20261216/SHA256SUMS | wc -l
(cd "$D"; sha256sum -c --strict SHA256SUMS | wc -l; sha256sum SHA256SUMS)
grep -nE '^\| R[1-4] / 空 ' "$D/RINO_FIVE_VERSION_ONE_PAGE.md"
python3 -I -B "$D/independence_cases.py"
awk '/^~~~python$/{f=1;next} /^~~~$/{f=0} f' "$D/WINDOW_STATIC_PACKET.md" | python3 -I -B
python3 -I -B - <<'PY'
from decimal import Decimal as D, getcontext
from fractions import Fraction as F
from pathlib import Path
import re
old=Path("p2_evidence_route_20261216")
new=Path("p2_first_hit_usage_20261216")
for f in [old/"RINO_FINAL_ONE_PAGE.md",new/"RINO_FIVE_VERSION_ONE_PAGE.md"]:
    assert re.findall(r'^\| R(\d+) / ([^|]+?) \|', f.read_text(),re.M)==[(str(i),'空') for i in range(1,5)]
for f in new.glob("*.md"):
    for i,line in enumerate(f.read_text().splitlines(),1):
        for link in re.findall(r'\]\(([^)]+)\)',line):
            if not link.startswith(('http','#')) and not (new/link.partition('#')[0]).is_file():
                print('missing', f.name,i,link)
assert (old/"READING_NEXT_1201.md").is_file()
for n,y in [(32,(27,90,8,125)),(39,(181,195,624,1000))]:
    law={k:F(w,y[3]) for k,w in zip((0,4,5),y)}
    a=sum(k*v for k,v in law.items())
    b=sum(k*(k-1)*v for k,v in law.items())
    assert sum(law.values())==1 and a/n==F(1,10) and b/(n*(n-1))==F(1,100)
    assert all((k-4)*(k-5)>=20*(k==0) for k in range(n+1))
    assert law[0]==(b-8*a+20)/20
    print(n,law[0],float(F(9,10)**n))
rows=[]
for b,d in [(F(1,4), F(1,2)),(F(1,4),F(1,16)),(F(3,8),F(1,2))]:
    w=1-b-d
    rows.append((64*b,64*w*b,256*(d+w*d)))
assert rows==[(16,4,160),(16,11,27),(24,3,144)]
assert [(x+y-20)/128 for x,y,z in rows[1:]]==[F(7,128)]*2
getcontext().prec=45
print('threshold',1-(D(299)/300)**D('1e-6'),'rounded bound',1-(1-D('3.34e-9'))**1000000)
PY
test -z "$(git status --porcelain)"
```
