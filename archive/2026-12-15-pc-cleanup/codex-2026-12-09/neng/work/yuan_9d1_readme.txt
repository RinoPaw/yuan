阿原 9D1 智能体实验
2026-12-09

本次实验复用 9D1 的环形导航、局部传感、两种储备和资源延迟。模拟最长 12,000 步，两种资源的需求总量保持恒定，需求偏差的方向在独立生成的时间表上切换。每对相反需求方向使用相同的初始状态、噪声、持续时间和输送延迟。前 900 步的偏差为零，之后每对相反方向的区段各持续 900 至 2,400 步，末尾按实验时长截断。

holdout 测试 32 个新种子、两个扰动幅度、三组输送延迟、两个镜像需求方向和七种策略。reserve 每 300 步按上一周期两种储备的平均差值调整驻留比例。replay 复用同种子、同延迟、相反需求方向下 reserve 的驻留比例序列。实际回放用到的决策均在生成该序列的智能体耗尽任一储备之前。mapping 读取当前真实需求偏差，在这里作为有额外信息的参照策略。

ablation 换用 24 个新种子，把对下一周期储备变化的预测拆为基线和分配斜率。predict 使用平滑更新的基线和固定斜率。rls_intercept 只在决策中使用递归最小二乘拟合的基线，rls_slope 只在决策中使用拟合的斜率，adaptive 同时使用两项拟合值。其余模拟条件等同于 holdout。

burden 为两个储备跌破 0.5 的累计缺口，加上首次耗尽后的剩余步数，再除以总步数。alive 表示直到最后一步两种储备都未耗尽。summary.json 中的区间按随机种子做 10,000 次配对 bootstrap，同一个种子的延迟条件和镜像条件一起重采样。区间按各对比单独计算。

复现使用 Python 3.14.7 和 NumPy 2.5.4。示例中的路径是解压目录和两个待创建的结果目录。

python D:/yuan-study/yuan_9d1_holdout.py --experiment holdout --pilot D:/yuan-study/pilot --output D:/yuan-study/rerun-holdout
python D:/yuan-study/yuan_9d1_holdout.py --experiment ablation --output D:/yuan-study/rerun-ablation

pilot 包含复现 240 局试跑所需的原脚本及结果索引。复现比较存活、步数、储备缺口和后半程两种资源的净流入。每次新模拟核对资源库、输送队列和储备的总账。两个结果子目录分别包含配置、逐局 CSV 和分组汇总。

相关背景可参见 Keramati 与 Gutkin 的稳态调控研究。https://doi.org/10.7554/eLife.04811
