# 15:13 文献｜同一个结果，可能是内生生成、冗余救援或保住了旧件

只核读数字/数学原文与纸面反例，不修改阿原导出账、正式种子、规则、执行票或验收，不启动 G1/G2/G3。P2 HOLD；不新编号、不写权威库。稿件只链接合法源，不转载。

## Variengien 等 cart-pole：来源及读出边界复核

Alexandre Variengien、Sidney Pontes-Filho、Tom Eivind Glover、Stefano Nichele，*Towards Self-organized Control: Using Neural Cellular Automata to Robustly Control a Cart-pole Agent*，*Innovations in Machine Intelligence* 1:1–14，2021-12-31，[DOI 10.54854/imi2021.01](https://doi.org/10.54854/imi2021.01) · [期刊信息页](https://www.imijournal.org/articles/imi-2021-01)。**B 级**：再次核 [作者完整交互预印稿](https://alexandrevariengien.com/self-organized-control/)的 Results，作者页明示 preprint、另核 [arXiv:2106.15240v2](https://arxiv.org/abs/2106.15240v2)为同作（作者次序从刊版书目）。期刊正文附链本次未取到可直读的刊排文件，不升 A，不把开放阅读当作转载授权。

在杆角观测两个冗余格分别删去时，25 次带噪、带损伤的数字试验报告 **924.6 ± 601** 与 **53.6 ± 37**（步数，均值±标准差）；车位置两格都删的 **3926.7 ± 2383** 来自另一个无噪、无追加损伤条件。后者不和前者作同条件比较。这个读出只支持删部分旧输入后功能可延续、且相同信号的两体角色并不一定等效；冗余、替代输入或既有动态都可能起作用，不证受损角色或约束再生产。固定输入输出接口、训练与任务反馈均不放进阿原闭合集。

## 新篇｜Albantakis 等 2019：一次动态转移中的实际因果分解

Larissa Albantakis、William Marshall、Erik Hoel、Giulio Tononi，*What Caused What? A Quantitative Account of Actual Causation Using Dynamical Causal Networks*，*Entropy* 21(5), 459 (2019)，[出版全文 DOI 10.3390/e21050459](https://www.mdpi.com/1099-4300/21/5/459) · [PMC7514949 正式全文镜像与许可](https://pmc.ncbi.nlm.nih.gov/articles/PMC7514949/)。**A 级，原始形式框架与数字逻辑例**，首段版权和 PMC 明示 CC BY 4.0。核读 §2.3 以干预和边缘化构造因果解释、§3.1 Fig. 7、§4.1–4.2 的较大系统/多步边界；不迁移生医类比，不采用论文因果分数给候选排序。

**原文的可用对照。** Fig. 7 中 OR、AND、同或、阻止损失都能在观测态呈现 11→1。OR 的两输入各自足以解释增加输出机会，按作者最小因果定义对输出的实际原因仍并列歧义；AND 要求组合，不能把任何一个当成完整生产者；“阻止损失”也可对终点存在产生可测效应。相同状态转换与单次去除结果不能直接指定谁执行了实际末环。其假设是已给出系统状态、背景和转移概率；所述边缘化用均匀干预分布，**不是**阿原按合法性与源规则产生的真实输入律。原文例只跨单次更新，不声称由量表推出长程双向生产。

### 纸面反例：四个组合都能测，也可能测错端点

令 $y$ 为 Y 的指定作用，$s$ 为外部定向救援；普通未制料、检测窗口、旧 X 初态固定。槽位只容一个满足 $x^*$ 的实例，表项写“窗内记录到的来源”，以下均为静态模型：

| 机制 | 00 | 01 | 10 | 11 |
|---|---|---|---|---|
| 内生生产 + 外部备用 | 空 | 外部成品 | Y 参与末环的新实例 | Y 参与末环的新实例（玩具优先序） |
| 延长旧件寿命 + 外部救援 | 空 | 外部成品 | 旧 X 未退出 | 外部成品（玩具优先序） |

两种机制的**占用端点在全部四组完全一样**，都服从 OR；11 两组甚至都是新实例且可在后来履职。只有区分旧实例、外源成品与内生末环，才能分流；有独立的合法 10 臂可检验 Y 的生产能力，但**不能把 10 臂的出生补接到来源不明的 11 自然史里**。真实优先序未知或内外共同生产不可分，则保留未知；关掉普通未制料不等价于关掉定向救援。这里的“假切”及角色标记均是形式夹具，不对应已授权的物理变更。

~~~python
import itertools
def produced(y,s):
    return "Y.new" if y else "external.new" if s else None

def protected(y,s):
    return "external.new" if s else "X.old" if y else None

for y,s in itertools.product((0,1),repeat=2):
    assert bool(produced(y,s)) == bool(protected(y,s))
assert (produced(1,0),protected(1,0)) == ("Y.new","X.old")
assert (produced(1,1),protected(1,1)) == ("Y.new","external.new")
print([(y,s,produced(y,s),protected(y,s)) for y,s in itertools.product((0,1),repeat=2)])
~~~

### 可用且仅可用的下一步

把“只看占用/任务成功会把保护当回边”“11 的出生已知但来源不明”“外部备用遮蔽单侧撤除”加入观察器静态负例。登记前先固定共同合法前态、选择性操作、源环境、窗口和逐事件归属；用有证的支持域审控制，不给非法前态均分权，不能因为形式定义存在就认为一个反事实可在阿原执行。稳态留存、先生成后又被外供替换、真产物按另一机制使用都须分开。缺少同史直接末环、跨周转以及多时间尺度的证据时，任何单步因果度量或端点反应都不签 G3；本稿不派执行。
