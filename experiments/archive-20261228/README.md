# 实验归档与版本核对 · 2026-12-28

[实验总索引](../../EXPERIMENTS.md) · [分支和标签快照](refs.tsv) · [既有批次目录](../../docs/research/experiment-catalog/README.md)

范围为核对时可访问的阿原实验源码、实验协议、验证脚本、判断及其勘误。以 [main 的原快照](https://github.com/RinoPaw/yuan/tree/d7e0d326596797647516920d82be3f35365e0de2) 为底本，保留原文件，在首页补入索引入口。新收录的同名异版按来源隔离。原文中的“仅存本机”“未上 GitHub”等描述保留当时语境。批次内提到的短提交号可能来自单独的实验仓库。

## 从来源找到文件

共 **5,672 项来源对应关系**，指向 3,142 个仓内路径、3,017 个不同的文件内容标识。数量包含重复副本，不能解释成实验次数。原主分支本来就有的文件仍在原路径，来源表只列参与本轮比对的材料。已比对 24 个分支和 48 个标签，标签指向 47 个不同对象。与主分支相同的历史版本无需逐引用重复列出。

| 来源表 | 记录数 | 范围 |
|---|---|---|
| [pc](sources/pc.tsv) | 2692 | PC 上的 ContinuousLifeLab 各工作副本、P2、L8 与多体实验 |
| [tencent](sources/tencent.tsv) | 832 | 腾讯云主线、历轮研究笔记、独立工程与早期对照 |
| [tencent-extra](sources/tencent-extra.tsv) | 411 | 腾讯云 ContinuousLifeLab 和补充研究目录 |
| [alchemy-diff](sources/alchemy-diff.tsv) | 11 | 人工化学实验中改动的上游源文件 |
| [workspace](sources/workspace.tsv) | 139 | 当前研究工作区的实验、审计和结论 |
| [workspace-lab](sources/workspace-lab.tsv) | 120 | 模拟器、采晶与学习实验工作区 |
| [library](sources/library.tsv) | 175 | 12 个实验包与 8 份独立研究文稿的代码或报告对应关系 |
| [branch](sources/branch.tsv) | 149 | 分支中与基线不同的实验材料 |
| [tag](sources/tag.tsv) | 1143 | 标签指向的历史实验差异，按目标 ID 前缀区分 |

每行依次为来源、原相对路径、原文件 Git blob ID、仓内 Git blob ID 和仓库根目录下的路径。按原文件名查 source_path，再按 repo_path 找文件。原路径下没有单独副本时，按清单可从内容相同的文件恢复目录。分支名和标签名的完整对应见 [refs.tsv](refs.tsv)。工作区和电脑是归档快照，未把本地未提交的修改当成正式分支结论。

- 同一内容只需一份，依赖相邻路径的主线保留实际副本。2,227 条 PC 记录仅有换行差异，使用已有 LF 内容。将每个 LF 还原为 CRLF 即可重得原标识。原始字节可用 `git cat-file blob <repo_blob>` 读取。
- 11 份基于 AlChemy 的改动以[可验证补丁](alchemy-patches/README.md)存放。其他记录的两个标识相同。
- 原始轨迹、逐例输出、机器日志、部署配置、凭据、展示站和第三方全文不在此次归档内。原文中的原始输出路径和少数相对链接指向来源端。在仅有源码和摘要的条件下，依赖旧输出的核验脚本需另外提供相应文件。空目录 coverage-20261227 没有实验可收录。既有目录曾记录的旧 PC 批次在本次查找时不在原位置，沿用旧目录和仓库中已有的材料。
- 历史归档不改变[研究优先级](../../ROUTE_LEDGER.md)，不启动实验或启用正式种子。后补的摘要注明日期、原始汇总文件及摘要值。尚无结论的方案只保留为方案。

## 校验归档快照

在本次归档提交的仓库根目录运行。检查使用 Git 对象，避免检出时的自动换行转换。以后修改被引用的文件时，应在历史提交核对，或另建快照。

```python
from pathlib import Path
import csv
import subprocess

def git(*args):
    return subprocess.check_output(["git", *args])

tree = {}
for item in git("ls-tree", "-rz", "HEAD").split(b"\0"):
    if item:
        attr, path = item.split(b"\t", 1)
        tree[path.decode()] = attr.split()[2].decode()

seen = set()
root = Path("experiments/archive-20261228/sources")
for source in sorted(root.glob("*.tsv")):
    with source.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            key = row["source"], row["source_path"]
            assert key not in seen, key
            seen.add(key)
            assert tree.get(row["repo_path"]) == row["repo_blob"], key
assert len(seen) == 5672
print(len(seen), "source entries verified")
```

## 归档位置

| 目录 | 内容 |
|---|---|
| [sandbox](../sandbox/) | 近期实验按批次就地排列，含中止、修正与复核 |
| [workspace](workspace/) | 接手、再生产、回读、审计与决策 |
| [tencent](tencent/) | 老版本、独立研究笔记、积木、动力学与在线学习 |
| [pc](pc/) | 分支之外的工作副本、独立审计、压力测试和多体基准 |
| [lab](lab/) · [packages](packages/) | 独立验证包、模拟器与游戏的实验逻辑 |
| [branches](branches/) · [tag-versions](tag-versions/) | 相对既有内容新增的历史版本 |
