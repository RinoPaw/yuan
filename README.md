# 阿原 · Yuan

**一个能维持自己的结构，在维持中改写自己。**

阿原是一项人工生命研究。我们在模拟世界里给定局部相互作用、初始条件和资源供应，观察一个组织能否在材料不断更替时继续生产维持自身所需的结构。我们还想知道，它能否解释关于自身的信息，并改变自己的组织方式。研究对象可以是个体、种群或多层组织。

[当前路线与下一步](ROUTE_LEDGER.md) · [研究方法与证据](RESEARCH_MAP.md) · [研究纲领 R0](foundations/R0_CHARTER.md) · [参与协作](WORKSPACE.md)

## 材料换完了，什么还在延续？

在一次[代谢模型复现](experiments/r0/mr_reference_2010/RESULTS.md)中，移除特定的一组催化物后，系统能把它们补回来。研究者又做了八次对照，每次只关掉一条不同的生产反应。到观察结束时，八次试验中内部物质的浓度都趋近于零。

这说明在这个模型里，拿走产物和切断生产途径的后果很不同。实验给定了反应网络，阿原还要解释这些生产关系怎样形成、怎样维持，以及最初的参与者退出后谁能接手。

## 怎样判断进展

| 问题 | 要看到的现象 |
| --- | --- |
| 自维持 | 内部形成的约束参与彼此的生产、维持和修复，跨越材料周转。 |
| 自指 | 系统自己生成并解释与自身有关的信息，改变解释会改变组织的维持或改写。 |
| 开放改写 | 新的组织关系或改写方式被实际使用、保留下来，并使进一步的创新成为可能。 |

三项能力需要在**同一段连续的因果历史**里相互依赖。现有工程参照分别说明局部机制，联合目标仍待验证。

## 从哪里开始

- 看实验可从[逆向研究](experiments/sandbox/reverse-3to2/README.md)和[新物理原型](experiments/sandbox/README.md)进入。每项工作的运行条件、结果和限制跟随各自的实验记录。
- 查旧结果可用[实验目录](docs/research/experiment-catalog/README.md)、[早期证据表](docs/research/EVIDENCE.md)和[原始档案](archive/README.md)。历史模型有各自的评价口径。
- 自动化协作者从 [AGENTS.md](AGENTS.md) 进入。

<details>
<summary>复跑早期 Round 9B 参考实现</summary>

使用 Python 3 和 NumPy，从仓库根目录执行。输出目录须为新目录。

```sh
python -m continuous_life --seed 270 --tau 300 --out runs/reference-smoke
python -m unittest discover -s tests -v
```

这会重放 [Round 9](experiments/round9/README.md) 的 fixed20 参考实现并检查账本。保留轨迹、参数和版本信息。该运行只用于历史回归。旧实验见 `primitives/`，外部迁移基准 `embodied/` 保持冻结。

</details>
