# 阿原｜当次读取与后续行动

先看同包研究报告。只看结果，无需访问仓库。完整复算使用与原批一致的三份源码，按 sources.json 校验，不需要云端运行目录。原仓库的程序、私有笔记和原始大文件未打包。未修改任何线上项目。单团队本地计算，使用 GCC 14.2.0、Python 3.12.16、小端 Linux。未使用正式种子。

## 快速核对

解压后进入本目录。标准库即可，不要使用 -O 禁用断言。八位规则值是 0 到 7 的排列，二进制中从最低三位起依次存下各项。CSV 中的规则字符串保留前导零。

```sh
sha256sum -c SHA256SUMS
python3 -B verify.py
```

## 全程复算

把下方最后一个参数换成持有三份指定源文件的阿原仓库根目录。复算只在临时目录生成文件。无需联网，不用 GPU。Linux 环境需安装 g++、Python 3.11 以上和常规命令行工具。原始读数、大约 155 MiB 的模拟文件和临时可执行程序不覆盖现有目录。

```sh
sh reproduce.sh /path/to/yuan
```

脚本先在本地重建无干预数据，核对 18 份文件 SHA-256。以原 W 实现作内存副本，在规定的事件间修改一次新物品的规则或该步读取值。身份、库存、能量、原生接受条件和抽取代码沿用原版。终点固定为原操作时刻，同一个 ID、格子和产物种类。使用相同编号，结果确定。读取了丰富成功历史才选中这批样本，没有独立样本或自然概率的含义。

## 文件索引与边界

- REPLAY.md、scope.md、follow.py、double.py 和 match.json 说明断供复现。inputs.json 为旧档摘要，cohort、audit、toolchain 和 refined 为旧轮冻结输入。follow.json 中 activations 记录替代件在全窗内的活化次数，double.json 把活化限制在 A 在场时。全窗中所有替代件均未向原 A 的后续操作提供被标记的同类份额。other_stock 等分类按原生标签，只有 certain 标记为真才能按本口径唯一识别。
- TEST.md、test.py、intervention.cpp 和 result.json 给出第一步的九例。original 为原样，skip 为无搭档的回退值，self 仍做组合但以 A 代 P。sham 和 change 只在有共同改动量时使用，指 B 活化类别不变或改变，不保证 B 两种配方都没变。out 中 at 是原操作，same_k 是分支点后至原时刻的同种料成功使用次数，total 是 A 全部成功次数。observed.txt 是逐臂原始记录。技术注释中的 draw 文件只用来解决原选择不唯一的情况。
- MEDIATION.md、mediate.cpp、mediate.py 和 mediation.csv 将改动前移到 P 出现时。swap 两位数字是互换的从零开始的位置，另有原值和 A 规则。flip 表示 B 活化类别改变。before_delta 表示制造 B 前除 P 规则外的格点状态差异数，下一编号不同另加一。exposed 表示原 A 在原时刻实际读 P 制造 B。read 是只在制造 B 时替换读数，write 是提前改写 P，rescue 是提前改写后仅制造 B 时读回原值。未发生读取时救援结果为空。其余字段依次描述操作成功、空位、活化与自由库存、全部操作、同种用料、来自 B 的次数和终点来源。
- ORIGIN.md、origin.py 与 origin.csv 对 28215 穷举 P 的相同即时功能排列。prior 为能产生这个 P 的上游规则，在本例也等于对应 B 规则。alt_Q_live 与 alt_P_live 是相应时刻全场共存者。same_cycle 为循环类型相同。origin-events.json 为原生摘录，每条首项是原始文件行号，其余按原字段顺序。
- SIDE.md、side.cpp、side.csv 是三组先验已知的例证。ALL.md、variants.py、all.cpp 和 all.csv 为完整的 96 × 8 检验。mask 是恢复读取的组合，最低位 1 对应 6,178,902，位值 2 与 4 依次对应 6,274,798 和 6,392,085。actual 为实际成功读取的位组合，other 是额外成功次数。at 为主终点，empty、active、free 为终点操作前的格子和两种原料，total 为制造 B 后到终点 A 的成功次数，from_B 表明终点使用了 B 活化的份额。via_A、via_left、via_right 按三个时刻依次给出新物品规则，后两者均是 32688 的读取。按 mask 0 到 7 排列主终点，01010101 表示只取决于首次恢复，00001111 表示只取决于第三次恢复。
- RETURN.md、returns.py 和 returns.csv 检查用料产物后来是否被同一 A 读取或提供材料。possible 按同类可交换计算，direct 按原标记，sole 还要求同格同类只有一份且归源唯一。tail.json 按时序保留 6 例后续读取者的实际组装与材料来源。所有追踪止于原 A 退出或原窗结束，未让同类替代。
- 各阶段的 .sha256 文件是本地校验记录，并非外部预注册。verification.log 保存 13 份核心结果复算记录。追加核对另用 followup.sh 在同一已匹配的原始数据上重建，完整复算脚本也包含这一步。两次计算共享源码，不能算独立团队复现。
