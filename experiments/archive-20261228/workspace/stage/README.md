# 阿原 · 离线复核包

先读同包的研究简报和 scope.md。scope.md 在计算前固定分析范围。旧报告已经读过，这一批属于探索。两个入口采用同一作者的两种实现，未做独立团队复核。未把其他研究者的意见当成验证。本包不含原始世界、未公开的整批行为轨迹或正式种子。

## 离线检查

在解压目录运行下列命令即可检查所有文件的完整性、重新计算三个实例的排列组合、枚举全场条件下的配对，并检查两份统计表是否一致。仅依赖 Python 3.10 以上的标准库。不要用优化模式关闭断言。

```sh
sha256sum -c SHA256SUMS
python3 -B verify.py
```

## 从腾讯云原档复算

在有下述原档的环境运行。C0 使用标准库，采晶使用 NumPy 2.3.5。每个脚本可选一个参数作为对应原档根目录。脚本读取原件并向标准输出写结果。以下示例在新建的临时目录中留副本，避免改写原档。

```sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
dst=$(mktemp -d)
for n in records check_chains sentinel propagate coverage retrieval
do
  python3 -B "$n.py" > "$dst/$n.json"
  python3 -B -c 'import json,sys; a,b=map(lambda p:json.load(open(p)),sys.argv[1:]); assert a==b' "$n.json" "$dst/$n.json"
done
```

- C0 默认读取 ~/yuan-foundations/c0-context-20261210-v1，文件为 context.cpp 及 runs/32_S、runs/64_S 的 lineage.bin、events.bin、flux.bin。三个二进制文件分别为小端 8、8、10 列无符号 64 位整数。records.py 内含文件摘要。第一份输出的配对统计每列为［事件对数，搭档去重数］。只读成功历史，无法还原全部被拒绝的尝试。
- check_chains.py 用另一种整数编码实现重新查找三例。每条记录的五个 ID 顺序为［搭档，旧组装者，旧产物，新组装者，新产物］，行号从 1 开始。downstream 列依次为后代 ID、行号、时刻、搭档、实际类别、相容选择、旧规则可得类别、旧规则是否不具有该类别、同一选择下是否必变。parent_a2 为新组装者的直接双亲，a_or_b_in_ancestry 仅沿组装者与搭档关系追溯，未计供料。
- sentinel.py 检查 11 对交叠历史。upper 依次为新组装者退出后产物在场时长、有空位时长、有空位且该处有相应活化料的时长。这是机会的上界。contrast 为［后代 ID，全部相容选择是否改变 F，至少一种是否改变 F］。未把同一见证重复计作独立试验。
- propagate.py 只按实际成功的组装和活化顺序传递规则变化，遇首个可见分歧或歧义即停。assembly 的 line 指 lineage.bin，activation 指 events.bin。natural 的 altered_rules 计数含用于核对的初始标记，不代表自然分支被改写。coverage.py 穷举所有符合规格的规则并检验每对距离。live_list 是提交该次读取前全场在世的合格替换。它不保证读取权限、相邻、位置或真实成本相等。两份脚本的替换均只在分析副本中。
- retrieval.py 默认读取 ~/yuan-research-notes/context-match-20261226/results/mine.npz。仅恢复 11C 开发编号 61243001 至 61243048 对应的原可见输入坐标。未创建新随机世界。输出均值顺序为长、短、基础、切换。区间列表为［配对均差，下界，上界，负差数，平数，正差数］。
- 记录摘要分两批。analysis-lock.txt 中的范围先冻结，两个主脚本分别在执行前核对版本。followup-lock.txt 标记第二实现和事后诊断，不能当作事前注册。远端为只读标准输入执行，两个有本地依赖的诊断将依赖源码与主程序合并后执行，包内保留使用同一逻辑的模块版本。另将四份诊断脚本按原模块逐一在内存装入，四份输出都与初次结果一致。自动复算不包含区间与统计量的外部审稿。
