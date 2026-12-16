# #323 入库回读审计｜可搜正文，#298 保持独立

2026-12-16。本次重新读取权威库文件、TSV、版本侧车与就绪索引。此轮未改 #298、#323 的资料与状态。

- **版本与权利。** [bioRxiv v1 官方 PDF](https://www.biorxiv.org/content/10.1101/2025.02.01.636016v1.full.pdf)以浏览器下载的原字节入库；同一 21 页、832,025 字节，云端与库内 SHA-256 均为 `5a459cd10db1789d49d80056c84166188680720d6cb174c3c9fd3e7a1dfb36d3`。首页和[官方版本 API](https://api.biorxiv.org/details/biorxiv/10.1101/2025.02.01.636016)分别显示 v1、2025-02-06、CC BY-NC 4.0。关系字段 `is_preprint_of` 指向期刊 DOI `10.1098/rstb.2025.0104`；不继承版本或许可。
- **清单与检索。** TSV #323 VERIFIED、pdf_url 为官方 v1；#298 PENDING、pdf_url 为 `-`。就绪索引在本次检查时与 TSV SHA `0ef92345b42831ddfe2b4b2db59c29f6e0b78bde8f14cf36dfd9be9cb0ce3ae0` 对应，SQLite `PRAGMA quick_check` 返回 `ok`。#323 覆盖原件第 1–21 页，56 正文片段；#298 仅书目、0 正文片段。
- **实际正文查询。** `SELECT chunk_id FROM fts WHERE fts MATCH 'text:"molecular crowding"' AND doc_id='323' ORDER BY chunk_id;` 返回 8 个片段：`323:p0002:02`、`323:p0003:01`、`323:p0012:02`、`323:p0013:01`、`323:p0013:02`、`323:p0015:01`、`323:p0015:02`、`323:p0021:01`；同查询 #298 返回 0。负控 `text:"membrane fluidity"` 在这两条均返回 0。查询限制在 text 字段，证据不是题名匹配；精确短语无命中不表示文献没有讨论相应概念。
- **证据边界。** VERIFIED 表示来源与文件已核，不替代期刊版，不等于论文观点已独立复核。Git 只放核验记录，不放原件。
