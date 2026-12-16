# 文献入库与正文回读：#327 Mazouz，#326 Abate

2026-12-16。编号 1–327 无重号、无缺号；新增 #327 一行，其前 326 行逐字节保持。权威清单 SHA-256 `9bc91c50bf673c9642e29e910e539873861a3f5e237aca78514a600ecf0a5354` 与就绪索引一致。SQLite quick_check=ok，327 条、304 可搜，16,576 个片段。

## #327 的版本、来源和适用性

Mazouz、Laurenti、Lahijanian，[Stochastic Barrier Certificates in the Presence of Dynamic Obstacles](https://arxiv.org/abs/2604.20208v2)，arXiv v2（2026-09-18），**B 级，作者预印本**。arXiv 该版本[许可证](https://creativecommons.org/licenses/by/4.0/)链接指向 CC BY 4.0；核 [原始 PDF](https://arxiv.org/pdf/2604.20208v2) v2 页首水印、题名和作者。实际来源是 arXiv 同一官方 v2 下载；远端接收中断时，先核对已收前缀，与 Dot 云电脑从相同官方 URL 获得的原件逐字节匹配，再补尾段，拼接全件后核 SHA。无任何从搜索缓存重排的页。

原件 8 页、852,383 B，SHA-256 `b955f7c4e0623d944772bc1230cda531fd901cec6011c84a0459adaa06f15819`；已入权威库 #327 VERIFIED / public_preprint，26 段，正文查询 `dynamic obstacles` 命中 16 段。VERIFIED 只核原件版本，不表示论证已经复现或等于会刊定稿。

**映射边界：** 用正时标时变屏障只为 W 末端失配或首次进入未证区上界；[上批定向精读](../p2_evidence_route_20261216/NEXT_READING_1201.md)已记录 v2 纸面时标问题，不能直接沿用打印索引。无可审的实际 L8 随机核、双方边缘或整窗证明。新增 #327 不改变任何门；[本轮 W 方案](WINDOW_STATIC_PACKET.md)明确拆分了可迁移的推导和缺证项。

## #326 与既有版本回读

| 条目 | 核验状态 | 文本查询 |
|---|---|---|
| #298 | 期刊版 PENDING，无活动 PDF、无 PDF URL，仅书目 | molecular crowding 0 |
| #323 | bioRxiv v1 的独立预印本，VERIFIED，不替代 #298 | molecular crowding 8 |
| #324 | Kahan 正式版，VERIFIED | informative cluster size 10 |
| #325 | Berend Springer 正式版，VERIFIED | linear programming 5 |
| #326 | Abate、Redig、Tkachev [作者 v1 原件](https://arxiv.org/pdf/1311.3066v1)，[arXiv 非独占分发许可](https://arxiv.org/licenses/nonexclusive-distrib/1.0/)；非 CC 或期刊原件，VERIFIED / public_preprint，B 级 | conditional probabilities 9 |

#326 8 页、223,200 B，现场 SHA-256 `192dd76b2a9693a02355d8ba3538f8626ff22240159b8bc78ab43a1a3f34d687` 与记录一致，16 段；期刊 [DOI](https://doi.org/10.1016/j.spl.2014.01.009)只作版本关联。#298/#323/#324/#325 的文件与状态未变。公开 Git 不放原件。

## 只读复查

```sh
sha256sum literature.tsv 327-Mazouz-2026-Stochastic-Barrier-Certificates-arXiv-v2.pdf
python3 - <<'PY'
from pathlib import Path
import json,sqlite3,hashlib
p=Path('ai-reading/ready')
s=json.loads((p/'summary.json').read_text())
assert s['entries']==327
assert s['source_manifest_sha256']==hashlib.sha256(Path('literature.tsv').read_bytes()).hexdigest()
db=sqlite3.connect('file:ai-reading/ready/search.sqlite?mode=ro',uri=True)
assert db.execute('pragma quick_check').fetchone()==('ok',)
for i,q,n in [(298,'molecular crowding',0),(323,'molecular crowding',8),
 (324,'informative cluster size',10),(325,'linear programming',5),
 (326,'conditional probabilities',9),(327,'dynamic obstacles',16)]:
 got=db.execute('select count(*) from fts where fts MATCH ? and doc_id=?',
                ('text:"'+q+'"',str(i))).fetchone()[0]
 assert got==n
 print(i,got)
PY
```
