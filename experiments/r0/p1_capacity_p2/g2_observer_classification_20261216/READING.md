# 14:21 文献链｜可消解环的跨环输入，以及神经元胞自动机的三维再生

两篇后继均为数字人工生命原始实验，不启动、不复跑、不改物理或正式种子，也不改权威目录。目录复核见 [CATALOGUE](CATALOGUE.md)。下列“编号建议”是待登记提案，不是已分配编号。

## 1. Sayama 1999 → Oros、Nehaniv 2007

Nicolas Oros、Chrystopher L. Nehaniv，*Sexyloop: Self-Reproduction, Evolution and Sex in Cellular Automata*，IEEE Symposium on Artificial Life 2007, pp.130–138，[DOI 10.1109/ALIFE.2007.367788](https://doi.org/10.1109/ALIFE.2007.367788)。[赫特福德郡大学论文记录](https://researchprofiles.herts.ac.uk/en/publications/sexyloop-self-reproduction-evolution-and-sex-in-cellular-automata/) · [大学机构库完整会刊排版](https://uhra.herts.ac.uk/id/eprint/13173/1/901918.pdf#page=1)。**A 级**，核读 IEEE 会刊版 §§2.2–2.4、结果与结论，版面载 © 2007 IEEE；仅链接，不视为可公开再分发。**直接引证**：引言将九态 evoloop 标为 [9]，末页参考 [9] 明列 Sayama 1999 *A New Structurally Dissolvable Self-Reproducing Loop Evolving in a Simple Cellular Automata Space*, *Artificial Life* 5(4):343–365；[8] 是早期 SDSR，未与 [9] 混同。

- **改变了什么**：扩展为允许相邻数字环在特定侧面接触后建立传递通道，部分替换接收环中循环的离散符号。M1 须等接收环序列首部到达接点；M2 放宽条件，可在序列尾部到达前开始。接触、连结、传入、原串替换与随后制造后代在程序内不是同一事件；另外改变了部分回收/稳健规则。原稿报告 M2 中较慢复制的 5 型能占主导，并非原始 evoloop 最快的 4 型取胜。
- **给阿原的观察器交件**：别只给后代记一个“父组件 ID”。同时记结构宿主、内容来源、合法联结与原生接受、先前占用被替换/保留、阶段终止、以及具有该内容的同一产物之后实际参加的另一过程。新谱型能来自跨环导入，净增形态无法区分内生制造、接收和旧串重排。匹配同一有交会机会的合法前态及等待窗，统计“接触可用→实际传递”和“实际传递→新产物被使用”两段；只放宽同步窗会改变机会数，不单独给直接生产或使能结论。种群更替和形态多样性并不验 G2/G3，M2 对原版的总体差也不归于单一规则。
- **能证/不能证**：原案说明明确记录阶段与来源对于解析数字谱系有用；它特设传递规则，不能证明阿原能自发产生传递，更不能把供给来源当闭合内生者。

## 2. Distill 2020 → Sudhakaran 等 2021

Shyam Sudhakaran、Djordje Grbic、Siyan Li、Adam Katona、Elias Najarro、Claire Glanois、Sebastian Risi，*Growing 3D Artefacts and Functional Machines with Neural Cellular Automata*，*Artificial Life Conference Proceedings*，2021，[ITU 作者机构发表记录](https://researcher.itu.dk/p/en/research-outputs/growing-3d-artefacts-and-functional-machines-with-neural-cellular) · [原会议版本完整 PDF](https://researcher.itu.dk/ws/portalfiles/portal/86421939/isal_a_00451.pdf#page=1)。**A 级**：机构库提供正式会刊下载版（页脚指向 MIT Press），本轮核 Introduction、Methods、Results 的 Regenerative Properties、Figs. 5–7 与 Discussion；未检查许可可转载至其他站，本文只链接。**直接引证**：Introduction 明写扩展 Mordvintsev et al. (2020)；Methods 复用其活格约束；References 以四位作者、年份及 [Distill 原文](https://distill.pub/2020/growing-ca/)明列 *Growing Neural Cellular Automata*。

- **改变了什么**：从 2D 可见通道改为多类型的 3D 体素重建，仍用来自样本池的受损形态训练恢复。切半例中论文自报恢复体素率约 99% 对未经损伤训练的约 30%，且 Fig. 6 展示分开的两片再构形及移动的数字对象。要严格读标题：99% 是体素恢复比率，移动是示例中的另一种观测，未给同一个体身份持续、原生成分通量或跨多次损伤的功能可靠性下界。Discussion 明确说单靠重建损失不能教出机器如何运作。
- **给阿原的观察器交件**：形态、功能和身份三列。形态计“多少位置/键回来了”；功能计“具体新产物何时被独立过程接受使用并产生可审输出”；身份分“同一历史的原实例恢复”与“两片各形成子史”。控制供给或边界支持，避免把补来的同型块、长寿残件或新个体的出现当成原体自制。作为纸面负对照，同样恢复 99/100：少一处外观块仍可完成指定过程，少一个必须的承载/接受键则可能完全无法完成；不能按体素百分比签功能判据，更不能签 G2。
- **能证/不能证**：数字三维重建法可把观察输出分层；表面外形与移动重现不等价于局部新生产及 reciprocal constraint maintenance。没有重跑原文或安装模型。

## 编号提案：优先 Sayama；Distill 与两条后继暂不编号

两篇原作 DOI/完整题名已由 [权威目录](CATALOGUE.md) 核无旧号；后继也无同一工作。建议如果获准登记、远端复核仍到 #328 且无并发，建议 **Sayama 优先登记**；Distill 仍不编号，因为该对照的形态恢复不提供来源和真用，足以引用但不宜占用本批原始证据入库顺位。这里不写入 TSV、不取代 #298/#323 状态、不发布原件，也不将候选记成 VERIFIED。

| 顺位候选 | 规范书目与合法阅读入口 | 登记口径 |
|---|---|---|
| #329 | Sayama, 1999, *A New Structurally Dissolvable Self-Reproducing Loop Evolving in a Simple Cellular Automata Space*, [DOI 10.1162/106454699568818](https://doi.org/10.1162/106454699568818) · [作者大学 MIT 刊排 PDF](https://bingdev.binghamton.edu/sayama/papers/ALIFE5-4-343.pdf#page=1) | A；卷期 5(4):343–365，页首 © 2000 MIT。优先挂作为“结构消解、观察器误判、谱系”原始档；合法链接不等于公开再发许可。若当前授权只收索引就只收链接与摘要，实际下载及可检索检验由权威库另核。 |
| 暂不排号 | Mordvintsev、Randazzo、Niklasson、Levin, 2020, *Growing Neural Cellular Automata*, [DOI 10.23915/distill.00023](https://doi.org/10.23915/distill.00023) · [Distill 正式网页](https://distill.pub/2020/growing-ca/) | A；优先以 HTML 文章登记，勿假造 PDF；图文 CC BY 4.0，标注的第三方图例外。用途写形态生长/持久/恢复，不能写成谱系闭合。仅在网页实际抓取、来源及可检索性验证后标相应完成状态。 |

Distill 和两条后继不占本轮顺位。若新版本或新号已出现，按实重查 DOI/题名和权限，不能沿用此提案覆盖既有条目。
