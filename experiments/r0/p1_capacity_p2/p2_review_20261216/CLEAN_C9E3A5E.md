# c9e3a5e 干净检出与独立复算

2026-12-16。**P2 HOLD**。对已有资料做静态核对；旧 E3/E4 属工程回归，本文不签收、不追认、不重跑。没有抽票或调用模拟器、解冻正式种子、改动历史阴性及 FAIL / PASS-COND。独立区分仓内文件、私有原始包和现行检索库。

## 1. 干净检出及原文命令

Bash / Python 3.12.16，空目录、只展开 P2 子树，按全 SHA 分离 HEAD。复核前后 `git status --porcelain=v1 -uall` 均为空；全仓树 `c89db77e2fa0d025ef0c7536819932b1f48d79a8`，P2 树 `306c26b85bbc0fa09ab826b19a32e4c62f3d3b63`。RAW 用绝对路径，由原件持有人在仓外指定，取证包不进 Git。下载完成后静态核算可离线。

```bash
set -eo pipefail
: "${RAW:?set absolute path to the existing native adapter archive}"
export RAW
P=experiments/r0/p1_capacity_p2
W=$(mktemp -d "$PWD/clean-c9.XXXXXXXX")
printf 'W=%s\n' "$W"
SHA=c9e3a5eba80108fffbdf163240c26afa3a05e721
git init -q "$W/src"; cd "$W/src"
git remote add origin https://github.com/RinoPaw/yuan.git
git -c protocol.version=2 fetch --filter=blob:none --depth=1 --no-tags origin "$SHA"
git sparse-checkout init --no-cone
git sparse-checkout set --no-cone "/$P/"
git checkout --detach FETCH_HEAD
test "$(git rev-parse HEAD)" = "$SHA"
git rev-parse HEAD HEAD^{tree} HEAD:"$P"; test -z "$(git status --porcelain)"
cd "$W/src/$P"
(cd p2_followup_20261216 && sha256sum -c SHA256SUMS)
sha256sum -c p2_decision_20261216/SHA256SUMS
F=p2_followup_20261216
sha256sum "$RAW" "$F"/SHA256SUMS p2_decision_20261216/{SHA256SUMS,RINO_ONE_PAGE_DECISION.md,DECISION_MEMO_INDEPENDENT_AUDIT.md}
# 在上述特定检出中审阅后，只提取这三个文档各自唯一的静态 Python 块。
for f in RULES_CANDIDATE SLOT5_SENSITIVITY NEXT_METHOD_READING; do
  sed -n '/^```python$/,/^```$/p' "$F/$f.md" | sed '1d;$d' | python3 -B -
done
git diff --check
git status --porcelain=v1 -uall
```

- 同批清单 **7/7**、历史决策清单 **11/11** 一致；两清单本身的 SHA-256 依次为 `7685f3200c00f46b96dd9cd10c113a8c6d670e47f2a0c996ba1b9baf6c1dae09`、`cf035099cd6565e28b2b2bd839bf745c3a15e84fb38e79495fd97b98801c88e2`。
- 覆盖差异：旧 11 件清单不覆盖后补的一页决策单及独审，不能据该清单称全目录已核。本次按检出另记两者 SHA-256：`d0626ebd73b28bb1e680f427a5b15e94ed5933b3dcff452da2c0bdd4a682f6a5`、`ca6802c2a6fc52c32018115be796cdff42b1ee0079345b71e13fc9ec4404eee2`。不回填旧清单。
- 旧包 32,439,629 B，SHA-256 `74299a3cf18c4323f6edbf75f42a7202114639be3322f4bc83b6b4f14eede55b`。除原文按行计费外，另读全部 physical 首列，断言文件名集合无增删重名、起点为零、步距 5,000、各行末时钟与计划一致。

## 2. 结果与差异

