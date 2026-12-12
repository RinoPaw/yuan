阿原 R0-A1 历史谱系观测校验
2026-12-12，UTC+8

本轮研究阿原能否在材料更替后重现旧功能。用既有 Batch49 mode 2 的 8 条历史（160–167）分析一类三代链。A 参与生成 B，B 又参与生成同一功能签名的 A，而且第一个 A 在最后一个 A 出生前已经消失。功能签名由材料类型、激活分支和无序的两个生成分支组成。四代链及两端完整规则一致的三代链是辅助指标。

重放 63,974 条谱系记录与 29,587 次生成。逐次核对实际生产者、组合伙伴、子代类型与规则，32 个状态检查点全部一致。计分区间有 10,413 次出生，主指标观测到 189 条。只重分配当时能产生同样子代且伙伴有无一致的生产选项，精确期望为 186.5 条，全部允许归属的可达到范围为 170–206 条。仅 504/10,413 次出生有多个生产者选项，支持门槛为 0/8。最宽松对照的支持为 1/8。预先规定的候选门槛没有达到。

看到主要对照的支持偏低后，增加了精确上下界分析。每条三代链的得分可拆成涉及至多两个生产者选择的项。程序枚举相互依赖的选择，再合并各独立部分的极值。每个极值都用可达到的分配通过原打分函数核对。按主要对照有 36 个计分终点可能因归属改变而改变三代链判定。随机抽样的结果与解析期望及极值一致。此分析固定原来发生的事件和材料轨迹。它检验观测对归属的敏感度，不提供干预后的物理轨迹。备选位置的完整反应库存和替代贡献本来没有写进谱系记录。结论适用于这批历史和这套判据。

PC 为 i7-13700HX，24 个逻辑处理器。24 个原生 C++ 工作线程完成 786,432 个对照样本，计算阶段 0.581834 秒。单线程耗时 5.17261 秒，逐世界及逐样本 CSV 完全相同。进程 CPU 时间的最高相邻采样区间约占整机 83%。GPU 同期用于游戏，nvidia-smi 采样显示 98–100% 利用率。研究使用 CPU。首轮编译缺少编译器目录的进程 PATH，补齐后用 GCC 16.2 完成。运行及复核由同一研究者完成。

inputs 是已有 8 条历史的只读快照。40 个二进制文件均可用 results/input_sha256.csv 核验。results 包含并行与单线程性能记录、归属抽样、精确上下界及验证结果。预先写下的方案是 yuan_lineage_protocol.txt。没有新模拟、底层规则变更或正式种子消耗。

复现示例适用于 Windows。以下假定压缩包解压到 D:/yuan-lineage，并在 D:/yuan-lineage/rerun 中提供一个空目录。从 GCC 可用的环境运行：

g++ -std=c++20 -O3 -march=native -static -o D:/yuan-lineage/observer.exe D:/yuan-lineage/yuan_lineage_observer.cpp
g++ -std=c++20 -O3 -march=native -static -o D:/yuan-lineage/bounds.exe D:/yuan-lineage/yuan_lineage_bounds.cpp
D:/yuan-lineage/observer.exe D:/yuan-lineage/inputs D:/yuan-lineage/rerun 24 32768
D:/yuan-lineage/bounds.exe D:/yuan-lineage/inputs D:/yuan-lineage/rerun/bounds.csv
Copy-Item -LiteralPath D:/yuan-lineage/results/input_sha256.csv -Destination D:/yuan-lineage/rerun/input_sha256.csv
python D:/yuan-lineage/yuan_lineage_verify.py D:/yuan-lineage/rerun D:/yuan-lineage/inputs --summary D:/yuan-lineage/rerun/verified_summary.json

原研究纲领 https://github.com/RinoPaw/yuan/blob/main/foundations/R0_CHARTER.md
历史谱系分析 https://github.com/RinoPaw/yuan/blob/main/experiments/r0/a1a1/DIAGNOSTICS_20261209.md
