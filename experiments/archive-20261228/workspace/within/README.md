# 阿原 · 原成员使用自己造出的部件

先读同包研究简报和 scope.md。cases.csv 是 49 个实例的索引，分支名与成员编号须一起使用。计数单位是事件，不能用作总体成功率。第一列 S 是组合，J 是共轭，C 是复制。原文件行号从 1 开始，时刻采用原始 tick。

## 无原始归档也能做的检查

使用 Python 3.10 或以上的标准库。解压后在本目录执行，不要加 -O。

```sh
sha256sum -c SHA256SUMS
python3 -B verify.py
python3 -B logic_check.py
```

第一段程序校验正向和反向核算是否指向同一事件，验证 49 例的时间顺序、规则与当时可选的配方，并在两个位置、三个来源、最多六次操作的小例上对照所有可能的材料归属。第二段复核正文中两例、搭档来源分层及排列计数。这些检查使用导出的表，不能替代重新读取事件原档。

## 从原档复算

完整复算还需要腾讯云的 c0-context-20261210-v1 原始目录，默认在 ~/yuan-foundations 下。可将下方最后一个参数换成原档的本地副本路径。原始文件不写入、不复制到包中。使用临时目录，不覆盖已有结果。

```sh
set -eu
dst=$(mktemp -d)
for n in audit reverse alternative toolchain
do
    python3 -B "$n.py" "$HOME/yuan-foundations/c0-context-20261210-v1" > "$dst/$n.json"
    python3 -B -c 'import json,sys; a,b=map(lambda f:json.load(open(f)),sys.argv[1:]); assert a==b' "$n.json" "$dst/$n.json"
done
```

- audit.py 核原始程序和 18 份数据的摘要、共同前缀、ID、位置、搭档、规则、活化、转移、消耗以及程序的后进先出归源。同时向前传播同类材料的可能来源集合。仅关心一份材料时，合并取并集，未空的堆保留集合，空堆清零。
- reverse.py 从每次使用记录向前追溯。每次物料进入某格记一个节点，节点指向原有的未空堆和新份额的上一处来源。逆向枚举可达的活化者。两套算法均由同一作者编写。
- alternative.py 和 toolchain.py 是看到结果后追加的诊断。读取 reverse.json 里的事件编号，分别检查原操作前的库存与四邻空位，并按 ID 追溯制备 B 时的伙伴。后者每行记录 A、P、B、终点产物、P 出现时刻和行号、P 是否在窗口内出现、P 在终点是否在场、P 和 B 活化种类是否不同，以及制造 P 时的对侧搭档。
- audit.json 中每项的 sites、rules、act_types、lineage_lines 依次对应 A、B、终点产物、制造 B 时用到的对侧搭档。events_lines 从活化开始，包括原程序归源下的搬运与最终消耗。同类可交换判据确保活化者身份，不要求每份可能材料都沿同一条搬运路径。alternative.json 中 remaining 为假设移除目标份额后，各空邻格里符合 A 某一配方的活化料候选，三列为位置、种类、数量。它只给出条件上界。
- example.json 是 64_S 中 25401 这一例的原件节选，每行首项为 1 起始的文件行号，余下按原始列顺序。life 为 25401、25814、26505、27740 的身份行以及 25401 作组装者的行。flux 为相应材料来源行。events 包含 25401 与 26505 的活化及指定材料的实际搬运和消耗。该例以外的明细见 cases.csv 和 audit.json。

## 执行记录

2026 年 12 月 26 日，腾讯云 CPU，Python 3.14.4，未运行世界模拟器。事前范围和主程序的校验见 before.sha256，反向实现见 crosscheck.sha256，追加诊断见 diagnostic.sha256。远程执行只在标准输入中内嵌所需的同一份 JSON 常量，包内程序从相邻文件读取。主程序原先尝试的同步调用返回 INVALID_ARGUMENT，未采用任何不完整输出。改用可追踪任务后正常完成。实际采用的四份计算及例证摘录均退出 0。原件目录和固定哈希见 inputs.json 和 audit.py。
