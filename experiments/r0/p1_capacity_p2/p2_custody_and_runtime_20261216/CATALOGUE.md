# 13:36 权威目录只读复核

不变更 TSV、论文、版本或索引。#298 正式版仍 PENDING、不以 #323 预印本替换。#323–328 的 PDF 散列与目录记录核对如下：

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

SQLite `PRAGMA quick_check` 为 ok；使用 `select count(*) from fts where fts MATCH ? and doc_id=?` 按正文范围和编号计片段。末六行依次搜 molecular crowding、informative cluster size、linear programming、conditional probabilities、dynamic obstacles、trace equivalence。#328 的 20 是私库本轮读数，不是 Git 复现。本批只保存方法映射，不转存 PDF，不新增目录编号。

新篇查重：Provenance Semirings、Karvounarakis、正式 DOI、TraceLink 与 Avin 等题名/DOI 检索均未发现重复编号。
