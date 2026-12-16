# Das 双版本登记回执 · 2026-12-16

按 [先前方案](DAS_298_PREPRINT_REGISTRATION_PROPOSAL.md) 只增加一条书目，不顶替期刊版。权威 `literature.tsv` 已核：

| 项目 | 状态 | DOI | pdf_url / 全文索引 |
|---|---|---|---|
| #298 Royal Society 期刊版 | PENDING，原行逐字节没动 | [10.1098/rstb.2025.0104](https://doi.org/10.1098/rstb.2025.0104) | `-`；metadata_only，0 片段 |
| #323 作者预印本 v1（2025-02-06） | LOCATE，仅书目 | [10.1101/2025.02.01.636016](https://doi.org/10.1101/2025.02.01.636016) | `-`；metadata_only，0 片段 |

在文献锁内按当时最大编号递增，核对 DOI、题名、文件名及同号派生产物均不重复；原 322 行保持，仅追加 #323。索引重建后 SQLite `quick_check` 为 ok，共 323 条，299 条可检索全文。此次清单 SHA-256 `97c460a9a418196e90ccdda98a7aa6433d771f1eb753447930e2e98ca6dfd69c`。派生旁表 `ai-reading/version-notes-323-das-biorxiv.json` 用 `is_preprint_of` 回链 #298，SHA-256 `bd0214c3377636bf73cfbbada4702e37a1f0103d48fd8267d2bd754ee8111c4b`。

[bioRxiv 版本记录](https://api.biorxiv.org/details/biorxiv/10.1101/2025.02.01.636016) 与 [Crossref](https://api.crossref.org/works/10.1101/2025.02.01.636016) 核许可 [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) 和版本关系。许可仅作用于预印本，不从 #323 继承给 #298；本轮没有取得或归档预印本 PDF，也没有恢复任何相关文件的 VERIFIED 状态。Git 只归档此回执。

**#322 给 G1/G2 的边界：** G1 用固定提议窗和所有母历史判真实累计成键，把竞争退出作独立结局；删掉退出后得到的条件命中率上升，既不能代替 G1 的真实增益，也不能代替 G2 用共同生产终点和反事实对照检验必要性。
