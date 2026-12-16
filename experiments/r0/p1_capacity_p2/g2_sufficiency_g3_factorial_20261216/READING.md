# 15:27 文献｜备用通道能补上，不代表原历史中是它做成了

只核读合法的一手数学与数字实验文献，及复算纸面关系。不改变原生物理、事件账规则或验收，不开启任何动力学，P2 HOLD。本文不新编号、不推或转存源 PDF。权威目录由本批独立核对。

## 新篇｜Halpern、Pearl 2005：把“实际接触”写成独立事件

Joseph Y. Halpern、Judea Pearl，*Causes and Explanations: A Structural-Model Approach. Part I: Causes*，*The British Journal for the Philosophy of Science* 56(4), 843–887 (2005)，[DOI 10.1093/bjps/axi147](https://doi.org/10.1093/bjps/axi147) · [出版端书目](https://www.journals.uchicago.edu/doi/10.1093/bjps/axi147) · [UCLA 作者学术档案的 OUP 正式刊排 PDF](https://ftp.cs.ucla.edu/pub/stat_ser/r266-part1.pdf#page=1)。**A 级**：作者单位公开的正式刊版（首页作者版权、OUP/学会及保留权利声明，未做发行平台字节对照）。核读 §3 的 AC1–AC3、§4 Example 4.2/Fig. 3、§5 Example 5.1，使用 2005 版本；早期 arXiv/会议稿及后续修改版不混作同一因果定义。只引合法源，不转载。

**原文有何诊断。** AC1 要事件/结果确实在该历史发生；AC2 检查是否存在反事实情境使候选有和无表现出差别，并要求恢复真实路径的有关变量后结论仍依赖候选，避免测试时凭空换一条生效路径；AC3 再要求无多余成分。Example 4.2 的晚发抢占在粗模型里只有 OR 终态，两个候选是对称的。作者加进各自是否实际完成有效接触的变量，先到的路径改变后来通道能否真正发生，并在 AC2(b) 恢复后来通道“事实上未完成有效接触”的变量时识别其备选身份。作者特意指出，把结果直接编码成“由某人造成”会预设归因。§5 又展示看似可干预的异常设置也可能制造不想要的归因；原文形式工具不能当成阿原所有反事实都物理合法的许可。

### 静态夹具：两真实原臂的硬终点和所有臂级删减结果都一样

给一个空位两个提议：Y 本地生成及 S 外部定向写入。玩具规则是首个通过空位守卫的提议成功，余者仅记“已尝试，未接受”。任一来源可独立写入时存在相同的布尔终点 $x^*=\text{Y 可用}\lor\text{S 可用}$。但是：

| 原生顺序（均 Y、S 可用） | 实际接受 | 未接受 | 后续看到的 $x^*$ |
|---|---|---|---|
| Y→S | Y 的本地新件 Y₁ | S | 存在 |
| S→Y | S 外部预制件 S₁ | Y | 存在 |

四组可用性干预 00/01/10/11 的端点在两种顺序**完全一致**；两个有竞争的原臂都能观察到一个新件又被后续采用。撤 S 后出现 Y₁，只证所设反事实允许 Y 工作，并不证明 S→Y 的原臂由 Y 生成。反过来，撤 Y 后仍出现 S₁，也不能否定 Y→S 的原臂曾由 Y 先做成。若是同时协作而非唯一可占槽，或两条真实先后顺序不可校时，不能用文件排序硬挑一个先者。

~~~python
from itertools import product
def accept(order, y, s):
    allowed={"Y":bool(y), "S":bool(s)}
    chosen=None
    trace=[]
    for actor in order:
        if allowed[actor]:
            fired=chosen is None
            trace.append((actor, "accepted" if fired else "attempt_not_accepted"))
            if fired:
                chosen=actor+".new"
    return chosen, trace

for y,s in product((0,1),repeat=2):
    assert bool(accept("YS",y,s)[0]) == bool(accept("SY",y,s)[0]) == bool(y or s)
assert accept("YS",1,1)[0] == "Y.new"
assert accept("SY",1,1)[0] == "S.new"
assert accept("SY",1,0)[0] == "Y.new"
print(accept("YS",1,1), accept("SY",1,1), accept("SY",1,0))
~~~

### 只借机制辨别，不用因果标签替代源票

- 在尚未存在 $x^*$ 的共同合法前态冻结：两个候选的提议键、按守卫验证的实际接受、原生次序、状态中首次出现的具体方面、及同一实例以后确由别的过程使用。中介值应由独立原生事件证据重建；用“Y 生的”给终点打标签再自证其来源，会重演原文指出的循环。候选通道已启用、末环实体合法和末环实际接受分账。
- 只在合法可比的前态做关闭备选、假操作与等材料供给。切的是定向写入 S，不是共同浴/原料。对不具备共同支持的情形不给强制干预平均；中段缺档、先后不可核、共同生产不可分，原臂依旧未知。候选臂证明的是反事实差异，不能拿另一臂的产物/真用事件给自然链补票。
- 一个真实被 Y 生产且晚来真用的 $x^*$ 仍只交这条方向的证据。反向回边须独立逐 token 生产、材料周转、多时间尺度及外部边界，保留保护旧件、外援替代和熄争夺优先序三种阴性。不引入因果分数择假说，不用纸面 OR 关系就裁 G2/G3。

## 两篇旧映射校验

- **Albantakis–Marshall–Hoel–Tononi 2019，A**：[MDPI 正式全文](https://www.mdpi.com/1099-4300/21/5/459) · [DOI 10.3390/e21050459](https://doi.org/10.3390/e21050459)，[PMC 正式镜像标 CC BY 4.0](https://pmc.ncbi.nlm.nih.gov/articles/PMC7514949/)。§3.1 Fig. 7 正式比较相同实际 11→1 的 OR/AND/同或/防止损失；§2.3 的均匀干预约定依赖给定模型，§4 的例多为单步且不把这种晚发抢占当已解决的一般情况。**新篇补的正是可用路径与实际先执行的区分**，不把两篇的因果定义或分数融为阿原判据。
- **Variengien、Pontes-Filho、Glover、Nichele，B**：2021 IMI 1:1–14，[正式出处 DOI 10.54854/imi2021.01](https://doi.org/10.54854/imi2021.01)；实际读的是 [作者完整网页预印本](https://alexandrevariengien.com/self-organized-control/)的功能与输入删除试验，较具体的删杆角重复输入格数值 924.6±601 与 53.6±37 属有噪/损伤的条件，删车位置两格 3926.7±2383 属无噪/无额外损伤条件，不能直接横比。功能续航可以靠冗余，正如合法备用能替补而不代表原历史已执行该备选；论文未交实际产物谱系。
