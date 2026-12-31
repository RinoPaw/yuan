# 两个问题最接近的研究

按 2026-12-31 检索结果与历史目录 docs/research/literature.tsv 选取。以下均为文献定位和差别分析，未复现外部论文。检索不构成系统综述，也未尝试以未检出等价研究证明首创。

## A　功能由谁接手，怎样测量

1. [Montévil 与 Mossio，2015，Biological organisation as closure of constraints](https://doi.org/10.1016/j.jtbi.2015.02.029)，目录 #64，J. Theor. Biol. 372, 179–191。本次核对出版社条目中关于约束相互依赖和过程的段落。制成一个部件、该部件发挥作用、生产关系被内部维持是三个不同层次。当前试验只能定位前两个层次。
2. [Segura，2026，Experimental probes of autopoietic self-maintenance](https://pubmed.ncbi.nlm.nih.gov/42637075/)，BioSystems 268, 105928，摘要。该文明确讨论有限的实验集合何时能区分组织模型。A 的切入点是一个可复现的数值误判和针对制造批次的反事实干预。制造时间改变后，同一个观察窗口可能对一个条件敏感，对另一个条件几乎失效。
3. [Rodriguez 与 Husbands，2024，A Saucerful of Secrets](https://users.sussex.ac.uk/~philh/pubs/Saucerful_of_secrets___Alife24-final.pdf)，作者稿第 1 页和引言。以元胞自动机探索组织闭合与开放性。该工作提醒我们先界定研究对象。阿原这里固定在单个体，未检验开放性。
4. 仓内最近的反例见[原料封存](https://github.com/RinoPaw/yuan/blob/b1b150726dc66f28e73ae7b3ff1aa31059cf3583/experiments/sandbox/writer-lineage-20261229/RESULTS.md)、[互生与外补](../reciprocal-constraints-20261225-r2/RESULTS.md)、[被动重连](../../r0/v32_succession/RESULTS.md)。三个模型分别校准材料替代、内部接手、位置恢复，不能合成同一组织已经闭合的证据。

## B　能否在换题之前预测可塑性

1. [Lyle 等，ICML 2023，Understanding Plasticity in Neural Networks](https://proceedings.mlr.press/v202/lyle23b)，摘要及论文首页；[Dohare 等，Nature 2024，Loss of plasticity in deep continual learning](https://doi.org/10.1038/s41586-024-07711-7)，目录 #20，摘要。快速改变预测的能力可能随训练下降。阿原的缺件由人安排，未证明训练引起同种退化。
2. [Wang 等，2026，Predicting Plasticity in Deep Continual Learning: A Theoretical Perspective](https://arxiv.org/abs/2605.09044)，预印本摘要和引言。作者已将预测可塑性表述为任务相关的可训练性问题，并给出常用诊断量失效的反例。不能将“提前预测可塑性”本身列成创新。B 在已知离散更新图与任务分布时，把具体缺件、传递可靠性和尝试期限转成可核算的条件成功率。观察者不拿到未来反馈样本。它也没有从历史中学出这张图。
3. [He，2026，Rethinking Plasticity in Deep Reinforcement Learning](https://arxiv.org/abs/2603.21173)，预印本摘要。该工作同样强调后续任务的选择。这里将任务分布固定为旧提示下所有其他七个动作，换分布须重估。
4. [Gilbert，1960，Capacity of a Burst-Noise Channel](https://doi.org/10.1002/j.1538-7305.1960.tb03959.x)，论文首页和摘要。两状态成串失效是早已有之的建模方法。D 只用其思路做压力测试，具体概率由本方案给定。与[旧缺货试验](../feedback-ambiguity-20261227/RESULTS.md)不同，本次屏蔽的是落空后的写入信号。

## 检索记录

通过 Web 搜索学术论文与网页，按下列词组查找，另对照项目目录和原始实验。优先选作者、出版社、PubMed、PMLR、arXiv。未通过抓取限制的全文不作已读处理，排除无原始证据的转载。A 的进化回放与 B 的一般可靠性检索未提供足以替代同构模型对照的原始结果。未新增或改动中央文献清单。

- A1　computational autopoiesis detect self maintenance simulations material replacement organizational closure experimental probes intervention counterfactual "self-maintenance" / site:pubmed.ncbi.nlm.nih.gov experimental probes of autopoietic self maintenance Segura
- A2　artificial life "organizational closure" operational measurement agent based models artificial life time causal network interventions regeneration input closure of constraints / "Detecting" autopoiesis in simulation turnover causal organization ALife production self maintenance algorithm
- A3　"organisational closure" "constraints" Montévil Mossio 2015 full text / counterfactual digital artificial life tracing ancestry causal ablation replacement function developmental lineage functional contribution digital organisms replication evolutionary replay
- B1　predicting plasticity loss continual learning proxy metrics task specific probe dormant neurons learning ability task dependent 2025 2026 / measuring plasticity loss intervention continual learning function approximation anticipatory generalization plasticity probe tasks Lyle
- B2　"task-dependent" plasticity continual learning plasticity metrics predicting ability learn task subspaces loss / "plasticity" prediction without training probe tasks loss of plasticity predicting future transfer continual reinforcement learning 2026
- B3　site:proceedings.mlr.press Lyle Understanding Plasticity in Neural Networks 2023 plasticity / site:nature.com Dohare 2024 loss of plasticity continuous backpropagation deep continual learning
- B4　"plasticity" "plasticity prediction" "future tasks" continual learning plasticity metric new tasks before seeing labels task agnostic / "functional fault tolerance" graph reachability failures network reliability s t link reliability reachability Markov chain hitting time finite steps stochastic graph reliability
- dref　Gilbert 1960 capacity of a burst noise channel two state Markov bad good original pdf Bell Labs
- aref　"theory" "causal" digital organisms replay experiment digital evolution counterfactual Covert 2013 evolved traits Avida actual mutations evolutionary path alternative trajectory PNAS
