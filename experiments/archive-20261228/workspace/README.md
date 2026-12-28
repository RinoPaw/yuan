# 阿原研究记录 | 互生与成员接替

2026 年 12 月 25 日 · 开发批 R2、R3

**结论**　当相互生产的规则预先给定时，两类成员可以在原有成员全部退出后继续生产。只剩一个成员时，最大的风险是它来不及产生另一类成员就退出。两种起点的终点恢复率为 22.66% 与 63.87%。本批没有检验系统如何形成、维持或改写生产规则。

| 阅读顺序 | 记录 | 要回答的问题 |
|---|---|---|
| 1 | [R2 结果](experiments/sandbox/reciprocal-constraints-20261225-r2/RESULTS.md) | 数量恢复是否来自内部后继生产？ |
| 2 | [R3 结果](experiments/sandbox/reciprocal-constraints-20261225-r3/RESULTS.md) | 当只剩一个成员，留下哪一类有什么影响？ |
| 3 | [R2 预登记](experiments/sandbox/reciprocal-constraints-20261225-r2/PREREG.md) 和 [R3 预登记](experiments/sandbox/reciprocal-constraints-20261225-r3/PREREG.md) | 哪些条件提前确定，哪些解释属于事后分析？ |

## 研究判断

本轮保留三处限制。第一，今晨旧批的五项失败保持原判，R2 完整复现原来的 21 个终点。第二，R3 预测的精细次序在抽样中未完全复现，4 个 A 比 1 个 B 多恢复 2 次。第三，模型未提供材料、能源和生产规则的内生来源。完整互生与外源供给可以得到同样的恢复比例。下一项值得判断的问题是，能否从原 C0 空间记录中找到新一轮生产所需的搭档、空位和材料同时在场的机会，进而区分生产能力不足和缺乏机会。这里没有新开 C0 实验。

## 数据与核验

R2 含全部 25 条连续结果、224 条有限规模运行的逐条审计及事件文件摘要。5,475,103 条二进制事件（约 93 MB）保存在腾讯云原目录，未装入本包。R3 含全部 2,048 条轨迹的逐次数据及两种计算结果。两批均在腾讯云先冻结文件再运行。复核脚本为同一研究者编写。本地事后核对未改变主实验。

进入每个批次的目录后，可用以下命令检查文件，原结果不受影响。

```sh
sha256sum -c PRERUN_SHA256SUMS
sha256sum -c POSTRUN_SHA256SUMS
```

## 从副本复现

建议使用 Linux、Python 3.14.4 和 NumPy 2.3.5。以下命令在任一批次目录中创建临时副本，保留原始记录。R2 需要约 100 MB 的事件存储。随机流、浮点实现和运行环境均可能影响逐字节对比。

```sh
workdir=$(mktemp -d)
cp PRERUN_SHA256SUMS "$workdir/"
awk '{print $2}' PRERUN_SHA256SUMS | while IFS= read -r file; do
    cp "$file" "$workdir/"
done
(cd "$workdir" && sh run.sh)
diff -r results "$workdir/results"
```

R3 另有事后核验。在含原始 results 目录的 R3 文件夹中，可以执行 python3 -B crosscheck.py。对应核对环境为 Python 3.12.16、NumPy 2.3.5、SciPy 1.17.0。

## 与项目的关系

原项目参考 [R0 研究纲领](https://github.com/RinoPaw/yuan/blob/2cb6186c1561d75661dd899fc690f29ece74c631/foundations/R0_CHARTER.md)。本包是工作副本，未公开提交。正式 32 个种子未作为输入提供。本次使用旧协议的开发根，未核对正式保管表，不作零交集声明。
