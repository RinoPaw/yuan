# 14:04 文献复核｜形状修回来了，哪一个相关方面是系统新造的？

静态核读与观察器设计候选。无动力学、新发种、物理变化或验收；P2 HOLD，G1/G2 不启、R1–R4 留空。权威目录状态见 [本轮只读核验](CATALOGUE.md)；不新编号、不转存全文。

## Nosek 正式版复核

[PNAS 出版页](https://www.pnas.org/doi/10.1073/pnas.1708274114)，[墨尔本大学可核正式刊排](https://psychologicalsciences.unimelb.edu.au/__data/assets/pdf_file/0007/2888098/The-preregistration-revolution.pdf#page=1)，2018 *PNAS* 115(11):2600–2606，PNAS 许可，**A 级方法论 Perspective**。Challenges 1–4/6 支持事前锁定可作的决策及记录偏离，说明相关摘要也会破盲。预先写下择优树可让偏差被看到，不令它有效。在阿原，仅对原候选作预设停/续、另查谁接触过代理量；文献不批准父规则、旧 E3/E4、不证明真实资格或 W 统计律，不改变 Rino 的更严冻结。

## 新篇｜Mordvintsev、Randazzo、Niklasson、Levin（2020）

*Growing Neural Cellular Automata*，[Distill 原始正式全文](https://distill.pub/2020/growing-ca/)，[DOI 10.23915/distill.00023](https://doi.org/10.23915/distill.00023)，**A 级数字人工生命原始实验**。页面明示作者图文 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，有标注的第三方图例外；本档只引原链接、自写映射。核读细胞状态、局部随机更新/活格掩码以及 Experiments 1–3（“What persists, exists”“Learning to regenerate”）。没有复跑论文训练，也不从文章生物类比部分迁移任何实体工程。

**原文机制和结果。** 细胞共享训练得到的局部更新法，含可见通道与隐藏状态，近邻感知加随机更新；显式活格掩码令附近无成熟格的状态被归零。实验 1 只优化窗口末端与目标图像的差，得到的规则有的长久萎缩、有的过度生长。实验 2 把先前演化终态重新抽入训练，模型继续接近目标，而不只擅长从种子首次长成。实验 3 将受损状态也纳入训练，展示对部分形态擦除的更强恢复及部分形状外泛化；同一训练设定的模型也有不同损伤表现。观察器记录和目标函数主要关心形态与轨迹，不提供守恒载体的谱系、原生接受的产物通量或约束互相再生产。外部图像目标、训练样本与活格掩码都已给定；不能据此断言开放改写、内生组织或自维持闭合。

## 观察器可借鉴：损伤后把“何物回来”分开计

| 层次 | 应读什么 | 不足以推到哪里 |
|---|---|---|
| 恢复形态 | 相同损伤、相同窗口、目标区域和对照的占用/形态曲线。保留冻结的零、爆发、迟到与无响应。 | 像素或边数恢复不能区别旧物迁入、现有边重连、内生新产物或外部补给。 |
| 原生生产与真实使用 | 保留载体、边或激活态各自的身份/出生、来源渠道、实际接受、去向、退出和后续同一产物被另一过程使用。维护“新边”和“新载体”两个账：旧载体之间新成立的真边可以计边事件，但不计新载体。 | “生成 + 真用”共现仍可能只因保护延长了可用时间。总量、图像、A 占比和暴露绝不替换预先定义的产物事件。 |
| G2 因果与 G3 循环 | 独立匹配合法伤后前态、机会、供给、时钟；预先锁预期末环生产事件，比较保持同样非法/退出风险口径的 A-inert、A-random 与 k₂=0 候选，单报延寿、提速、净新产物、以及直接/间接过程。 | 同形态恢复、一次供给或一次局部新生产不证互相生成。G3 仍须另核慢快双尺度、约束双方直接贡献和跨材料周转时因果图持续；不让外部驱动、目标函数或固定格点进入闭合成员。 |

### 独立静态反例：三条修回同样形态的历史

设损伤后两个观测位置为修补孔 hole 与邻居 donor，初始是 hole 空、donor 有原体 old。候选史都在同一时序尺度末端得到 hole/donor 有效占用 $(1,1)$；观察的最终库存都是 2。第一史把 old 挪进 hole、从外部补 donor；第二史 old 不动，以局部原生过程生成新实例补 hole；第三史 old 不动，外部实例直接进 hole。三者分别最多支持迁入、局部生产、外部补入；局部生产史也尚未通过反事实必要性或后续同产物真用。在这个算例里，若只有掩码、恢复时长和净存量，归类没有唯一解。下面只对玩具事件归类，不模拟 CA、阿原或任何实体实验。

~~~python
histories = {
    "move_and_supply": [("move","old","hole"),("supply","outside_1","donor")],
    "native_birth": [("native_birth","new_1","hole")],
    "direct_supply": [("supply","outside_1","hole")],
}
def observe(events):
    state = {"hole":None, "donor":"old"}
    local, imported, migrated = 0,0,0
    for op, token, where in events:
        assert state[where] is None
        if op=="move":
            origin=next(x for x in state if state[x]==token)
            state[origin]=None
            migrated += where=="hole"
        if op=="supply":
            imported += 1
        if op=="native_birth":
            local += 1
        state[where]=token
    pattern=tuple(int(state[x] is not None) for x in ("hole","donor"))
    return pattern,(local,imported,migrated)
result={kind:observe(ev) for kind,ev in histories.items()}
assert len({o[0] for o in result.values()})==1
assert [o[1] for o in result.values()]==[(0,1,1),(1,0,0),(0,1,0)]
print(result)
~~~

### 目录与证据界线

本轮权威只读结果：#298 Das 期刊版仍 PENDING，pdf_url 为 “-”；#323 预印本另列、不顶替。#323–328 均 VERIFIED，六条正文检索片段分别 8、10、5、9、16、20，见 [目录核验](CATALOGUE.md)。这些是索引结果，与论文版本、精读和科学验证等级分别记录。新篇查重无同一条目，仅留方法映射。
