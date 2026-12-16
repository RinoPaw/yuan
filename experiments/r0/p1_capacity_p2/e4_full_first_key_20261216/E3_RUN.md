# E3 六对同构建补齐（执行前）

`80f9836` 的 `e4_trace_dev_20261216/prepare.py` 原字节，与 `c324723` 的 `native_engineering_20261216/v2/{native_l8_run.cpp,l8_reference.hpp}`、上级 `replay.py`、`lhidden/{events01,events25,events6}.hpp` 原字节放到空目录 D（头在 D/lhidden），Linux x86_64、GCC14.2.0/Python3.12.16。命令 `bash e3_six_pairs.sh "$D"`。这是同一有完整接受流的开发构建，不替换物理。开发号沿用已记录工程号 `2026121673 + 2*model + bath`，仅比较同种子开关，不算独立统计样本。模型 A/A2/A3 × EQ/DRIVE；每对两臂各 100k、其余全同。

每对实际物理文件（含 RNG）和接受流逐字节相同，独立 Python 回放状态、整数账、滚动指纹、观察积分 21 个检查点。六对/六次都过才记本次新构建开发 E3 齐；失败保留首差和上下文，不改阈值或种子，不启后续 E4；本脚本无 E4/CAL/G1/G2 调用。
