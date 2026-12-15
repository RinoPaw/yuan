阿原自主性组织　2026-12-12　开发实验记录
阅读 yuan-autonomy-20261212.html。文件完全本地，浏览器可切换外浴。实验方案 autonomy_protocol.txt 与 autonomy_protocol_c.txt 在对应运行前写定。先做 A 和 B，见结果再设计单独的 C。表中 95% 区间没有多重比较校正。单人编写和复核。不是正式验证。
版本。以 RinoPaw/yuan 0921cd3e8526a2b1aa7e4be08f1a3c0e5b83b23f 的 R0、研究地图、基础 V2 及八槽协议为准。补读 fbe6cee2e3894ebaca374052b9bb5eaa8a26e962 的 V3 局部理论报告。后者是独立辅助模型。本次不修改 GitHub、主物理律和腾讯云。源码从本地上一轮探索的独立实现演进，完整包含在包内，不需要外部输入。原实验保留种子没有使用。
实际环境为 Windows PC，GCC 16.2.0 UCRT64 和 OpenMP 22 个线程，Python 3.14.7 标准库。第一次编译对三元素候选缓存报告静态数组上界警告。运行前扩容为四项，保留最大三个物理接触的断言，重新编译通过。第一份 Python 复核程序的临时名 old 与字典重名，报 TypeError 后改为 orgtime 再执行通过。未修改计分或门槛。报告 HTML 校验早期预期行数手误，复点表头和 31 个表格行后标签嵌套与编码检查通过。
保存范围。原始记录是每个世界时间点、每个配对分支的指定观测值和摘要散列，不是全量逐步电影。可按源码中的初始化和固定随机流重放。每个世界的源历史另跑一遍，对照散列、终态、ID 及随机状态。主历史共 144 条，每条 160 万步。A 的处理分支共 301989888 步，B 共 2695888896 步，C 共 4026531840 步。主历史和未干预审计重放另计。没有采用原始多个候选中最优的种子。
数据。每项 arm=1 为驱动，3 为平衡浴；汇总中 bath=13 为驱动对比减去平衡对比。24 个世界等权，世界内各起点与重复等权，配对 t(23) 区间。稀少事件接近零时优先使用观测计数；零方差不代表已知总体为零。时间单位是一次 8 槽提案，能量列为 1/20。热量为系统吸收的热。世界之间按种子块解释。所有物理守恒和编号断言在运行中开启。
A 的文件名含种子和浴。kind=0 假操作、1 中央清除、2 全场清除、3 全场清除后闭边界。t 为原历史时刻，u 为分支步数。A/M/F/W 为活跃材料、全材料、燃料、废料数。AA 是有效活跃接触数，opps 是活跃材料对可用燃料被动邻居的有效接触数。tagged、fuel_tag 为两种路径上的活跃材料数。newM 为后来进入的材料数。extinct 与 fuel_extinct 为路径消失时刻，−1 尚未断，0 初始就没有。original_spells_gone 只算最初那批活跃期是否都结束。net_flux_2 仅在 u=65536 时指后半程净转换，其余行等于累计净转换。能量含 E0、外部改变、边界输入和热量。
B 的 counts 给出自然历史的支持与入选数，B_ 为每对每侧数据。side=1 为接触有燃料的被动材料，0 为接触另一方。direct、off、exit 原始记录是时间，0 为未发生，按世界汇总为发生比例。op 为可再用机会，exact 同型，done 后继成功，fresh 新进入，after_exit 指原 B 离开之后，tagged、fuel_tag 为原 B 路径上的机会。late 只限定 8192 步之后，extinct 以 0 表示末尾尚未断。间隔均从外部换向起算。在原邻居中，第二块被动材料的身份不受限制，后继只排除原 A、B。不得解释成一次触发必然促成闭合。
C 的 kind=0..4 依次原样、全部失活、全部失活后换朝向、再换材料与空位、只换活跃标记对应的物理状态。accepted 与 changed 为本阶段接受交换数和改变的格子数，第三组增量从已换朝向状态算。den 为分层标记的残差平方和。Y、K 按方案对原始坐标打分，survivors 为初始材料中仍在场的数量。1-2、2-3、0-4 分别为原朝向、位置、活跃配置的配对差。
复核记录。A、B、C 均运行完每项 48 个世界。独立 Python 逐步重放以下指定样例，采用 ID 集合和另一套能量核算，A 核对终点状态和路径断时，B 核对机会、起点、退出、实际接力及标签，C 按层重算及检查重排剂量、能量和 2048 步结果。其余分支由 C++ 内部检查和 Python 全量分组计数核对。B 特意挑选含稀有标签的样本，检查实现用，不能充当额外统计样本。
PASS A 1 12621001 400000 4 branches
PASS B 1 12622001 451293 4 branches
PASS A 3 12621001 400000 4 branches
PASS B 3 12622001 462782 4 branches
PASS C 1 12623001 400000 5 branches through 2048
PASS C 3 12623001 400000 5 branches through 2048

以下 PowerShell 命令在新的解压副本中执行，避免覆盖原始材料。把 $root 改为已解压文件所在目录的真实盘符绝对路径。仅复核数据、更新报告使用末尾五条 Python 命令即可。不要关闭 assert。
$root='C:/Users/rino/Documents/Codex/2026-12-09/neng/work/autonomy-verify'
$env:Path='D:/Environment/msys64/ucrt64/bin;' + $env:Path
$cxx='D:/Environment/msys64/ucrt64/bin/g++.exe'
$py='D:/Environment/Python/python.exe'
& $cxx -std=c++17 -O3 -Wall -Wextra -fopenmp "$root/autonomy.cpp" -o "$root/autonomy.exe"
& $cxx -std=c++17 -O3 -Wall -Wextra -fopenmp "$root/autonomy_c.cpp" -o "$root/autonomy_c.exe"
& "$root/autonomy.exe" "$root/autonomy_" A
& "$root/autonomy.exe" "$root/autonomy_" B
& "$root/autonomy_c.exe" "$root/autonomy_" C
& $py "$root/autonomy_stats.py"
& $py "$root/autonomy_stats_c.py"
& $py "$root/autonomy_verify.py"
& $py "$root/autonomy_verify_c.py"
& $py "$root/autonomy_render.py"
