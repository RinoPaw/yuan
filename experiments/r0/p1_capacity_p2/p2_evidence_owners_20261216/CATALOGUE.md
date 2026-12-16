# 权威文献目录只读复核

本轮未编号、未变更 TSV、未替换正式版、未公开转存源 PDF。#298 期刊版保持 PENDING；#323 的 bioRxiv 预印本独立登记，不顶替。#323–328 现存原件的 SHA-256 与上一轮一致。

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

最后六行第三列为私库正文命中片段数，依次检索 `molecular crowding`、`informative cluster size`、`linear programming`、`conditional probabilities`、`dynamic obstacles`、`trace equivalence`。只读执行 `PRAGMA quick_check` 及 `select count(*) from fts where fts MATCH ? and doc_id=?`，查询词限制在 `text:"…"`，编号以字符串绑定。#328 的 20 来自私库索引，与 Git 干净检出和文献核读证据等级分开记。

按题名、DOI 和 arXiv 号另查 Quatmann 与 Kiefer，未与现有记录匹配。按 Random123、Parallel Random Numbers、DOI 10.1145/2063384.2063405 查重也无匹配。本轮新增的是方法笔记，不改库编号和索引。
