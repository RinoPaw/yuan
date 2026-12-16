# 13:23｜只复算 a1911d6 的三项新例

基线 [a1911d6](../p2_minimal_close_20261216/README.md)；本次不扩审计，不运行模拟器、不起链。P2 HOLD、S1 未生效、G2 未启动；不产生新签收或排除结论。

## 1. 跨浴全零的 0/2/3 倍

复核[已档构造](../p2_minimal_close_20261216/W.md)：每浴 **39 条整浴联合 IID** Bernoulli(29/300)，但不假定两个浴向量联合独立。以 b_k 为单浴命中数 K 的概率，g=(1,−2b₀/b₁,b₀/b₂,0,…)；E[g]=E[Kg]=0。两浴向量的独立基准权重乘 1+θg(K_A)g(K_B) 后，单浴全向量边际不变；跨浴任意指定一对的四个格子也不变，因为该浴任一位与 g 的乘积期望为 E[Kg]/39=0。θ∈{−1,1,2} 非负，最紧 θ=2 的系数下限 47/1131>0。

|θ|双浴同时全零|相对于事件独立时的 b₀²|
|---|---:|---:|
|−1|0|0 倍|
|1|.000719741949256…|2 倍|
|2|.001079612923884…|3 倍|

这是构造值，非全局上界、非软件实测。没有跨浴联合独立证据时不能把两个浴的全零概率相乘；各自的 IID 和 29/300 也仍是此处假设。

## 2. 14.72%｜单侧置信、未知、偏差三件分开

复核[已档敏感性算术](../p2_minimal_close_20261216/READING.md)：**预定 32 窗都合格、潜在 W 在记录缺失前确为联合 IID Bernoulli(q)、31 个已证真零、剩 1 个读出未知**。隐藏的实测命中数 X∈{0,1}，这是实现样本的逻辑范围，不是置信区间。“1”只用于最坏计数上包络 X⁺，不是把未知标成一次已证命中。因为按命中数反演的精确单侧二项上限随命中数不减，U(X⁺)≥U(X)，覆盖至少 96% 的结论不需要假设未知与结果无关；缺档若破坏母史资格或潜在 W 的定义，则不能作此演算。

- 用 α=.04、n=32、X⁺=1 解 `(1−u)^31(1+31u)=.04`。有理夹逼给 **q 的上界 14.7164659384%…**，显示为 **14.72%**。它不是 95% 的上界，也没有把 .01 校准预算花在这里。
- 只有另证对应方向 p−q≤1/300 时，才可把该上界向外加 **0.333333… 个百分点**，得 **p 的上界 15.0497992718%…**；S1 原候选仍要求双向，当前没有实际偏差证明。
- 对应的 q₀=29/300 下 `Pr(X≤1)=.170996432255…>.04`，排不了 10%。S1 原全零计数要求不改；不删除这条、不将它补零、不追加样本。没有前提证据时继续未决。

## 3. 换位与回路｜检出与误停

复核[已档两条纸面路径](../p2_minimal_close_20261216/LEDGER.md)，按[前档格位](../p2_receipt_and_tail_20261216/LEDGER.md) a=(1,1)、b=(2,1)、c=(1,2)、d=(2,2)。对照[槽 0](../lhidden/events01.hpp#L307-L323) 的相邻空格移动及[槽 6](../lhidden/events6.hpp#L136-L184) 的朝向、端口和锚端规则；这里保持两同朝向 A，无中间关系边。

- 换位 x:a→c、y:b→a、x:c→d、x:d→b；回路 x:a→c→d→c→a、y 不动。初末物理占位一样，四方向多重集一样，均保持后续两笔 D 物理真键；**原始迁移票顺序和起讫格不同**。已知起源 x@1 自发、y@2 燃料，换位的 a/b 来源是 y@2/x@1，回路是 x@1/y@2。
- **应检出**：若源与中段都可见却报错配，物理 D 与总数一致也不能救归属；若只给相同首尾与方向计数，两个合法补全的 a 来源不同，必须报 **UNKNOWN**，不能因为两个追溯器同报一个来源而放行。后两笔物理原票若另有独立证据，可保留 D。
- **不误停**：完整可信中段允许确定来源，不能见过换位/回路就停。全账合法改名反映射后是同一出生锚；同一条物理边合法换锚且同时换方向与端口次序，规范化后相同，也不应误从 D 删掉。等价的是物理边描述，不声称不同原生提议键相同。

## 独立静态复算

~~~python
from fractions import Fraction as F
from math import comb
from collections import Counter

r=F(29,300); n=39
B=[F(comb(n,k))*r**k*(1-r)**(n-k) for k in range(n+1)]
g={0:F(1),1:-2*B[0]/B[1],2:B[0]/B[2]}
for theta in (-1,1,2):
    def J(i,j): return B[i]*B[j]*(1+theta*g.get(i,0)*g.get(j,0))
    assert all(J(i,j)>=0 for i in range(n+1) for j in range(n+1))
    assert all(sum(J(i,j) for j in range(n+1))==B[i] for i in range(n+1))
    assert all(sum(J(i,j) for i in range(n+1))==B[j] for j in range(n+1))
    z11=sum(F(i*j,n*n)*J(i,j) for i in range(n+1) for j in range(n+1))
    assert (z11,r-z11,r-z11,1-2*r+z11)==(r*r,r*(1-r),r*(1-r),(1-r)**2)
    assert J(0,0)==(theta+1)*B[0]**2

alpha,bias=F(1,25),F(1,300)
def cdf(u): return (1-u)**31*(1+31*u)
lo,hi=(F(s) for s in (".1471646593842646",".1471646593842647"))
assert cdf(lo)>alpha>cdf(hi)
assert F(".1504979927175979") < lo+bias < hi+bias < F(".1504979927175982")
assert F(".1709964322554770")<cdf(r)<F(".1709964322554771")
assert cdf(r)>alpha

a,b,c,d=(1,1),(2,1),(1,2),(2,2)
swap=((a,c),(b,a),(c,d),(d,b))
loop=((a,c),(c,d),(d,c),(c,a))
anchors={a:("自发",1),b:("燃料",2)}
def trace(path,labels):
    s=labels.copy(); hist=Counter()
    for i,j in path:
        assert i in s and j not in s
        u,v=(j[0]-i[0],j[1]-i[1])
        assert abs(u)+abs(v)==1
        hist[u,v]+=1
        s[j]=s.pop(i)
    return s,hist
s,h=trace(swap,anchors); t,k=trace(loop,anchors)
assert set(s)==set(t)==set(anchors) and h==k==Counter({(0,1):1,(0,-1):1,(1,0):1,(-1,0):1})
assert (s[a],s[b])==(anchors[b],anchors[a]) and (t[a],t[b])==(anchors[a],anchors[b])
rho={0:"renamed-y",1:"renamed-x"}
named,_=trace(swap,{a:rho[0],b:rho[1]})
assert named=={a:rho[1],b:rho[0]}  # 物理出生锚不随合法改名换位
def edge(i,j,u):
    v,w=divmod(u,3)
    return tuple(sorted(((i,v),(j,w))))
west=(0,1)
assert edge(a,west,6)==edge(west,a,2)==((west,0),(a,2))
assert edge(a,west,2)!=edge(a,west,6)  # 只换端口不换锚是实质错
print("double-zero 0/2/3; 96% one-unknown bounds; swap/loop and legal relabel: OK")
~~~
