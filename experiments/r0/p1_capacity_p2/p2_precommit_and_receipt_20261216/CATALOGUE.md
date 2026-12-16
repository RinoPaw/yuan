# 13:29 权威文献目录只读复核

未改权威 TSV、全文、编号或 SQLite。#298 正式版仍为 PENDING；#323 预印本独立，不顶替。#323–328 原件及正文索引核对如下：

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

SQLite `PRAGMA quick_check` 为 ok；正文命中通过 `select count(*) from fts where fts MATCH ? and doc_id=?` 查 `text:"…"` 与文献编号。末六行的词依次为 molecular crowding、informative cluster size、linear programming、conditional probabilities、dynamic obstacles、trace equivalence。#328 的 20 来自私库，非 Git 原件检查。TraceLinking／TraceLink／题名未中现有条目；只做[阅读映射](READING.md)，未编号、未公开转存。
