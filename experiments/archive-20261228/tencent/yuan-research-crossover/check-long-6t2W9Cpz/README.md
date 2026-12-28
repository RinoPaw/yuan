# 阿原极简 V2 长程复核

本目录独立保存对照，不修改源模型。原始三个 Python 文件的 SHA-256 在 sha.txt。Python 3.14，NumPy 2.3.5。腾讯云单进程依次运行各模型。两组云端计时使用 OPENBLAS_NUM_THREADS=1 和 OMP_NUM_THREADS=1，nice -n 8。耗时含数据生成、动作和评测，不含构造模型，不能当成独立推理延迟。

## 三组问题

- paired.py 复现 bench_seconds.py 的两档 32 维种子 4003、4004，打开字典 D2。paired.jsonl 保留逐条件输出。两种模型共用外部随机过程，选择之后得到的训练经历可以不同。原始 R_d3、R_d1、R_d3 循环使相邻周期边界规则相同。
- matched.py 用 9200 至 9203 四个种子，16 和 32 维各运行 3600 步。每 300 步切换，R_d1、R_d2、R_neg 为一个周期。各维度共享同一 32 维随机输入的前 16 列，共用路费、探索、观测噪声。32 维只多 16 列干扰。按种子交替模型顺序。每 900 步记录分段计时、误差、收益、记忆数、窗口长度、进程 RSS 页数。RSS 包含解释器、同一进程之前的分配和基准记录，不能据此断定无泄漏。晚期误差取每个阶段的后半段。各项比较均为开发观察。
- probe.py 在独立执行环境中使用相同版本 NumPy 与相同源码，检查阿原在 R_d3 阶段预测时实际采用的表达式，并将正确的三元乘积再接 tanh 作为额外一列给 D2。这个对手使用答案先验，用于判断缺失表达式对分差的影响。probe-local.log 仅比较精度与选用次数，禁止跨机器比较速度。日志中 Dict-D2-Online 对应加了一列的模型。

## 复现命令

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
sha256sum -c sha.txt
nice -n 8 python3 -B paired.py >paired-repeat.jsonl
nice -n 8 python3 -B matched.py >matched-repeat.jsonl
python3 -B summary.py
python3 -B probe.py
```

summary.py 默认读取原始 matched.jsonl。检查复跑文件时把脚本中的输入文件名改为 matched-repeat.jsonl。
