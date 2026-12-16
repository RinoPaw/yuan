# 清单、版本与 FTS 独立回读（11:41 批）

直接重查权威清单、原件与 SQLite，未改入库状态。整数编号 1–324 全齐且归一后无重号；TSV 与就绪索引同为 SHA-256 `363ec9d6c73946d09367c0a9aa6ff7fad447c74bca50042398ef704a4060b1d9`，324 行状态逐项一致，SQLite quick_check 为 ok。

| 条目 | 来源与版本 | 全文索引 |
|---|---|---|
| #298 | DOI 10.1098/rstb.2025.0104，期刊版 PENDING；无活动文件、无 PDF URL。 | 0 段；查正文 `molecular crowding` 0。 |
| #323 | [bioRxiv v1](https://www.biorxiv.org/content/10.1101/2025.02.01.636016v1.full.pdf)，CC BY-NC 4.0；不同 DOI、许可和原件，VERIFIED 不替代 #298。 | 56 段；同词 8 个命中，与 9bc6e44 记录的片段 ID 完全一致。 |
| #324 | Kahan 等 2023，[NIH 官方正式 PDF](https://pmc-oa-opendata.s3.amazonaws.com/PMC9908044.1/PMC9908044.1.pdf)及 [PMC 元数据](https://pmc-oa-opendata.s3.amazonaws.com/PMC9908044.1/PMC9908044.1.json)；CC BY 4.0、VERIFIED，version_of_record。DOI 与规范化全题名均只命中 #324。 | 27 段；查正文 `informative cluster size` 10 个命中，和 9bc6e44 相同。第 10 页混排的评论 dyac174 未进入派生索引；原 PDF 原样保留。 |

复用 [9bc6e44 的只读命令](../p2_review_20261216/CATALOGUE_324_AUDIT.md#只读复查命令)，增加对 DOI/正规化全题名唯一匹配、两份活跃 PDF 实际 SHA 与就绪索引相等、#298 活动路径不存在的断言。#324 为 439,393 bytes，MD5 `21fe0eb0020b5ee6c27cff5eb8c8c3ca`，SHA-256 `8257ff2d3942d62b52ca13b8b30f14849e584e4b4c61733873c0e71e3296c0a6`；#323 SHA-256 `5a459cd10db1789d49d80056c84166188680720d6cb174c3c9fd3e7a1dfb36d3`。查询均限制在 text 字段，不以书目标题匹配当作正文命中；检索核验与定向精读分别记。
