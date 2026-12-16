# 14:36 四篇数字人工生命：引证、版本与 G2 能用到哪一层

只读书目与方法复核。没有新增编号、下载归档、修改验收或运行模拟。编号及索引以权威目录回读为准，不用源可读性替代入库状态。以下四篇皆 A 级，意指核读了正式刊排或出版社原文，**不代表验证了阿原的物理机制**。机构版未主张与发行平台逐字节同一。

## 可复核书目与来源

| 工作 | 作者、版本、唯一标识 | 合法全文与许可边界 |
|---|---|---|
| Sayama，*A New Structurally Dissolvable Self-Reproducing Loop Evolving in a Simple Cellular Automata Space* | Hiroki Sayama，*Artificial Life* 5(4)，343–365，1999 秋；[DOI 10.1162/106454699568818](https://doi.org/10.1162/106454699568818) · [PubMed 10829086](https://pubmed.ncbi.nlm.nih.gov/10829086/) | [Binghamton 作者大学页 MIT 刊排 PDF](https://bingdev.binghamton.edu/sayama/papers/ALIFE5-4-343.pdf#page=1)，卷页标 1999、页首 © 2000 MIT；引用用卷期年，不改成版权年。本档不复制，不从作者公开推再分发权。 |
| Oros、Nehaniv，*Sexyloop: Self-Reproduction, Evolution and Sex in Cellular Automata* | Nicolas Oros、Chrystopher L. Nehaniv，*2007 IEEE Symposium on Artificial Life (CI-ALife 2007)*，IEEE，130–138，[DOI 10.1109/ALIFE.2007.367788](https://doi.org/10.1109/ALIFE.2007.367788) · [作者单位书目](https://researchprofiles.herts.ac.uk/en/publications/sexyloop-self-reproduction-evolution-and-sex-in-cellular-automata/) | [赫特福德郡大学机构库](https://uhra.herts.ac.uk/id/eprint/13173/)明标 Published Version；[会刊全文](https://uhra.herts.ac.uk/id/eprint/13173/1/901918.pdf#page=1)页脚 © 2007 IEEE。后续题为 F-sexyloop 的工作不是此文版本，不拿来替代。 |
| Mordvintsev 等，*Growing Neural Cellular Automata* | Alexander Mordvintsev、Ettore Randazzo、Eyvind Niklasson、Michael Levin，*Distill* 5(2), e23，2020-02-11，[DOI 10.23915/distill.00023](https://doi.org/10.23915/distill.00023) | [Distill 正式交互 HTML](https://distill.pub/2020/growing-ca/)；原作者图文 CC BY 4.0，文中另标的第三方图例外。学术文章与仓库代码、Notebook 不是同一档。 |
| Sudhakaran 等，*Growing 3D Artefacts and Functional Machines with Neural Cellular Automata* | Shyam Sudhakaran、Djordje Grbic、Siyan Li、Adam Katona、Elias Najarro、Claire Glanois、Sebastian Risi，*ALIFE 2021: The 2021 Conference on Artificial Life*，会刊条目 108，MIT Press，[DOI 10.1162/isal_a_00451](https://doi.org/10.1162/isal_a_00451) | [ITU 作者单位书目](https://researcher.itu.dk/p/en/research-outputs/growing-3d-artefacts-and-functional-machines-with-neural-cellular)确认同行评议与 2021-07-19 发表；[ITU 收录会刊全文](https://researcher.itu.dk/ws/portalfiles/portal/86421939/isal_a_00451.pdf#page=1)标 MIT Press 会刊 PDF 来源。[作者 BibTeX](https://shyamsn97.github.io/publications/minecraft/#citation)核 108 与 DOI；其模版另有 2022 series 字段，与 ITU 及会刊记录冲突，不采用。[arXiv:2103.08737](https://arxiv.org/abs/2103.08737)是同作预印本，不另算。未认定该 PDF 可转载。 |

## 后继究竟支持、限制了什么？

| 直接引证可核处 | 支持 / 扩展 | 限定 / 能反驳的仅是哪条过宽说法 |
|---|---|---|
| Oros–Nehaniv p.131 §2、p.138 参考 [9]，明确指 Sayama 1999 的 evoloop（参考 [8] 另指 1998 年 SDSR） | 在已实现的可消解、自复制数字环上增加有方向的跨环信号传递。§2.3 的 M1 需等接收信号首部到结点，§2.4 的 M2 将可传递窗放宽到序列尾到达前。数字环复制、碰撞与系谱变化的研究路径得到扩展，不是对同一个元胞自动机的独立原样重复。 | M2 中较慢复制的 5 型在报告条件下主导，限制“任何衍生模型都由单体复制最快者获胜”的泛化；**不反驳** Sayama 原规则下最小型占优的描述。新增传递/回收/稳健规则、接触相位、替换与生存皆可能改变结果，不能从种群差独断哪个生产渠道是必要原因。更不能由“积分传递更多”推出“每次匹配暴露实际生成得更多”。 |
| Sudhakaran 等 Introduction、Methods、References（Mordvintsev 四位作者与 *Growing neural cellular automata*, *Distill*, 2020） | 显式从 Distill 的二维 NCA 扩展到多类型三维体素，复用活格约束、损伤样本与再生训练；在 Minecraft 数字环境中扩展到可移动物体。Results 的 Fig. 6 及 Regenerative Properties 报告切半后约 99% 对约 30% 的体素恢复对比，并另展示移动。 | 可以否定“这种范式只能表现二维图像”的绝对说法；构造已经改了表示、卷积与训练，**不反驳** Distill 原模型确为二维、也不证明原权重直接迁移。99% 是特定实例/损伤下的块恢复指标，不是功能恢复率；原文 Discussion 明说只优化重建不教授功能原理。两个切片各重构也不能自动算为同一原个体恢复。 |

## 给 G2 的四篇分工

| 工作 | 建议采用的观察器用法 | 不采用的推断 |
|---|---|---|
| Sayama 1999 | 用死壳、同体双框和有枝真环设计几何计数的假阳性/假阴性对照；分开末环形成、脱离、后续运作。 | 粗略方框寿命、面积归一化图、种群延续，均不替代原生生产事件或单体维持。 |
| Oros–Nehaniv 2007 | 用通道开放、接收窗口、实际输入、宿主信号替换以及后续新实例使用分别建账；追踪宿主与多来源身份。 | 接触/导入/替换后观察到的群体优势不能代“内生新产物＋受控必要性”。不把 M1→M2 改写套到当前物理。 |
| Mordvintsev 等 2020 | 将目标形态达到、维持多久、受损后恢复分成不同读出；承认外部训练目标和活格掩码是外部给定。 | 形态恢复可由旧件移动、外部补给或新生成完成，仅看像素不能区分；不签新载体、真用、闭合。 |
| Sudhakaran 等 2021 | 把三维结构正确率、原生功能事件、同一个体/分叉新个体分别核；相同 99/100 个块缺不同位置时，肢节、联结等被恢复的**相关方面**可不同。 | 不由体素比例或移动片段估计功能恢复概率，不由两片重构认定原体持续，不替换来源或障碍反事实。 |

**建议**：暂把后继仅留关系已证的方法引用。Sayama→Oros 用作“源构型相同也不能省谱系”的观察器对照，Distill→Sudhakaran 用作“块恢复与真用分开”的量表对照。两条链都只支持 G2 的候选观测设计：预先限定原生端口/相关方面、接触前态、风险窗和可比对照，逐条核新产物末环与之后同产物使用。就算两读出改善，也须另排除滞留、保护、加速和外部补给。不据此宣告 G2/G3 或 P2 通过，不建议本轮发号。

**编号冲突复查：** 本轮 TSV 数值 1–328 无重号；两原作的 DOI 和完整题名查不到重复记录。若未来另行获准登记且事务重查仍无冲突，Sayama 优先（下一顺位 #329 仅是建议，不保留号位）。Distill 继续不编号：当前设计只借用形态恢复对照，此篇没有原生新产物来源或同物理实例真用证据；已具正常可读正式入口，先保留方法链接。不要拿 A 级或可访问性当成已下载、已索引或已发号。
