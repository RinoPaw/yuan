# 观察器错接再审｜六帧逐对独立的 45%–55% 锐界

2026-12-16 · 基线 [98bc389](../g2_midsegment_g3_scaffold_20261216/OBSERVER.md) · **只做纸面证明与静态合成复核。P2 HOLD，不启 G1/G2，不改物理、判据、正式号或历史判级。** 锐界是合成概率类的性质，不是阿原实测错误率。

## 1. 独立复算 1/1/1 对 3/2/2

两件均持续可见，真 H 在帧 1 接受唯一 P→A，随后一直 A，真 N 一直 P；两次真实接受用途分别在帧 3、5，均使用 H 的这同一活化段。视觉标签在中段交换、随后换回，观察端每帧两件且 A 的数量全对。

|对象与状态来源|帧 0–5 的 P/A 串|连续 A 段|两次用途的归属|
|---|---|---|---|
|原生 H、N|`PAAAAA`、`PPPPPP`|H:[1,5]|帧 3、5 都归 H:[1,5]|
|读出 x、y|`PAPPAA`、`PPAAPP`|x:[1,1]、[4,5]；y:[2,3]|帧 3 给 y:[2,3]；帧 5 给 x:[4,5]|

按逐角色的连续游程独立计数，**活化段／发生新活化的唯一载体／较晚至少一次真用的段**：原生 **1／1／1**，把标签当物理身份为 **3／2／2**。真实用途票数还是两笔；非新增物质或新增用途。对于“出生后真用”，用相同的观测计数也可错接成假链或漏链，见[前轮正反索引](../g2_midsegment_g3_scaffold_20261216/OBSERVER.md#1-逐帧总数对事件和同件链仍可错)。两端标签相同不排除中段换两次；只有原生持续轨迹+票序+用途角色可校正归属。

## 2. 45%–55%：约束、证明和端点的完整概率律

令六个 E₁…E₆ 分别表示固定的一类帧错误。**每个边际恰 1/10，任意两位联合为其 Bernoulli 边际乘积**；不假设六位 IID、可交换或基于正负窗口的独立。设 X=ΣEᵢ、q=P(X≥1)，则 E[X]=.60，E[组合数(X,2)]=15×.01=.15。对整数 0≤x≤6，

    binom(x,2)/3 ≤ (x−1)₊ ≤ binom(x,2).
    q = E[X] − E[(X−1)₊].

因而 .45≤q≤.55。第一不等式的相等支撑为 0/1/6，第二为 0/1/2；它们对任意符合逐对约束的联合律成立，无须预设位置对称。**可达性直接给全 64 个 0/1 构型的概率**：

|构型中错帧数|q=.45：每一种构型概率|q=.55：每一种构型概率|
|---:|---:|---:|
|0|.55|.45|
|1（6 种）|.05|.09|
|2（15 种）|.01|0|
|3–5|0|0|
|6|0|.01|

低端任一帧错=.05+5×.01=.10，任一对同错=.01；高端=.09+.01=.10、同错=.01。两列逐对四格均 (.81,.09,.09,.01)，每列总质量 1，可以按任意比例混合而保留完全相同的逐对约束，故整个区间可达。IID 时 .468559 只是其中一个值。

**交叉核对，避免把单项端点任意拼接。** 若还知全六帧都错的概率 w，0≤w≤.01，余下 2…5 错帧只承载组合数质量 `.15−15w`。其 `(X−1)₊`/组合数比在 [2/5,1]；全错点单独贡献 5w。故

    .45 + 10w ≤ q ≤ .54 + w.

给其余组合数全放 X=2 或 X=5，另以 X=0、1 补一阶矩，可以达到两端。特别地 w=0 时 q≤.54；w=.01 时 q=.55。这是同一联合律的约束，不把“任一错”和“全错”的边际锐界当独立可选。只知道各帧 .1、未证逐对乘积时，退回并集锐界 [.10,.60]；错误共模可到 .10，互斥单帧错可到 .60。以上数均不是实际审计观测。

## 3. 从帧错到终点：能给区间还是必须停

**可报区间。** 先独证本终点的错分类只能发生于至少一帧指定错误的窗口，即 `{Ŷ≠Y}⊆{X>0}`。这里的错误须涵盖错接、迟报、遗漏等**能影响当前二元终点**的机制，不能只定义为“框总数不对”。设真阳窗比例 π，q 的合法上界为 u，正负误差质量各不超其真值类别和坏窗质量，则

    −min(π,u) ≤ E[Ŷ]−π ≤ min(1−π,u).

承认真值与坏窗可相关时，这个有符号界可达：将坏窗尽量落在真阳中做单向漏报，或落在真阴中做单向误报，其他坏窗可未翻转终点。若 π=.20，逐对独立的合成边际给 [−.20,+.55]；只证单帧边际给 [−.20,+.60]。证到目标母窗的观测区间 [m_L,m_U] 时，可另包真阳比例在 [max(0,m_L−u),min(1,m_U+u)]；若有针对真阳/真阴的条件坏窗界可分别收紧。独立框误差不等于独立同件错接，也不证机制效应。

**必须停判。** 用“逐帧计数错”定义 E 时，本例 E 全为零仍错误联接，蕴含不成立；同件轨迹/用途角色/票前后关系缺失、相容历史跨预定终点或对照结构不可比时，也不能套上述界冒充修正。只保留可信物理计数与原生顺序等分项。**NA_STRUCTURAL 不建比较分母**；未知也不算观测零。若事前已证 n 个窗全部可比，y 个证实有、z 个待核，则只能按明确的全设计分母给 [y/n,(y+z)/n] 的部分识别范围；它不等于已测比例。可比性本身不明时，不用这一分母，先停该对照裁决。无真实来源审计不输出阿原的修正率、阈值结论或 G2 判级。

## 静态复算（独立游程法、枚举 64 个符号构型）

```python
from fractions import Fraction as Q
from itertools import product, combinations, groupby

def tally(roles, uses):
    segments=[]
    for label,status in roles.items():
        i=0
        for active, seq in groupby(status):
            count=len(list(seq))
            if active=="A" and i>0:
                segments.append((label,i,i+count-1))
            i+=count
    used={seg for seg in segments
          if any(a==seg[0] and seg[1]<t<=seg[2] for a,t in uses)}
    return len(segments),len({s[0] for s in segments}),len(used)
physical={"H":"PAAAAA","N":"PPPPPP"}
observed={"x":"PAPPAA","y":"PPAAPP"}
physical_counts=[col.count("A") for col in zip(*physical.values())]
observed_counts=[col.count("A") for col in zip(*observed.values())]
assert physical_counts==observed_counts
assert tally(physical,[("H",3),("H",5)])==(1,1,1)
assert tally(observed,[("y",3),("x",5)])==(3,2,2)

atoms=list(product((0,1),repeat=6))
from math import comb
def verify_size_law(law):
    weights=[law.get(sum(x),0)/Q(comb(6,sum(x))) for x in atoms]
    assert sum(weights)==1 and min(weights)>=0
    for i,j in combinations(range(6),2):
        joint=tuple(sum(w for x,w in zip(atoms,weights) if (x[i],x[j])==k)
                    for k in product((0,1),repeat=2))
        assert joint==tuple(Q(y,100) for y in (81,9,9,1))
    return 1-weights[0], weights[-1]
def low(w):
    return {0:Q(55,100)-10*w,1:Q(30,100)+24*w,2:Q(15,100)-15*w,6:w}
def high(w):
    return {0:Q(46,100)-w,1:Q(525,1000)+Q(3,2)*w,5:Q(15,1000)-Q(3,2)*w,6:w}

assert verify_size_law(low(Q(0)))==(Q(45,100),0)
assert verify_size_law(high(Q(1,100)))==(Q(55,100),Q(1,100))
for w in (Q(0),Q(1,200),Q(1,100)):
    assert verify_size_law(low(w))==(Q(45,100)+10*w,w)
    assert verify_size_law(high(w))==(Q(54,100)+w,w)
assert all(Q(comb(x,2),3)<=max(0,x-1)<=comb(x,2) for x in range(7))
pi=Q(1,5)
assert (-min(pi,Q(55,100)),min(1-pi,Q(55,100)))==(-pi,Q(55,100))
assert (Q(2,10),Q(2+3,10))==(Q(1,5),Q(1,2))  # 10个可比窗中2有、3未知
print("run-length 1/1/1 vs 3/2/2; all 15 pair tables; sharp union and joint-tail bounds")
```
