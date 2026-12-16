# 13:29 文献复核｜可找到一条合法重放，不能签逐事件原生验核

本批只核读与静态反例，不修改实验、物理、种号、执行票或验收。E4 缺完整逐事件流时仍按已定边界处理，不补造原始序列、不倒签前置。P2 HOLD，G1/G2 未启动。查重见 [外库复核](CATALOGUE.md)；本文不新编号、不转存全文。

## 新篇｜Hackett、Beschastnikh 2025：TraceLink

*TraceLinking Implementations with Their Verified Designs*，*Proceedings of the ACM on Programming Languages* 9 (OOPSLA2), Article 350，2025-10，[DOI 10.1145/3763128](https://doi.org/10.1145/3763128)，[作者主页所列正式刊排 PDF](https://fhackett.com/files/oopsla25-tracelink.pdf)，33 页，正文首页标 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，**证据 A**。作者公开版的卷期、文章号及 DOI 已核，未与出版社 PDF 逐字节比对；本档只链接、自写方法映射。核读 §4–5 的记录与转移生成，§7 Fig. 3、Listing 8 的路线，及 §9 的案例范围，未复跑作者软件。

**原文如何工作。** 每条记录映成 TLA+ 的一个可选状态转移，读、写和语义映射依次产生或检验状态；向量时钟约束因果偏序。一个偏序可有多个拓扑全序，验证器走的全序未必是原运行实际全序。§7 区分查一条路径、查全部相容路径，以及 one-path-sidestep：走选中路径时，同时检验每个当前从时钟看可下一跳的边是否合法。最后一种比只查所选路径强，但不继续递归侧边之后的所有路径，也不证明接受的原因是所记录的原生规则。作者此法用于找不一致、缩短反例；案例约十万条记录的工具表现不是阿原百万票性能或正式签收保证。

### 两个静态反例（本文构造）

1. **单步侧查都过，仍有二步反例。** 原记录只知 a、b、c 三个事件，彼此次序未定。a、b 各置同名标志，总能成功；c 仅在“已发生 a，或者还没发生 b”时合法。挑 a→b→c，且在该路径每个前缀查所有剩余单步，均过。但另一相容排序 b→c→a 在 c 非法。6 排列有 5 合法、1 非法。若原生顺序另有可靠证据恰为 a→b→c，b→c→a 就不应拿来判该史物理失败；偏序模糊且有真假两种时先报“顺序证据不足”，不是挑能通过的顺序签收。
2. **两个物理接受序列共用计数与端点。** 起始无键。合法历史一接受目标键 a 再删除 a，历史二接受其他键 b 再删除 b。起点/终点的物理占用都相同、键数轨迹都是 0→1→0、接受总数都为 2；目标键接受计数却分别为 1 与 0。即使首尾 **完整当前状态** 均重算吻合，也不推出窗内接受键。若加独立可信的原生提议/签收序列或可信耗字及输入，从确定初态唯一重演并对照，才有机会排除另一条历史。哈希只对其实际覆盖的字段承诺，不补没有记录的物理历史。

### 用到 E4 和 W 时应交什么、不签什么

- **原生顺序用原生证据。** 预先冻结 proposal index 加同票原生子序号、构建与输入哈希、键的实体 ID×端口及方向、事件为提议/接受/拒绝/自环、实际与理论相关状态量。按同输入的独立转移核逐行核合法性、字段和必要中间态，并分别核完整计票和计时。只验已接受记录可作为局部约束，但观察器漏事件或因 RNG 耗字分歧换了下一次提议时，不能当作整链逐键对照通过。
- **比对器须独立核蕴含。** 归一化投影前保留原生键和排序依据；比较只见摘要时报告“存在合法解释”。若要证明不依赖隐藏顺序，须用经过证明的独立/交换关系削减路径，或覆盖全部相容完成后再裁决；把同一共享标签或错误事件解析喂给两端后得到逐行一致不能补来源证据。证据对齐也不自动证明代码全局正确或母史独立。
- **前置顺序另交事件，不从结果推回。** E4 建议留其实际读入的 E3 工件哈希、授权范围和预先适用的先后关系，联同 E4 构建及捕获边界交审。技术上能重放既不能倒填 E3→E4 已满足，也不能替代 R3/R4；既有 E4 检查点只能如实保留为检查点证据，不能冒充过去完整接受事件流。是否前瞻采集依旧单独待批。

## Avin A 与既有文献状态

| 工作 | 本轮核对的映射 / 不映射 |
|---|---|
| [Avin–Shpitser–Pearl，IJCAI 正式全文](https://ijcai.org/proceedings/2005/0100.pdf)，**A** | 定义 10 与定理 4–5：可保留与剔除的路径共享一个下游分叉态时，混合反事实可能依赖普通节点干预不识别的跨世界耦合。上轮 243 项是纸面模型全部普通节点干预，绝非阿原新增证据。只设计同一合法前态的受控末环比较，不将受控比较等同自然“只走形成”效应；再多原臂、真用对账或原生重放也不能补该识别缺口。|
| [Imbens–Manski，Harvard 刊排](https://scholar.harvard.edu/files/imbens/files/confidence_intervals_for_partially_identified_parameters.pdf#page=3)，**A** | 区分总体识别宽度与抽样波动。31 已证零加 1 未知只给固定合格样本的命中数 0–1；潜在 W 没定义的窗不能按缺失补值，论文渐近法不签 32 个窗。|
| [Basin 等，ETH 作者全文](https://people.inf.ethz.ch/basin/pubs/tocl19.pdf)，**B** | 真实一致补件可细化未知，日志无事件不能冒充无物理事件；文件顺序补齐并不担保来源映射。|
| [Random123，作者会议全文](https://random123.com/papers/random123sc11.pdf)，**B** | key/counter/块内字槽可审定位，不同流编号和统计检验均不签根联合独立。|
| [Kiefer 等，LMCS 正式全文](https://lmcs.episciences.org/908/pdf)，**A** | 确切有限模型可核首命中的差行/目标窗；等价仅限已定义输出，不推出轨迹、接受键或来源等价。|
| [Quatmann 等，作者稿 v2](https://arxiv.org/abs/1602.05113v2)，**B** | 按行放松仅给安全外包；共享参数须先证，同名不够。留无号方法档，不称来源不合法。|

下列只枚举纸面转移及投影，不开展实验或试跑链。

~~~python
from itertools import permutations
def enabled(event, state):
    return event != "c" or "a" in state or "b" not in state
def checks(order, check_sides=False):
    pending, state = set(order), set()
    for event in order:
        if check_sides and not all(enabled(x,state) for x in pending):
            return False
        if not enabled(event,state):
            return False
        state.add(event)
        pending.remove(event)
    return True
orders = {''.join(x):checks(x) for x in permutations("abc")}
assert checks("abc",True) and [p for p in orders if not orders[p]]==["bca"]
def projection(key):
    states = (frozenset(),frozenset((key,)),frozenset())
    return (states[0],states[-1],tuple(map(len,states)),2)
assert projection('a')==projection('b')
print(orders, "sidestep abc", checks("abc",True),
      "target accepts", tuple(int(k=='a') for k in ('a','b')))
~~~
