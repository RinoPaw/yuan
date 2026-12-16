# 15:42 文献核读：分割全覆盖与组织历史不可互换

**新读 Chu–Ho，B：作者合法机构全文校样；正式刊载书目已核。** Dominique Chu、Weng Kin Ho (2007), *Computational Realizations of Living Systems*, **Artificial Life** 13(4):369–381, DOI [10.1162/artl.2007.13.4.369](https://doi.org/10.1162/artl.2007.13.4.369)。[Kent 作者机构档](https://kar.kent.ac.uk/14540/) 记存档人为 Dominique Chu，链接[全文校样](https://kar.kent.ac.uk/14540/1/Computational_Realizations_of.pdf#page=1)；作者、题名及期卷一致，[NLM 书目](https://pubmed.ncbi.nlm.nih.gov/17716017/) 核定正式页段。实读文件有 MIT ©2007、临时页码 1–13、Q1/Q2 及插图校样标记；无需假定这与正式版逐字相同，阅文分 B。没有据此推定再分发许可，本档只放引文和原创复算；权威目录精确题名、DOI 没有匹配，本轮不编号、不写私库。

## 已读与证据边界

1. **§2.1 命题 5，§2.2 定义 6–7、命题 9 与定理 1。** 两个观察函数的合取可以提供最小共同细化，然而由同样的一份细分记录往下拆，许多观察切分无法对应于互补的无交叠合成分区。在定义 7 的意义上，一方在自身分区变化时，另一读数必须在该分区恒定。这里切分的是抽象有限状态集；这个结果本身不证明原生格点在空间上不可拆、也不证明两个角色存在生产依赖。文中“完全不兼容”是任意两个分组都有交集的组合性质，不提供概率律或联合独立性。
2. **§3.2 图 2 与 §3.3。** 两个初态不同的元胞自动机可以共享同一种状态编码，却不都实现同一计算；按该解析模型定义，枚举全部可编码状态并不给出执行了哪一条角色关系。作者此处质疑 Rosen 论证的两条前提；结论节仍将中心命题与能否实现计算生命留作开放问题。尤其不能外推为“即使有原生法则、初态、完整事件轨迹和明确边界，也永远恢复不了关系”。

## 对阿原可用的静态压力测试

**先分“覆盖完整”与“角色可分”。** 玩具状态 $(u,v)=00,01,10,11$，分别记录 $f=u,g=v$。联合读数逐一标识四态，仍没有任何分区同时让 $g$ 在第一部分恒定、$f$ 在其补集恒定：任一固定行与任一固定列的并最多盖三态。复算全部 $2^4=16$ 个子集；这是定义 7 的小反例，不是阿原的空间分解定理。

**再分“类环存在”与“同一历史相接”。** 两份完全给定的玩具接受账都写出两个出生及相同的类边 $X\to Y$、$Y\to X$。前者第二票实际读第一票更新出的 $Y_{\rm new}$；后者读的是共同前态里已有、且未由该 $X$ 更新出的 $Y_{\rm old}$。两份都能检出类级强连通，身份联接却分别给出 1 条和 0 条原生二票路径。第二例中照样有真正新生的 $X$ 与 $Y$，连“新生数量”也救不了错误的路径拼接。若 $Y_{\rm old}$ 只是另一个未覆盖的史段，不能从这条负面见证声称全局没有任何约束闭合。

~~~python
from itertools import product
S = list(product(range(2), repeat=2))
valid = []
for mask in range(1 << len(S)):
    left = [s for i, s in enumerate(S) if mask & (1 << i)]
    right = [s for i, s in enumerate(S) if not mask & (1 << i)]
    if len({s[1] for s in left}) <= 1 and len({s[0] for s in right}) <= 1:
        valid.append(mask)
assert len(set(S)) == 4 and len(valid) == 0
def project(ledger):
    return {(src.split(".")[0], dst.split(".")[0]) for src, dst in ledger}
def linked(ledger):
    return [(a, b, d) for i, (a, b) in enumerate(ledger)
            for c, d in ledger[i+1:] if b == c and a.startswith("X.")
            and b.startswith("Y.") and d.startswith("X.")]
joined = [("X.old", "Y.new"), ("Y.new", "X.new")]
spliced = [("X.old", "Y.new"), ("Y.old", "X.new")]
assert project(joined) == project(spliced) == {("X","Y"), ("Y","X")}
assert [len(linked(x)) for x in (joined, spliced)] == [1, 0]
print("states=4; split tested=16, valid=0; class links both=2; token paths=1,0")
~~~

**G2/G3 判据上的改进。** 冻定角色相关方面、输入/输出端口、时间切分和边界后，再要求原生接受账能连接“产生哪一个 $Y$”与下一次“谁读取了哪一个 $Y$”；同一局部前态、同一账本时钟和身份世代缺一项就标未决，不能跨实验臂、跨浴、跨时段补出回边。若老/新身份完备且证实读的是无对应前驱的旧对象，则在所审见证中退回“角色级环/旧库存参与”，不作同历史正判。一条通过联接的二票路径仍只是 *直接生成链的候选见证*；还差合法对照、用途接受、长时周转与反向维持共同成立。若座标/角色观测看似一样却在某些合法新旧历史中改变反向接受，禁止把该压缩直接用于 W 误差或签收。原 P2 全量状态/速率对账仍是一条独立的技术事实；这个类/身份反例不推翻它，也不让 G1/G2/G3 开跑。

## 前篇复核

- **Halpern–Pearl，A**：[正式刊载信息](https://www.journals.uchicago.edu/doi/10.1093/bjps/axi147) 与[作者 UCLA 托管刊排](https://ftp.cs.ucla.edu/pub/stat_ser/r266-part1.pdf#page=15) 对应，56(4):843–887 (2005)。§3 与 §4 例 4.2 用实际命中中间量辨认备选被抢先，§5 提醒反事实干预可能不合理。可借“实际接受”和合法匹配对照的区分；删除备用渠道能证替代能力，不回填自然发生史。未测试整套原文 AC 条件，不引用它为 G3 裁决。
- **Variengien 等 cart-pole，B**：[期刊元数据](https://www.imijournal.org/articles/imi-2021-01) 与[作者全文](https://alexandrevariengien.com/self-organized-control/#results) 分开。作者版图表的重复角度输入第一/第二通道分别删除，均带噪声和损伤，25 次均值±标准差 924.6±601 / 53.6±37；两路位置输入同时删除的 3926.7±2383 来自无噪声/无损伤另批 25 次，两批不能拼接为效果量。功能仍在只提示可能有旧通道、剩余输入或替代路径，不能认定新生产。未以期刊元数据冒充正式全文已核。不把 PLOS Marshall 2018 已收录 #142 列作新篇。

**本轮仅文献映射与独立逻辑穷举。** P2 继续 HOLD，历史 FAIL/PASS-COND、全部 R1–R4 及冻结验证种子维持现状；不改物理，不启动动力学。
