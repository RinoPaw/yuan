# Das #298：期刊版与作者预印本分版登记（候选）

**本轮只提交方案。** 不改腾讯云 `literature.tsv`、原件或全文索引，不给期刊版恢复 VERIFIED，不重新启用隔离的 ResearchGate 文件。已生效的 [来源审计](DAS_298_SOURCE_AUDIT_20261216.md) 继续有效。

| 字段 | #298，期刊版（现行） | 单独的预印本候选 |
|---|---|---|
| 版本 / DOI | Journal Version of Record；`10.1098/rstb.2025.0104`；PMC12489506 | Author-submitted preprint v1；`10.1101/2025.02.01.636016`，2025-02-06 |
| 题名 | *Dynamical interactions among protocell populations: Implications for membrane-mediated chemical evolution* | *Dynamical interactions among compositionally distinct protocell populations and its implications for evolution of early membranes* |
| 状态 / PDF | `PENDING`，`pdf_url=-`；等待期刊版合规来源 | 来源及许可元数据已核；未核 PDF 字节，拟仅书目、`pdf_url=-`。候选入口另置，不填写成已下载来源。 |
| 公开可核来源 | [出版社 DOI](https://doi.org/10.1098/rstb.2025.0104)；[PMC 条目](https://pmc.ncbi.nlm.nih.gov/articles/PMC12489506/) | [作者在 bioRxiv 发布的版本](https://doi.org/10.1101/2025.02.01.636016)；[bioRxiv API](https://api.biorxiv.org/details/biorxiv/10.1101/2025.02.01.636016) |
| 许可及关系 | 尚未核到可适用于拟归档正式版的许可；不得继承预印本许可 | [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)；[Crossref 预印本记录](https://api.crossref.org/works/10.1101/2025.02.01.636016) 的 `is-preprint-of` 关联期刊 DOI，bioRxiv 的 `published` 同值 |

## 将来如何入目录

- 先用 DOI + 版本对权威 TSV、版本旁表和产物去重。暂用旁表候选键 `das-20250206-biorxiv-v1`，不是占用新文献编号；经核对若需进权威 TSV，给预印本独立编号，用项目既有仅书目状态，保留自己的题名、DOI 和版本。关联 `is_preprint_of`、`related_id=298`、许可及其来源放机器可读旁表，老 TSV 六列不变。
- 拟使用 [bioRxiv PDF 入口](https://www.biorxiv.org/content/biorxiv/early/2025/02/06/2025.02.01.636016.full.pdf)；上轮返回 HTTP 429，这轮只重核官方元数据，未取得全文，不绕站点限制。以后实际收到 PDF 时，在临时目录核响应类型、`%PDF-`、题名、作者、预印本 DOI、v1、页数、SHA-256 及源文件许可。不得用隔离的 12 页 PDF 冒充预印本。
- 若预印本单独归档，保留作者、来源、版本、许可链接，派生文本标明来源及变更，遵守署名和非商业条件。默认不把 PDF 推到公开 Git；搜索默认按作品归并，可按版本展开，书目数和全文数分别计。任何预印本状态变化都不得改变 #298 期刊版状态；引用图号、数据版本等须明确所属文稿。
- 探测及校验的元数据响应 SHA-256：bioRxiv `573b422c8f53c384bf77b74258756f8014ad60ebd2061376350dff1fe4dc3799`；Crossref `023b2149d15285c8e32727e1d564af0eefe37bf2cf4d55ec9e829112b1d61387`。二者为响应快照指纹，不是 PDF 哈希。
