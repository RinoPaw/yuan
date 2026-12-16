# #323 作者预印本 v1：官方 PDF 已入库，#298 期刊版不变

2026-12-16。#323 此前登记为 LOCATE 是因为许可证和书目已核实，但尚无可验证的全文字节；直连 PDF 返回 HTTP 429。这次在云浏览器打开 [bioRxiv v1 官方 PDF](https://www.biorxiv.org/content/10.1101/2025.02.01.636016v1.full.pdf)（HTTP 200），从 PDF 查看器下载原件。未使用 ResearchGate、二次渲染或网页截图替代文件。

- Souradeep Das、Ruchira Pal、Sudha Rajamani，[预印本 DOI 10.1101/2025.02.01.636016](https://doi.org/10.1101/2025.02.01.636016)，2025-02-06，v1。PDF 首页与 [bioRxiv 版本记录](https://api.biorxiv.org/details/biorxiv/10.1101/2025.02.01.636016)核对题名、作者、日期、版本与 [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)；[Crossref 元数据](https://api.crossref.org/works/10.1101/2025.02.01.636016)另核与期刊 DOI 的版本关系。
- 21 页、832,025 字节，PDF 头和尾校验通过，SHA-256 `5a459cd10db1789d49d80056c84166188680720d6cb174c3c9fd3e7a1dfb36d3`。分段传至权威库后拼接，整份核对同一 SHA；标既有 #323 为 VERIFIED，记录官方 pdf_url、版本和许可，不新占编号、不覆盖已存原件。VERIFIED 仅指来源、文件及版本完整，不表示同行评议。
- SQLite quick_check 通过；#323 是 public_preprint，21 页均有文本、56 片段可搜。清单 SHA-256 `0ef92345b42831ddfe2b4b2db59c29f6e0b78bde8f14cf36dfd9be9cb0ce3ae0` 与就绪索引一致。此次核验不等于精读。
- #298 期刊版保留 PENDING、无 PDF URL，仅书目且 0 正文片段。#323 的权利、内容与 SHA 不移用给 #298。Git 只归档本记录。
