# 13:55 权威文献目录只读复核

未改目录、索引、全文或编号。#298 期刊版保持 PENDING；#323 是独立预印本文本。#323–328 原件摘要与上一轮一致。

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

SQLite `PRAGMA quick_check` 为 ok；按 `text:"词组"` 和字符串编号查询正文片段。末六行主题依次为 molecular crowding、informative cluster size、linear programming、conditional probabilities、dynamic obstacles、trace equivalence。#328 的 20 是私库现场值，不是 Git 读数或论证强度。本批新增内容仅为方法映射，不转存全文。

Nosek 等（PNAS 10.1073/pnas.1708274114）按题名和 DOI 查重未中；只作本轮方法映射。Dwork 2015 的 The Reusable Holdout 已是 #27，不当新篇或另建条目。
