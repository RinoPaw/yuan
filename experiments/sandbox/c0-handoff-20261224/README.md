# 阿原 C0 | 接替链复核工具

这是一份只读分析程序及下一阶段方案。它不包含任何历史原始记录或逐例输出。需要已有的 c0-context-20261210-v1 归档。Python 3.11 或以上、NumPy 2.3.5。请不要使用 python -O。输入目录和输出目录分开，输出位置必须是全新路径。

## 阅读与复算

1. PLAN.md 记录这次旧数据复核事前写下的判据。原批结果当时已经公开，所以属于探索。NEXT.md 是下一步的建议，未启动。
2. test_paths.py 用 15 个合成正负例检验接替逻辑。check_inputs.py 复核文件摘要、时间、位置、身份、规则、材料归源、共同前史与原批计数。
3. trace.py 对分叉后的事件进行正向遍历和反向核对。其余三个程序是事后诊断。inspect_candidates.py 和后续脚本专为本次归档及已观察到的命中数编写，不应用来筛选新样本。
4. 在有原归档的环境执行下列命令。后续命令只读既有数据和前面输出，写新文件。第二次运行请另选空路径。

```sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
src="$HOME/yuan-foundations/c0-context-20261210-v1"
dst="$PWD/recheck-01"
python3 -B test_paths.py
python3 -B trace.py "$src" "$dst"
python3 -B inspect_candidates.py "$src" "$dst"
python3 -B opportunities.py "$src" "$dst"
python3 -B opportunity_all.py "$src" "$dst"
```

## 输出怎么读

- counts.csv 一世界一路径一行。G 是实际组装，M 是曾活化且被消耗的材料来源。C 为复制组，S 为组合组，J 为共轭组。32 与 64 是世界边长。所有统计共享同一个开发种子，不是独立重复。
- first 和 two 是前一跳、前两跳路径数。different 要求前两种即时功能不同。return_F 要求第二次产出的即时功能回到起点。exit_later_alive 要求新旧交叠且旧的先退。any_post 是旧者退出后新者仍有对应角色的实际贡献。same_B 和 exact_triples 是有符合功能和进一步符合实际产物的三元组数。complete 展开每个末端事件后才是四元组数。founders 按每组不重复起点计。gap_complete 是旧者先退而新者较晚才诞生的另一类。
- fresh、detached、noncopy、same_rule、same_type 是 1 到 5 级逐级收紧的四元组。pre 与 post 按三元组统计，在同一个后继寿命中，取旧者退出前后等长可见时段，各自有没有至少一次符合的出手。两侧重叠可同时为真。它只能作描述性时间参照。
- paths.csv 记录每条命中及对应的日志行，branch 为 overlap 或 gap，level 为 0 至 5。line 和 deathline 指 lineage.bin 的记录，actrow 指 events.bin，fluxrow 指 flux.bin，行号从 1 开始。每条记录用小端无符号 64 位整数表示，依次为 8、8、10 列。gone 空白是到观察结束仍未记录退出。F 是原批即时功能投影，rule 是完整规则，kind 是实体自身类别。相同 F 不代表完整规则相同。不同世界的编号不可拼接。
- repeats.csv 连接共享中间两个实例的两轮，按路径列出，可能共用前缀。strict 表示两段均达 3 级。both 只核最早的乙在末次出手前也退出。
- provenance.json 记录输入摘要和首轮统计文件摘要。candidate_check.json 只对固定搭档、实际选择和历史输入做单步条件复算，不等于模拟干预。
- geometry.json 与 opportunities.csv 是观察到的世界状态允许的几何与规则机会。后者按四元组给出各条件成立的全局 tick 数，不能解读成抽中了多少次操作。F_possible 要求存在空位与可产生目标功能的对侧搭档。other_partner 排除当轮旧甲本人，other_active 进一步要求该方向有相应的活化材料。both_active_nocopy 又排除直接复制。自由材料、行动者是否被选中、方向及实际分支仍不全，故正数仅为机会的上界。零只约束当时的世界状态和这条指定路线。
- 当前工具接受的归档摘要固定在代码中，避免误用。审计未执行原模拟器，也没有推断未记录的随机选择。
  
[原程序和口径](https://github.com/RinoPaw/yuan/tree/main/experiments/r0/c0_context) · [研究纲领](https://github.com/RinoPaw/yuan/blob/main/foundations/R0_CHARTER.md)
