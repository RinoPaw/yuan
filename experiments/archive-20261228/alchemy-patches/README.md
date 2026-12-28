# AlChemy 实验改动

11 个本地改写版本来自 AlChemy-core 的 LambdaReactor 目录。仅收录实验改动。上游文件请使用已有、具备相应权限的原版副本。[BASES.tsv](BASES.tsv) 列出所需原版以及重建目标的 Git blob ID，均对原始字节计算。每份补丁单独应用到相应原版，不能串行叠加。

归档时已对 11 份逐一执行重建，所有原版和产物的标识均吻合。从本目录运行下面的 Bash 命令。将 BASE 设置为已有原版文件目录，输出放进一个新临时目录。

```bash
set -eu
work=$(mktemp -d)
tail -n +2 BASES.tsv | while read -r base before variant after
do
  test "$(git hash-object --no-filters "$BASE/$base")" = "$before"
  patch --batch --silent --output "$work/$variant" "$BASE/$base" "$variant.patch"
  test "$(git hash-object --no-filters "$work/$variant")" = "$after"
done
printf '%s\n' "$work"
```

[来源清单](../sources/alchemy-diff.tsv) 的 source_blob 指重建目标，repo_blob 指补丁本身。