|复算对象|读回 / 重算|可签边界|
|---|---|---|
|工程止损算术|旧 E3 12 臂 252 检查点、E4 的 k=0 六条 1,206 点、余 42 条 8,442 点，累计提议 120 / 720 / 4,920 万。E3 字节 3,486,762。E4 首波 / 全集历史接受 707,327 / 5,617,209，段数 1,200 / 9,600，按拟议格式估 14,533,733 / 115,889,991 B；短窗估 99,117 / 700,241 B。|计数一致。E4 估算没有生成逐事件流；R3、R4 仍分批待审，720 万不能代签余链。|
|槽 5|原 v2 两个充分预算 52,656 / 65,007，方差情景最小数 2,924 / 3,816 / 6,648 / 10,229 / 26,394。零见证 W 在 F=1/2/30 时最小 N=32/39/66。|同原稿。单浴假设全零时 U+1/300=0.0990294939309218（浮点末位差），需另证全窗偏差、独立性及完整记录。未观测 32 块，不是 G1 判定；非零返回未决。|
|G2/G3 方法行|母内先除 +1/12、总体后除 −1/8；剔除退出条件 1/7→1/4，累计 7/32→11/64；不等叉示例 1/2 对 1/4，票格实例放大后 437175/2 对 128868，比 1.6962124034。|按表中数字核算无差异。可变 R 项已用 E[v(M)/R(M)]。因果识别和精度都不能由反例代签。|

**额外验算**（上文同一目录，复查最小整数边界不依赖浮点取整）：

```python
from decimal import Decimal as D, getcontext
from fractions import Fraction as Q
import os,tarfile
getcontext().prec=42
for n,F in [(32,1),(39,2),(66,30)]:
 a=Q(1,25*F)
 assert Q(271,300)**n<a<Q(271,300)**(n-1)
 print(n,F,1-(D(1)/(25*F))**(D(1)/n)+1/D(300))
B=Q(1,8)
assert [(B/(1-d),B*(2-B-d)) for d in (B,4*B)]==[(Q(1,7),Q(7,32)),(Q(1,4),Q(11,64))]
assert (Q(2,4)-Q(4,12))/2==Q(1,12) and Q(2-4,4+12)==Q(-1,8)
assert (Q(1,1)+Q(0,3))/2==Q(1,2) and Q(1+0,1+3)==Q(1,4)
s={}
with tarfile.open(os.environ['RAW']) as z:
 for m in z:
  if m.isfile() and m.name.endswith('.physical') and m.name.startswith(('e3/','e4/')):
   assert m.name not in s
   ts=[int(row.split()[0]) for row in z.extractfile(m)]
   assert ts==list(range(0,ts[-1]+1,5000))
   s[m.name]=(ts[-1],len(ts))
tot=0
for d,K,H in [('e3',range(2),10**5),('e4',[0],10**6),('e4',range(1,8),10**6)]:
 keys=[f'{d}/a{i}_{k}.physical' for i in range(6) for k in K]
 v=[s.pop(k) for k in keys]
 assert all(t==H for t,j in v)
 tot+=sum(t for t,j in v)
 print(d,len(v),sum(j for t,j in v),tot)
assert not s and tot==49200000
```

## 3. #323 检索及状态审查

另在权威库以 SQLite `mode=ro` 复查：`PRAGMA quick_check` 为 ok。按 [清单回读](CATALOGUE_324_AUDIT.md) 的参数查询，`text:"molecular crowding"` 在 #323 的 56 片段中命中 8（页:段 0002:02、0003:01、0012:02、0013:01、0013:02、0015:01、0015:02、0021:01），与原记录逐项一致。#298 无正文，命中 0；负控 `text:"membrane fluidity"` 两者皆 0。#323 PDF 散列与 [c9e3a5e 记录](../p2_followup_20261216/DAS_323_FTS_AUDIT.md) 相同。库版本有差异：旧 #323 时点 TSV 为 `0ef92345…`，本次 324 条时点为 `363ec9d6…`，与就绪索引登记相同。复查的是现库，非 Git 检出自带旧库；#323 预印本 VERIFIED 不改变 #298 期刊版 PENDING。

逐读候选 README、规则、槽 5、G2/G3 表与一页决策单，未见宣称 P2 正收或负筛判 G1。四类观测可并存；驻留、损伤减免与加速均不能直接判新生产。缺共同终点标结构不可比，不能补零；缺直接生成末环、有效负控或周转证据时降级，见[判别审计](FOUR_WAY_AUDIT.md)。旧 E4 快照只供必要条件核查，旧混用链和事后前置不追认。

