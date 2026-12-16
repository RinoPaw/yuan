# 文献复核与新映射｜12:51 批次

2026-12-16 · 静态研究与核读。未下载全文入私人库、未新占编号、未变更 P2、S1 或执行票，未发种或启动动力学。

## 复核索引

IntervalMDP.jl 以 [TU Delft 正式版](https://repository.tudelft.nl/file/File_b1bcc167-1cdf-46a4-bb51-e6c07857044c)为 A 级证据，PDF 明示 [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/)。[Quatmann 作者稿 v2](https://arxiv.org/abs/1602.05113v2)是 B 级，合法公开可读，非独占分发许可的受许方是 arXiv；[Springer ATVA 正式版](https://doi.org/10.1007/978-3-319-46520-3_4)与作者稿是同一工作，未核发表版全文差异。权威 TSV 按 DOI、arXiv ID、题名关键词对两篇和 Kiefer 新篇检索无匹配，详见 [目录复核](CATALOGUE_RECHECK.md)。Quatmann 保留无编号方法档：当前缺共享参数域证据；不据此判来源不合法。

## 新篇：不同状态空间能否共享同一个首命中概率序列？

Stefan Kiefer、Andrzej S. Murawski、Joël Ouaknine、Björn Wachter、James Worrell，*On the Complexity of Equivalence and Minimisation for ℚ-Weighted Automata*，LMCS 9(1:8), pp. 1–22, 2013，[DOI 10.2168/LMCS-9(1:8)2013](https://doi.org/10.2168/LMCS-9(1:8)2013) · [期刊正式全文](https://lmcs.episciences.org/908/pdf)。**证据 A**，核读期刊正式版 §2 权重定义及差自动机、§3 Proposition 3.1，另读 §4 的前向/后向空间、自检其用途。相关的 [arXiv:1302.2818v2](https://arxiv.org/abs/1302.2818v2)与 FoSSaCS’12 简版需按同一家族去重。期刊页面嵌入 arXiv 记录的非独占分发许可；[期刊历史版权政策](https://lmcs.episciences.org/page/authors-copyright)说明 2018 切换前用 CC BY-ND，PDF 首页有 Creative Commons 标记。本档链接到正式发布渠道，不以期刊现行 CC BY 替换历史版本许可，不复制源 PDF。新篇不占馆号。

### 从原文抽出可人工验算的证明

原文用有理矩阵给每个词 $w$ 分配权重 $\alpha M(w)\eta$，并将两台自动机并排组成差自动机。§3 命题 3.1 引自 Tzeng（原文参考文献 28）：维数为 $n$ 时，所有可达前向行带来的线性空间，由长度小于 $n$ 的词所产生的行张成。若差非零，必有长不超过 $n-1$ 的词作证。论文的并行随机化算法用多项式恒等检验；此映射只借其线性结构，**不拿随机检验通过签严格零界**。

对已验证的有限齐次首命中模型，令 $R_P,R_Q$ 移除命中去向但保留所有未命中转移（含合法的自环/拒绝），于是 $s_P(t)=\alpha_P R_P^t\mathbf{1}=P(\tau>t)$，Q 同理。首命中位与来源标记应先写进模型；不能把未知、缺记录或无法判断来源当作正常未命中。设 $M=\mathrm{diag}(R_P,R_Q)$，$v=(\alpha_P,-\alpha_Q)$，$b=\mathbf{1}$。把 $t$ 个推进步当成由同一字符重复 $t$ 次的词，权重就是 $vM^t b=s_P(t)-s_Q(t)$，绝对值等于 W 在该窗的概率差。两个模型内部状态无需一一对应。

**建议的独立验算格式（本文推导）**：提交有理数行基 $B$ 与系数 $a,C$，检查 $v=aB$、$BM=CB$，得恒等式 $vM^t b=aC^t(Bb)$。若 $Bb=0$，所有窗精确相等。否则只做指定 $T$ 的有符号差外包 $[L,U]$，证实 $\max(U,-L)\le1/300$ 才有资格判该误差关通过；仅 $L>1/300$ 或 $U<-1/300$ 才证实该窗超界。早窗反例可驳倒“全时等价”，不能冒充目标窗反例。同一误差只记一次，不同路线取证不能重复加账。

### 静态正反例：行差很大，窗差可精确为零

- P 的未命中矩阵 $R_P=[3/4]$。Q 的 $R_Q=((1/4,1/4),(1/2,1/2))$，初始状态分布 $\alpha_Q=(1/2,1/2)$。两类 Q 的单票命中率分别为 $1/2$ 与 $0$，对 P 的 $1/4$ 都差 $1/4$。可达差行 $v=(1,-1/2,-1/2)$ 却满足 $vM=(3/4)v$、$v\mathbf{1}=0$，一行证书即证各窗的 W 边际相等。
- 只把 $\alpha_Q$ 换成 $(51/100,49/100)$，则 $q(t)-p(t)=(1/200)(3/4)^{t-1}$（$t\ge1$）。首两票差 $1/200,3/800$ 超过 $1/300$；第三票差 $9/3200$，且后续递减。证明全时等价的测试会失败，固定 $T\ge3$ 的窗验收在本例仍能通过。这是理论反例，无动力学实验。

### 对槽 5 的最小补证与停判

1. 先交两律只读构建、状态充分性与同一个吸收语义的证据。真实条件律需要根分布与抽样解释、耗字顺序、来源标签更新，以及所有可达前缀的充分状态覆盖。不允许为使用有理矩阵而忽略 Q 的隐藏根、与历史有关的 RNG 或时间层。若必须加时间层，先固定目标 T，巨大状态空间不可假定会降秩。
2. 若得到严格的有限矩阵，先尝试稀疏行基闭合；必须验 $BM=CB$ 的每一相关分量。仅几个前缀相等、浮点数秩很小、经验配对均不能替代闭合证明。若真实条件律只获区间，须在所有兼容的共同或独立赋值上认证误差，而不能直接把区间当精确矩阵套命题。
3. 真实规模或证书未齐时继续保留负筛未决。即便单史 W 误差得到证明，仍须另证母史联合独立，也不升级 G1/G2 判据或 P2。

从本文目录执行 `sed -n '/^~~~python$/,/^~~~$/p' NEXT_PRIMARY_KIEFER.md | sed '1d;$d' | python3 -`。只复算上述有理式。

~~~python
from fractions import Fraction as F
M = ((F(3,4),0,0),(0,F(1,4),F(1,4)),(0,F(1,2),F(1,2)))
def step(v):
    return tuple(sum(v[i]*M[i][j] for i in range(3)) for j in range(3))
v = (F(1),-F(1,2),-F(1,2))
assert step(v) == tuple(F(3,4)*x for x in v) and sum(v)==0
v = (F(1),-F(51,100),-F(49,100))
for t in range(1,7):
    v = step(v)
    assert sum(v) == F(1,200)*F(3,4)**(t-1)
    print(t, sum(v), abs(sum(v)) <= F(1,300))
~~~
