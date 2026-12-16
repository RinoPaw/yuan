阿原　V2 朝向与接力　2026-12-12
先看 yuan-direction-20261212.md。两轮开发探索都使用独立实现，未拉取或覆盖历史运行包。GitHub RinoPaw/yuan f7b553522d9e4f05be448e23cb891046fbe6248f 仅作物理规则和研究现状依据。方案文本保存在 protocol 和 protocol_b 中。最终 C++ 源码对应实际执行，初次编译时输出流 log 遮蔽了 math 函数，已在测试前改成 std::log。无门槛调整。测试运行观察开关签名相同。原始 CSV 保留每个活跃期、每个分支对的结果和可重算的种子；A 仅留第一种子 arm1 的完整接受事件日志，B 未留逐事件全日志。原始场可用种子和源码重新生成。单人复核。

运行环境 Windows，GCC 16.2 UCRT64，Python 3.14.7，仅标准库。A 使用 20 个 OpenMP 线程，B 使用 22 个。重算时应在一份新的解压副本执行，文件名固定，避免覆盖原始记录。用绝对路径，先确认工作目录位于预期盘符。以下 PowerShell 假设已解压到 C:/Users/rino/Documents/Codex/2026-12-09/neng/work/yuan-verify，按实际绝对路径调整。

$folder='C:/Users/rino/Documents/Codex/2026-12-09/neng/work/yuan-verify'
$gcc='D:/Environment/msys64/ucrt64/bin/g++.exe'
$env:Path='D:/Environment/msys64/ucrt64/bin;' + $env:Path
$py='D:/Environment/Python/python.exe'
& $gcc -std=c++17 -O3 -Wall -Wextra -fopenmp "$folder/yuan_direction.cpp" -o "$folder/yuan_direction.exe"
& "$folder/yuan_direction.exe" "$folder/yuan_direction_" test
& "$folder/yuan_direction.exe" "$folder/yuan_direction_" main
& $py "$folder/yuan_direction_audit.py"
& $py "$folder/yuan_direction_stats.py"
& $py "$folder/yuan_direction_pairs.py"
& $gcc -std=c++17 -O3 -Wall -Wextra -fopenmp "$folder/yuan_direction_b.cpp" -o "$folder/yuan_direction_b.exe"
& "$folder/yuan_direction_b.exe" "$folder/yuan_direction_"
& $py "$folder/yuan_direction_stats_b.py"
& $py "$folder/yuan_direction_audit_b.py"

仅复算表格及独立审计可直接执行上面五条 Python 命令。保留 assert，不使用 -DNDEBUG 或 Python -O。A 工程测试为 12612999，运行到第 1600000 步就停止，不用于结果。正式开发世界在收集期后允许跟完活跃期。
A 的 0、1、2、3 按顺序为 DRIVE uniform、DRIVE context、EQ uniform、EQ context。worlds 为世界总账，sum_AA、sum_material 是 150 次采样的总和。126120xx_臂.csv 中 start、first_...、stop 为绝对步，0 表示未出现。off_channel 2 被动，3 耦合。byseed 为各世界汇总，summary 为 16 个世界均值和名义 95% 区间。Ncontact 指遇到新被动材料，NO 指有燃料机会的起点个数，NY 指实际接上的起点个数。给定机会的比率如有分母为零，不生成 16 块的组级平均。第一轮 64 个世界有 426237 次观测窗内的燃料正向激活。这里的 first 指一次活跃期内首次，不指该材料从未激活。
B 的 1、3 分别为 DRIVE、EQ，各用 context。pairs 为入选计数，pair_种子_臂.csv 为原始配对。first 和 second 为相对步，0 表示未达到。open 与 closed 表示 B 的初始朝向，后续允许自发转动。paired_byseed 为世界汇总，paired_summary 的 13 为 DRIVE 减 EQ。净转换数等于正向减逆向。A 和 B 的随机数按 tick 共用，仅在对应配对内使用。所有能量整型按 1/20 为单位。分支从换向后初态出发，能量、初始活跃接触和总接触数均检查。
独立抽核选取第一条 DRIVE 和第一条 EQ 历史中首个开组二次成功且闭组未成功的时刻，各取 0、1 和该稀有记录对应的重复。属于特意抽取极端用例的程序检查，不是盲审或额外统计样本。
SHA256SUMS.txt 供解压后校验，使用原始字节，换行形式影响哈希。
