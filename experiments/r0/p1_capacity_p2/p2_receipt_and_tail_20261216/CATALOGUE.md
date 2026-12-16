# 13:11 权威文献目录只读复核

未改编号、TSV、PDF 或正文索引。#298 Das 期刊版为 PENDING，`pdf_url=-`；#323 Das 预印本仍独立且不顶替。#323–328 现存原件 SHA-256 与登记一致。输出最后六行末列依次对应六个正文搜索词：molecular crowding、informative cluster size、linear programming、conditional probabilities、dynamic obstacles、trace equivalence。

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

SQLite 只读 `PRAGMA quick_check` 为 ok；`select count(*) from fts where fts MATCH ? and doc_id=?`，第一参数 `text:"检索词"`，第二参数为编号字符串。#328 命中 20 片段是私库索引复核，与 Git 检出和论文证据等级分开。Random123、Kiefer、Quatmann、Basin 等按题名和 DOI、适用 arXiv 号查重均无匹配；本轮只归档阅读映射，不编号、不转存全文。
