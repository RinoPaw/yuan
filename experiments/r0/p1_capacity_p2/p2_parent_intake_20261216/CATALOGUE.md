# 13:23 权威文献目录只读复核

未改 TSV、编号、原件或索引。#298 Das 正式版保持 PENDING，#323 预印本另记。#323–328 原件散列核对如下，SQLite quick_check 为 ok。

```text
2cef07dafeaac94b3bd0862e65b9438c3de64f89d90145b3a7cd08e982d50511  literature.tsv
298 PENDING -
323 VERIFIED https://www.biorxiv.org/content/10.1101/2025.02.01.636016v1.full.pdf
324 VERIFIED https://pmc-oa-opendata.s3.amazonaws.com/PMC9908044.1/PMC9908044.1.pdf
325 VERIFIED https://link.springer.com/content/pdf/10.1007/s10959-026-01487-4.pdf
326 VERIFIED https://arxiv.org/pdf/1311.3066v1
327 VERIFIED https://arxiv.org/pdf/2604.20208v2
328 VERIFIED https://arxiv.org/pdf/1701.04547v3
('ok',)
323 5a459cd10db1789d49d80056c84166188680720d6cb174c3c9fd3e7a1dfb36d3 8
324 8257ff2d3942d62b52ca13b8b30f14849e584e4b4c61733873c0e71e3296c0a6 10
325 a425d22da6d4eb7cc2c14ac1cc4b38afb71251c030c058e7fb12120c1724e13b 5
326 192dd76b2a9693a02355d8ba3538f8626ff22240159b8bc78ab43a1a3f34d687 9
327 b955f7c4e0623d944772bc1230cda531fd901cec6011c84a0459adaa06f15819 16
328 ae96057582c0543b12e1bbe2034424c07c0c0bb012dd74e59f20c6da399cdf86 20
```

末六行最后一列按文献编号限定正文片段：依次检索 molecular crowding、informative cluster size、linear programming、conditional probabilities、dynamic obstacles、trace equivalence。#328 的 20 是本轮私库正文索引读数，单列于 Git 复现。核读/映射来源见 [READING](READING.md)，本批不登记新编号、不公开转存全文。

另对 Avin、Shpitser、Pearl 的 IJCAI 条目按作者与题名核查，未见该工作；宽泛数字检索的唯一旧行是无关的 #224，不能算重复。Imbens–Manski 等前篇仍为方法映射，未编号。
