# 13:36 文献复核｜两份记录一致，先算它们共享了哪条派生链

静态核读与方法候选，不改物理、日志协议、种号、执行票或验收，不试跑。P2 HOLD，W 负筛未决。权威来源见 [目录复核](CATALOGUE.md)；本文不新编号、不推送源 PDF。

## 新篇｜Green、Karvounarakis、Tannen（PODS 2007）

*Provenance Semirings*，[ACM DOI 10.1145/1265530.1265535](https://doi.org/10.1145/1265530.1265535)，PODS 2007，pp.31–40。[Todd J. Green 的 UC Davis 学术目录会议全文](https://web.cs.ucdavis.edu/~green/papers/pods07.pdf#page=1)为会议刊排副本，首项版权说明为 © 2007 ACM、个人/课堂复制条件及再发布限制。**A 级（核读可对齐会议刊排与正式书目；未作出版社文件逐字节比对）**。核读 §2 概率/不完全数据库例、§3 Definition 3.2 和 Proposition 3.5、§4 Proposition 4.2 和 Theorem 4.3。仅引原合法链接与独立算例，不声明再分发权限。

**原文怎么区分两条来源。** 给每条基元组分配变量。正关系代数的连接把共同需要的输入相乘，投影或并集把不同推导相加；非负整系数多项式记录了替代推导、重复使用与乘积结构。定理 4.3 给出转换：先求符号来源，再按同态赋值，得到相应半环上的结果。比如一条来源出现两次可以保留为 $x^2$，在布尔“是否存在”解释中仍只需要那个同一来源。§2 的概率例先保留逻辑事件，再按明确的联合/独立假设算概率；不能把两个重用变量直接按各自边际概率相乘。本轮只借正查询部分，未将递归算法当成证据采集方案。

### 静态反例｜多项式能显示共同的坏见证，记录数看不出来

设共同出生真值凭据为 $b$；同一 shared mapper 派生的候选接受凭据为 $m$；独立路径的原生接受证据、参考核重建证据分别为 $a,r$。两个账都报“同一产物真用”至少有候选派生

$N=ba+bm,\qquad R=br+bm,\qquad NR=b^2(ar+am+mr+m^2).$

其中 $b^2m^2$ 只需出生与**同一**映射，就能让两账齐声报阳性。把 $m$ 置零，只有 $b^2ar$ 留下；若实际审到的档只有 $bm$ 对 $bm$，则两账都不能在排除共模输入后提供接受见证。不应把出生 $b$ 这项预先允许的共同输入本身视为故障，审计的重点是两条接受证据的派生层是否共用会造假的映射或顺序来源。即使 $a,r$ 的变量名不同，也还需核实真实生成模块、原件与前史；不同 UUID 和不同 CSV 不提交独立性证明。

用玩具概率标共模效应：若两账误报都由同一个失败事件 $M$ 触发且 $\Pr(M)=1/10$，两账同时误报概率仍为 1/10。把 $m^2$ 看成独立双检误写成 1/100。这里没有给阿原估计错误率，只复算重复引用的含义。

### 可用的审计交件与不可用的捷径

1. **两层根，分清预期共享。** 每个候选真用见证列原生基记录（构建/输入指纹、提议号、原生子序号、实际转移键及端口、寿命期身份）和每个关键变换（映射/解析/排序/接受重建的代码及版本指纹）。对共享根按角色标外部固定、共同合法前态、共同解析或共同接受判据。别名只能在有原件与映射证据时归并，不能按显示标签猜。防止一个缺失的祖先被换一个文件名之后冒充第二种独立证明。
2. **撤源/扰动只作审计。** 固定因果键、锁定接受账不读出生标签；对每个已知共模来源做一次撤源反事实，检查生命史/读取规则是否仍有合法单独派生。另做互换 ID、倒错排序键和重用实际接受记录的纸面负例。撤源仍有路径只表示交了另一条可核证词，不能单靠 provenance 宣告两条路径独立、物理输出为真或 G2 已过；代码与实际原件对照仍须独立。
3. **正向“没有推导”不等于真零。** 在已读数据上算出 0，只能说这些记录无见证。原文的 $\mathcal{RA}^+$ 不含据缺记录否定事件的反连接。中间若可能有失活/身份替换，正向 $b\cdot a$ 还缺覆盖及连续性证明：可以把“区间内有效且未断段”的独立签证作为另一项输入，不能用寄存器表里没找到终段记录自动生成它。W 的真零还须全窗覆盖和一致的原生读出。哈希可保记录未变，不证记者看见了所有提议。RNG 根联合律与日志/计算来源也分别提交。

## TraceLink 与 Avin 复核

- [TraceLink 作者页正式刊排](https://fhackett.com/files/oopsla25-tracelink.pdf)，**A**，[DOI 10.1145/3763128](https://doi.org/10.1145/3763128)，首页 CC BY 4.0；§5、§7 的偏序约束、选定路径和一步侧查可缩小不一致搜索。相容解释仍多时，不由模型成功解释某序列倒推真实接受序列，或证明源记录充分。E4 老检查点和逐事件验收/前置授权分别记，不能用重放倒签。
- [Avin–Shpitser–Pearl，IJCAI 官方 PDF](https://ijcai.org/proceedings/2005/0100.pdf)，**A**，定义 10、定理 4–5 的共享中间态可导致路径效应需额外的跨世界耦合。共同数据源故障与此识别缺口是两回事；即便数据来源无共模、完整原生顺序可重放，仍不能单靠真用账识别“只走形成”的自然路径。受控同前态末环实验是另一个待批 estimand，不在本轮启动。
- [Imbens–Manski 刊排](https://scholar.harvard.edu/files/imbens/files/confidence_intervals_for_partially_identified_parameters.pdf#page=3) **A**、[Basin ETH 在稿](https://people.inf.ethz.ch/basin/pubs/tocl19.pdf) **B**、[Random123 作者会议副本](https://random123.com/papers/random123sc11.pdf) **B**、[Kiefer LMCS 正式版](https://lmcs.episciences.org/908/pdf) **A**、[Quatmann 作者稿](https://arxiv.org/abs/1602.05113v2) **B**，均保留旧方法档。缺口边界不变：部分识别不能签 32 全零，三值细化不能替代来源证据，RNG 定位不证乘积律，有限事件等价不签原生日志，无共享参数证据不用同盒约束。无新号或同工作版本替代。

静态复核（只展开下列多项式，不采样或重放动力学）：

~~~python
from fractions import Fraction as F
from collections import Counter
from itertools import product
ledger1, ledger2 = [('b','a'),('b','m')], [('b','r'),('b','m')]
terms = Counter(tuple(sorted(left+right)) for left,right in product(ledger1,ledger2))
assert terms == Counter({('a','b','b','r'):1, ('a','b','b','m'):1,
                         ('b','b','m','r'):1, ('b','b','m','m'):1})
without_m = [mon for mon in terms if 'm' not in mon]
assert without_m == [('a','b','b','r')]
fake_double = Counter(tuple(sorted(l+r)) for l,r in product([('b','m')],repeat=2))
assert not [mon for mon in fake_double if 'm' not in mon]
p = F(1,10)
print(terms, "without shared mapper", without_m, "shared error", p, "independence mistake", p*p)
~~~
