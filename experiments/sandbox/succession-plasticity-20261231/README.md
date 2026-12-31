# 有限寿命部件与持续学习 · 两组论文实验

2026-12-31。两个问题共用冻结的有限寿命机体，分别报告，均为开发研究。

| 研究问题 | 可复核的发现 | 入口 |
|---|---|---|
| [#32](https://github.com/RinoPaw/yuan/issues/32) 限料后，哪一批新件真正接手？ | 新一批 256 条限料历史中有 109 条通过九段行为考核，原时窗只认出 3 条。后移时窗能认出全部 109 条，禁用该时窗生成的写入件后 109 条全部失去通过。正常组呈相反的时间偏好 | [论文一的结果与边界](SUCCESSION.md) |
| [#33](https://github.com/RinoPaw/yuan/issues/33) 同等旧成绩下能否预测新适应？ | 比只看第一步可用性，完整图的平均绝对误差在两种图上分别低 9.88 和 10.09 个百分点。简单可达性已解释大部分，在反馈丢失成串时还需考虑时间结构 | [论文二的结果与边界](PLASTICITY.md) |

[文献及检索范围](LITERATURE.md) · [首批事前方案](PROTOCOL.md) · [补测方案](FOLLOWUP.md) · [原始文件摘要](RAW.tsv)

## 版本和执行顺序

- 主分支基线 a3291287。机器的 11 个依赖来自相邻目录，Git 文件对象见 sources.json。
- [8f35ebe9](https://github.com/RinoPaw/yuan/commit/8f35ebe92c00efad9590d6dbaf4acc485daf22be) 在首批取样前锁定入口与协议。[c692606c](https://github.com/RinoPaw/yuan/commit/c692606c514c30efc63882a72f1a6bf42aa1279a) 收录首批汇总和事后审计。
- A2、B2 是在看过首批结果之后设计的新开发实验，独立工作区先提交 8e040acbf125a8ed9d3dc2ea39aace1530bb312e，开跑前在运行端以 SHA-256 校验。获得追加公开许可后将同一份补测协议与程序存入 [950e3991](https://github.com/RinoPaw/yuan/commit/950e39912876ca7b0cac3d4560366970101bbe0c)。不把公开提交时间当成补测事前登记时间。补测时 FOLLOWUP.md、calendar.py、burst.py 的 SHA-256 分别为下列三项，顺序不变。

```text
9ffa336f9c4d61565a122f5c5f175bd21661ca802cd4b6acb5f090ccc91f39c1  FOLLOWUP.md
6d8e765f9ed4c259e04d9000992a26d12cd20b0fc45de1502a2682dd4760b85a  calendar.py
b5805675b580edbbf7e218be2442c6343f3414cf0cf32122fcb246e903b40b66  burst.py
```

## 复跑

从本目录执行，Python 3.14.4，仅用标准库。四次运行的原始输出在腾讯云 ~/yuan-experiments/succession-plasticity-20261231/ 下的 runA、runB、runC、runD。重放目录为 replayA 到 replayD。各次逐例表和压缩事件均与对应重放逐字节一致。普通仓库副本不包含这些轨迹，以下命令会生成新目录和新汇总，不覆盖已提交结果。

```sh
set -eu
python3 -B resources.py runA
python3 -B plasticity.py runB
python3 -B calendar.py runC
python3 -B burst.py runD
python3 -B summary.py A runA rerunA.json
python3 -B summary.py B runB rerunB.json
python3 -B audit.py A runA checkA.json
python3 -B audit.py B runB checkB.json
python3 -B secondary.py C runC rerunC.json
python3 -B secondary.py D runD rerunD.json
for x in A B C D; do cmp "$x.json" "rerun$x.json"; done
cmp auditA.json checkA.json
cmp auditB.json checkB.json
```

不同 Python 或压缩库版本下优先比较解析结果与解压事件。RAW.tsv 中的 events.jsonl 指解压后的字节流。A 的前缀与原 sample 核对到 146 步，检查 3,141,120 步；B 对 86,016 次探针用吸收状态概率递推复查；C 核对 1,536 条含分叉历史与 58,734 条有改写意图的调用；D 枚举长度 4、7 的所有传递模式核对预测，复核 430,080 步。检查程序由同一研究方编写，仍需外部复核。

### 表格口径

A.json 的 end 为联合考核，loss_se 为正常减本臂的概率差和世界配对标准误。build、writer、action 和 unpaid 是相对正常曾出现差异的轨迹数，其中 unpaid 指正常能支付而该臂未支付过基础操作的轨迹。auditA.json 的 all_tasks 只看九段学习。C.json 中 Y 为九段行为全过，old 和 shift 并入对应窗口生产与制造器要求，block_old 和 block_shift 只计禁用后的行为。B.json 和 D.json 中误差使用比例单位，乘 100 得百分点。full 参照不进入 B 的等预算主比较。同世界的不同窗口、图、次序、任务及干预不独立。无正式验证或独立同行评议。
