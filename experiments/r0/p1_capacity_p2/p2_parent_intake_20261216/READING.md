# 13:23 文献复核｜同一活化态驱动两条路径时，先审“只留一条”的定义

只读文献与静态有理算术。未编号、未转载原 PDF、未改物理、未启 G1/G2，不改 P2 HOLD 或阴性。查重见 [权威目录复核](CATALOGUE.md)。

## 新篇｜Avin、Shpitser、Pearl（2005）

*Identifiability of Path-Specific Effects*，[IJCAI 出版页](https://ijcai.org/proceedings/2005/100)，第 19 届 IJCAI，pp.357–362；[会议官方 PDF](https://ijcai.org/proceedings/2005/0100.pdf)，**证据 A**。核读 Definition 8–10、Fig. 5、Theorems 4–5。另有 [UCLA R-321 扩展技术报告](https://ftp.cs.ucla.edu/pub/stat_ser/r321-L.pdf)，同工作，不另登记。会议页面标版权归 IJCAI，本稿仅链接与独立推导。

### 原文机制：共享原因可能成为“反口见证点”

原文把选定路径的效应定义为一个修改后的因果模型，用参照处理值固定未选边的输入；检验是否可以从**全部普通节点干预分布** $P^*$ 唯一恢复该效应。若被选路径从处理走到共享中间态 $R$，$R$ 同时通向保留支路及被剔除支路，就可能要在同一母史里一边使用 $R(1)$、另一边使用 $R(0)$。定义 10 给出 recanting witness 条件；定理 4 说明有此见证时，所求路径效应不由 $P^*$ 识别。定理 5 的反方向依赖 Markovian 因果模型假设；无见证既不等于数据够，也不等于阿原真实物理图已被证实。如果完整结构方程（含两世界共用随机量的规则）已由物理/实现固定，则可研究那个**模型规定**的路径效应，与仅凭观察或普通干预恢复它是不同承诺。

### 静态正反例：所有普通干预一致，“仅形成路径”仍可一正一零

设候选图为 $A\to R\to E\to Y$ 与 $A\to R\to L\to Y$，分别表示从处理经共同活化/局部状态后，走形成支路 $E$ 或保护/滞留支路 $L$；端点 $Y=E\land L$。给定 $R$，$E,L$ 各用独立随机输入，分别以 $1/4$（$R=0$）或 $3/4$（$R=1$）取 1。两个模型的 $R(0)$ 与 $R(1)$ 边际完全相同（$1/4,3/4$），但同一初态在两个处理下的配对不同：

| 模型 | $(R(0),R(1))=(0,0)$ | $(0,1)$ | $(1,0)$ | $(1,1)$ |
|---|---:|---:|---:|---:|
| 单调配对 | 1/4 | 1/2 | 0 | 1/4 |
| 反向交错 | 0 | 3/4 | 1/4 | 0 |

切任何节点时使用同一张剩余局部核表。因而 5 个节点的全部 $3^5$ 种普通干预（每节点不设定、设 0 或设 1）下，完整可见联合分布逐一相同。两者 $P(Y\mid do(A=0))=3/16$，$P(Y\mid do(A=1))=7/16$，总增量都为 $1/4$。

若只把 $R(1)$ 送进 $E$，把 $R(0)$ 送进 $L$，则混合端点期望为 $(3+4c)/16$，其中 $c=P(R(0)=1,R(1)=1)$。相对全参照 $3/16$，**仅形成路径增量为 $c/4$**：单调配对为 $1/16$，反向交错为 0。单从边际 $1/4,3/4$ 可给 $0\le c\le1/4$，所以效应区间 $[0,1/16]$ 即使知道所有核仍有宽度；这是识别宽度，不是抽样误差。不能用处理后平均值更高替代对每个初态都单调的证明。此为纸面反例，未断言阿原采用该 DAG 或有此数值。

### G2 可用与不可用

- **先做结构审计**：按原生提议顺序画最小时间展开图，把合法共同前态、末环成键、保留时长、真实后续使用和其前序槽分开。如果同一个后处理局部态既赋予末环合法性也改变退出，选路可能要求同一态取两种值。先标藏着的跨世界耦合，不把“真用账已净”写成直接生产已识别。
- **再审可执行控制**：预注册候选只在共同合法前态及冻结时钟/风险集上对末环物理接受作控制，核目标键、其他合法性、竞争退出、来源读出与下游真用；明确这种受控对比和“只走自然形成路径”是两个定义。$k_2=0$、A-inert、A-random 或配对重放只能在其实际改变的坐标内解释；若改变迁移、浴、活化或曝光一起，不能冒称只切形成边。只挑活着的史不等于控制退出。
- **停判**：若没有共同合法支持、承诺的物理路径无法单独操作、随机输入对接只靠同 seed 但分支耗字不等，或只减退出/只加速的零模型仍可生成同一读出，则不报直接生成。保留自然路径未识别或只报受控/总量；本篇不提供改物理、发种和启动许可。

## 前篇 A 及四篇状态复核

| 工作与证据 | 仍可用 / 不可用 |
|---|---|
| [Imbens–Manski 2004 Harvard 刊排全文](https://scholar.harvard.edu/files/imbens/files/confidence_intervals_for_partially_identified_parameters.pdf#page=3)，**A**，[Wiley 书目](https://doi.org/10.1111/j.1468-0262.2004.00555.x) | 仅核读作者站可核刊排，未对出版社字节，无再分发许可。区分样本补全界、总体识别集和对真实参数的置信推断；原文 §3–4 的渐近法不签 32 窗。31 个已证零加 1 读出未知仅给样本计数 0–1；只有 32 个合格潜在 $W$ 均定义且独立同分布，才可做独立 CP 敏感度 14.7165%、另有已证 1/300 误差才是 15.0498%。仍不能排 10%，缺窗不合格或抽样律缺证时不套法。 |
| [Basin 等 ETH 作者全文](https://people.inf.ethz.ch/basin/pubs/tocl19.pdf)，**B**，[DOI](https://doi.org/10.1145/3355609) | 2019 在稿与 2020 期刊是同工作；乱序补件只在真实且一致的覆盖时细化未知，不把缺档变零。时间键或来源标签共模失真时，监测器语义正确也不能证明物理读出正确。 |
| [Random123 作者会议全文](https://random123.com/papers/random123sc11.pdf)，**B**，[DOI](https://doi.org/10.1145/2063384.2063405) | counter、key、块内字槽只辅助定位，不串号和统计测试不证母史联合独立，不从原始字路径支持界外推 W。 |
| [Kiefer 等 LMCS 正式版](https://lmcs.episciences.org/908/pdf)，**A**,[DOI](https://doi.org/10.2168/LMCS-9(1:8)2013) | 有限两律可用可达行基审全时等价；一个短窗反例不代替百万票验算，未证来源才是主要边界。 |
| [Quatmann 作者稿 v2](https://arxiv.org/abs/1602.05113v2)，**B**，[ATVA 发表书目](https://doi.org/10.1007/978-3-319-46520-3_4) | 保留无号方法档：放松给外包，未证同参不能对应盒相减。不是来源非法，不另占号。 |

复算仅枚举纸面结构模型，不进行动力学、模拟抽样或试验。

~~~python
from fractions import Fraction as F
from itertools import product
from collections import defaultdict

models = [{(0,0):F(1,4),(0,1):F(1,2),(1,0):F(0),(1,1):F(1,4)},
          {(0,0):F(0),(0,1):F(3,4),(1,0):F(1,4),(1,1):F(0)}]
def law(model, forced):
    joint = defaultdict(F)
    def set_or(i, x):
        return x if forced[i] < 0 else forced[i]
    for pair, w in model.items():
        for a0,ue,ul in product(range(2),range(4),range(4)):
            a = set_or(0,a0)
            r = set_or(1,pair[a])
            e = set_or(2,int(ue < 1+2*r))
            l = set_or(3,int(ul < 1+2*r))
            y = set_or(4,e*l)
            joint[(a,r,e,l,y)] += w/32
    return joint
for iv in product(range(-1,2),repeat=5):
    assert law(models[0],iv)==law(models[1],iv)
base,effect = (sum(w for x,w in law(models[0],(a,-1,-1,-1,-1)).items() if x[-1])
               for a in (0,1))
assert (base,effect)==(F(3,16),F(7,16))
def mixed(m):
    return sum(w*F((1+2*r0)*(1+2*r1),16) for (r0,r1),w in m.items())
selected = [mixed(m)-base for m in models]
assert selected == [F(1,16),F(0)]
print(3**5, base, effect, effect-base, selected)
~~~
