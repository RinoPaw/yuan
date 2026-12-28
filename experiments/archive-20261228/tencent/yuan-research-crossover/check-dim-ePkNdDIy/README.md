# 阿原 · 固定 360 步维度复核
2026-12-21。原版脚本快照见 original.sha。复查现有数据可直接运行 python3 -B summarize.py 和 python3 -B compare.py。

seeds.jsonl 记录腾讯云实测。先复查原种子 5000–5003 的 64 维，再对 13000–13031 比较阿原 16、32、64 维。前 8 个新种子额外比较同维 D2。各维复用相同的核心 16 维输入、距离、噪声和探索随机数，附加噪声另行生成。行动可不同，观测随行动变化。每季后 60 步四选项相对无噪真值的均方误差低于 0.02 算过关。all3 要求同一局三季达标。计时 s 包括仿真主循环，不含初始化及数据生成。更新延迟只计 observe。按模型分批计时，硬件负载可能波动。

window.jsonl 来自另一台执行环境，使用相同源码，64 维，按种子交替测试窗口上限 48 和 96。只在该文件内对比计时。compare.py 校验窗口 48 与腾讯云指标。没有测试更高维的窗口效果。

如需重跑请在此目录的副本中执行以下命令，保留原数据。不要直接运行 bench_dim_scale.py，其主程序会写外部项目路径。
```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B check.py > seeds.jsonl
python3 -B window.py > window.jsonl
python3 -B summarize.py
python3 -B compare.py
```
