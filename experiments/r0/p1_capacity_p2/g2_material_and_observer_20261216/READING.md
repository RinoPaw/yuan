# 14:46 文献｜净存量不变，可能全在留存，也可能已经换了一轮

只读核读与纸面反例。不启动数字模型或阿原动力学，不改物理、正式种子、判据或执行票。P2 HOLD，G1/G2 不启动；本文不新编号。

## 新篇｜Randall D. Beer, An Investigation into the Origin of Autopoiesis

*Artificial Life* 26(1):5–22 (2020)，[DOI 10.1162/artl_a_00307](https://doi.org/10.1162/artl_a_00307) · [MIT Press 正式全文](https://direct.mit.edu/artl/article-pdf/26/1/5/1896347/artl_a_00307.pdf) · [Indiana University ScholarWorks 著录](https://scholarworks.iu.edu/dspace/items/50b9d8aa-0563-468b-acf2-fd1cc6168538)。**A 级，原始数字人工生命研究**。以 [IU 保存的正式刊排 PDF](https://iu.tind.io/nanna/record/2869/files/4507_An-Investigation-into-the-Origin-of-Autopoiesis.pdf?registerDownload=1&version=1&withMetadata=0&withWatermark=0#page=1)核正文 §§4–6、Figs. 4–5；首页明示 © 2020 MIT，机构中另有排版标记，不与原刊 DOI 混作两个工作。仅提供合法源链接，不公开转存全文。

### 原文有何独立观测

给生命游戏格点设定初始占用分布，因确定性局部更新出现滑翔机。按预设的空间构型与相邻时间的局部传播范围约定其延续身份，分解为**新出现、延续、消失**，而非只看滑翔机净密度。§4 对初始占用概率下的首个更新给出构型枚举；Fig. 5 说明早期精确分解和其后蒙特卡罗估计有区别。§§5–6 的实例中，早期许多随机初始滑翔机很快消失，随后的丰度可主要来自新出现；在峰后尤其晚期，延续占主要部分。**同一终点或平稳段因此不能概括整段生成史。** 初始独立占用也不推出后续局部状态或多窗统计样本独立。

这是对滑翔机等价形态的粗粒化统计，本文所说的传播范围不构成阿原同一载体、接受键或物质来源的识别。滑翔机格点更新会换位置和构型，不能因此直接认作有守恒物质的约束实例在互相生产。论文引用较早的滑翔机自创生组织分析；这里不把该引文当成已复核的逐事件因果证明。

### 迁移到 G3：两张账都必须能复核

- 先冻形态与实例匹配规则。对于一对一确证的 token，分别交 $N_{t+1}=S_t+B_t$ 与 $N_t=S_t+D_t$；净变动 $B_t-D_t$ 是核对量，不是主产物量。分裂、合并、换标或来源不明保持明确的第三类，不按到达顺序硬配同一实例。使用邻近/同形只能作候选筛，不作最终同一性。
- 再把 $B_t$ 由“看见新形态”拆成原生新接受、被动重新布置、外源输入等；对新约束的出生记录燃料、直接末环及实际作用者实例，后续核同一相关方面被另一过程真实使用。即使全量新 token，只有证明候选约束相互参加这种真实生产，才有资格检验 G3 的闭合集、跨材料周转及至少两个时间尺度；不能把格点、驱动浴或时钟领取的外源供给列进闭合集。
- 观察器盲区须用静态对照覆盖：同样的资料可支持长寿或高周转，不绑原生来源就不能区分局部互产与等量外源补货。所谓“有生产也有使用”不能把缺中间档当作同一合法段，更不能先启实测来替代待批协议。

### 独立纸面反例，不试跑链

两条史在窗口起止都看见两个组件。史一两个旧件原样保留，没有出生或退出；史二两个旧件都退、两个新件补入，净变动仍为零。给第二条再造两种相同的出生/死亡账：一种由剩余约束在失效前相互促成末环，另一种由外部调度送入现件。即使 $(S,B,D)$ 完全一样，也只有来源、被接受的末环和受控证据才能分得开。不让当前阿原受控试验开始，先在观察器里核这类负例。

~~~python
def census(before,after):
    return len(before & after), len(after-before), len(before-after)
before={"A.old","B.old"}
kept=census(before,before)
renewed=census(before,{"A.new","B.new"})
assert kept==(2,0,0) and renewed==(0,2,2)
assert kept[1]-kept[2]==renewed[1]-renewed[2]==0
local_source={"A.new":"B.old_acts","B.new":"A.old_acts"}
external_source={"A.new":"outside","B.new":"outside"}
assert set(local_source)==set(external_source) and local_source!=external_source
print(kept,renewed,local_source,external_source)
~~~

## 已有 #108，只作补充回读

Mossio、Longo、Stewart（2009），[JTB DOI 10.1016/j.jtbi.2008.12.012](https://doi.org/10.1016/j.jtbi.2008.12.012) · [Longo 的 ENS 作者全文稿](https://www.di.ens.fr/users/longo/files/CIM/comp-closure.pdf)，读取版本 **B**（带批注的完整稿，非刊排）。权威目录已是 #108 VERIFIED，不能当新文献。§§5–6 的无类型 λ 演算固定点说明 Rosen 式有效作用者闭合可以算法表达；它不为任何真实窗的谱系、耗散、寿命或原生接受背书。即使有 A↔B 的类级食谱，若每条实际接受需 2 单位且旧约束只活 1 单位、接受时必须在场，则两边均无真实新产物。别拿递归可写、库存不变或图环通过，替代 G3 跨周转的因果证据。
