# 9bc6e44 干净检出与独立复核

2026-12-16。**P2 HOLD。** 旧包和候选公式的数值相符；两种置信口径、检查点与实发事件、提案与批准必须分开。没有重启任何链、抽签、解冻正式 32、改变物理或启动 G1/G2。

## 核对结果

|对象|实查与差异|
|---|---|
|授权|[待批清单](../p2_review_20261216/P2_PENDING.md)第 3、5、25、27–34 行明确“执行票全部留空”“均非已签收”“全部待批”。A–D 是规则提案，E 沿用统一包。R1–R4 只有拟授权范围，未见绑定批准范围、版本 SHA、UTC 的新票或新 E3 上游回执。检查范围限这次检出的 P2 文件，不推断仓外记录。|
|误读风险|R1“只准”、R3“仅批”、R4“事先批准”摘句容易读成已经放行；应读作“若获另批，最多允许…”。R4 的“事先”指在**新 E3 签收后、首条 E4 前**，不能预签。旧工程 v0.1 原批许可不授权新批。父 §13、工程 §1/§5、候选 D 分栏；旧混用链、事后前置和旧回归不升级，50k FAIL / 125k PASS-COND、旧阴性不变。|
|旧包计数|E3 6 对 physical、trace 逐字节相同，ON 61,158 条，12 臂 252 点。E4 六格 k=0 合计 1,206 点、707,327 次接受；余 42 链 8,442 点、4,909,882 次接受。累计提议按各链末时钟求和：120 万 → 720 万 → 4,920 万。E4 无 trace，不能把 9,648 检查点写成 5,617,209 次逐键回放。|
|峰值|旧 k=0 六格首 5,000 步峰均为 0；A3/DRIVE 的 k=0 与 k=4 首次**记录到各自最终峰**为 (805,000, 12)、(935,000, 15)，检查点不能定位具体事件票。首波按编号重分组，非旧排程前六条；首波无错不覆盖余链。高峰本身不触发失败，A2 任何三价才触发该项硬错。|
|槽 5|单浴 32 个完整独立母史**假设全零**：α=.05 无误差 8.936819899%；α=.04 无误差 9.569616060%；再加整窗偏差 1/300 为 9.902949393%（向上显示 9.903%）。两浴每项 α=.025、.020、.020 且加偏差，对应最小 N=36、38、39；最后一档 N=38 时 10.115942442%，39 时 9.877481757%。.01 是另留的校准错误预算，不能当成加到概率上的 1%。未证整窗偏差、非独立或缺窗均待核，非零未决。未观测任何新母史，不判 G1。|
|正文查询|依 [原版只读 SQL](../p2_review_20261216/CATALOGUE_324_AUDIT.md#只读复查命令) 与[本批权威库回读](CATALOGUE_RECHECK.md)：#324 `informative cluster size` 10，#323 `molecular crowding` 8，#298 同词 0，清单 SHA 相同。该步依赖独立存放的文献库，Git 单独检出不能复现 SQLite 命中。|

## 命令与归档边界

Bash、Python 3.12.16。新空目录 detached HEAD，按目标路径稀疏展开 P2，172 件；全仓树 `db45c6999ee0eed957e1df6ab130eac40872b3e3`、P2 树 `6f13f7ef5f728614da5e0ae0552a0876027103af`。前后状态均空，三份清单 8/8、7/7、11/11。旧 11 件不覆盖后补的一页决策单和独审，两者另核摘要与 [上轮独审](../p2_review_20261216/CLEAN_C9E3A5E.md) 相同。本次待批页 SHA-256 `6d8f73c538dc1fe5511fcc010b282b308efc68d21597b771c05de42f79c992be`。受控原包由持有者以 RAW 绝对路径传入；不上传。取回指定版本后离线执行，静态代码块已逐行检查，仅限此 SHA。

```bash
set -eo pipefail
: "${RAW:?set absolute path to native adapter tar.gz}"
export RAW
P=experiments/r0/p1_capacity_p2
W=$(mktemp -d "$PWD/clean-9bc.XXXXXXXX")
SHA=9bc6e44e70b019f967411cdbc83444fb1ed97df2
git init -q "$W/src"; cd "$W/src"
git remote add origin https://github.com/RinoPaw/yuan.git
git -c protocol.version=2 fetch --filter=blob:none --depth=1 --no-tags origin "$SHA"
git sparse-checkout init --no-cone; git sparse-checkout set --no-cone "/$P/"
git checkout --detach FETCH_HEAD; test "$(git rev-parse HEAD)" = "$SHA"
git rev-parse HEAD HEAD^{tree} HEAD:"$P"; git ls-files "$P" | wc -l
test -z "$(git status --porcelain)"; cd "$P"
(cd p2_review_20261216 && sha256sum -c SHA256SUMS)
(cd p2_followup_20261216 && sha256sum -c SHA256SUMS)
sha256sum -c p2_decision_20261216/SHA256SUMS
sha256sum p2_decision_20261216/{RINO_ONE_PAGE_DECISION,DECISION_MEMO_INDEPENDENT_AUDIT}.md
sha256sum p2_review_20261216/{P2_PENDING.md,SHA256SUMS} "$RAW"
git grep -nE 'R[1-4][ /（票，、：:]|C3[ab]|前瞻执行票|已签[发收]|已授权' -- '*.md'
cd p2_review_20261216
awk '/^python3 -B - <<.PY./{f=1;next} /^PY$/{f=0} f' STOP_AUDIT.md | python3 -B
awk '/^```python$/{f=1;next} /^```$/{f=0} f' SLOT5_NEGATIVE_PREREG.md | python3 -B
python3 -B - <<'PY'
from fractions import Fraction as Q
for a,b in [(Q(1,20),0),(Q(1,25),0),(Q(1,25),Q(1,300)),(Q(1,40),0),(Q(1,50),0),(Q(1,50),Q(1,300))]:
 z=Q(9,10)+b
 n=next(n for n in range(1,100) if z**n<a)
 print(a,b,n,*[f"{100*(1-float(a)**(1/k)+float(b)):.9f}%" for k in (32,n-1,n)])
PY
```

额外独立核查（同一目录）：取 v2 `snap` 中零基 24/25 两栏 accepted / tri_peak，逐文件核起止、步距、单调性和配对字节；不调用引擎。

```bash
python3 -B - <<'PY'
import os,tarfile

v={}; logs={}
with tarfile.open(os.environ['RAW']) as z:
 for m in z:
  if not m.isfile() or not m.name.startswith(('e3/','e4/')) or not m.name.endswith(('.physical','.trace')): continue
  assert m.name not in logs
  data=z.extractfile(m).read()
  logs[m.name]=(len(data.splitlines()),data)
  if m.name.endswith('.trace'): continue
  rows=[list(map(int,r.split()[:1]+r.split()[24:26])) for r in data.splitlines()]
  assert [t for t,x,y in rows]==list(range(0,rows[-1][0]+1,5000))
  assert rows==sorted(rows) and all(y<=b and x<=a for (_,x,y),(_,a,b) in zip(rows,rows[1:]))
  v[m.name]=rows[-1]
  if m.name.startswith('e4/') and m.name.endswith('_0.physical'): assert rows[1][2]==0
  if m.name in ['e4/a5_0.physical','e4/a5_4.physical']:
   print(m.name,next((t,y) for t,_,y in rows if y==rows[-1][2]))
tot=0
for d,K,H in [('e3',range(2),10**5),('e4',[0],10**6),('e4',range(1,8),10**6)]:
 keys=[f'{d}/a{i}_{k}.physical' for i in range(6) for k in K]
 w=[v.pop(k) for k in keys]
 assert all(t==H for t,x,y in w)
 tot+=sum(t for t,x,y in w)
 print(d,len(w),sum(logs[j][0] for j in keys),tot,sum(x for t,x,y in w),max(y for t,x,y in w))
assert not v and tot==49200000
for a in range(6):
 for suffix in ['trace','physical']:
  assert logs[f'e3/a{a}_0.{suffix}']==logs[f'e3/a{a}_1.{suffix}']
print('E3_ON',sum(logs[f'e3/a{a}_1.trace'][0] for a in range(6)))
print('E4_traces',sum(k.startswith('e4/') and k.endswith('.trace') for k in logs))
PY
git diff --check; git --no-optional-locks status --porcelain=v1 -uall
```
