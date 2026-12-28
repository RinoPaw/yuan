# 阿原连续学习核验包

先阅读 Yuan-Learn-Twice-20261226.md。HISTORY.md 是实际编程前的纸面推演。PROTOCOL.md、LOCK.sha256 记录主批约定和代码。TIMING.md、TIMING_LOCK.sha256 记录看过主批后另做的反证。REFERENCES.md 列出项目原件。版本历史见 history.bundle，仅含本地实验子目录，未发布到项目仓库。

## 复现

在有 Python 3.12、常用 shell 工具、sha256sum 和 cmp 的 Linux 环境，解压后在目录内运行 `sh verify.sh`。Python 无第三方依赖。新输出建在临时目录并逐字节比较。请勿用禁用断言的 Python 选项。原始开发环境为 Python 3.12.16，Debian 13。若查看版本顺序，可在解压目录执行 `git clone history.bundle local-log`，再查看 local-log 内的提交。主批代码冻结于 c2bbc39，主结果留档于 b71dc35，额外检验冻结于 39d3441。

## 如何核对一条记录

- out/metrics.csv 为主批分支表。world 前两位是 U、V 的实际要求，后两位是 C、D。kind 取 parts、battery、permit，分别为读取实片、常驻表和须有对应片许可的常驻表。arm 标出干预。主例取 1234、parts、intact。probe 按 C、D、U、V 顺序，缺项用下划线。hits16 统计收入，built16 包含花过成本的空壳，liveW16 只算有接点的后继写片。
- out/events.jsonl 每行一条完整记录。log 中 t、cue、a、hit 表示步、入口、出手和进料。reader 是活动读片，writer 是选中的片或常驻表，value 为空时没有实际写入。built.raw 指向采集所得的 token，built.src 指向来源。preview 是步末读数。ops 在指定步末读数之后生效。各分支编号独立解释，重复编号不能跨反事实拼接。
- out/audit.json 为复核摘要。196 项比较均通过，表示预测与程序相符。原始失败仍逐条保留。timing/paired.jsonl 为后续时序检验的早复制和原配对记录，timing/timing.json 为汇总。
