# #325 复核、#326 入库及旧版分离

2026-12-16。清单 326 条，新增 #326；旧 325 行逐字节一致，无新重复编号。权威 TSV 与就绪索引 SHA-256 `886551e36c55c9cbbeea8b58933258f8649980ccf38ac95024be715d79b13b6f` 一致；SQLite quick_check=ok，303 条可搜，16,550 片段。

| 条目 | 取证 | 正文回读 |
|---|---|---|
| #298 | DOI 10.1098/rstb.2025.0104 的期刊版仍 PENDING，无活动文件与 PDF URL。 | 仅书目；molecular crowding 0。 |
| #323 | bioRxiv v1 VERIFIED，独立预印本，不替代期刊版。 | molecular crowding 8。 |
| #324 | Kahan 正式版 VERIFIED。 | informative cluster size 10。 |
| #325 | Berend 等（2026）[Springer 正式全文](https://link.springer.com/article/10.1007/s10959-026-01487-4) / [PDF](https://link.springer.com/content/pdf/10.1007/s10959-026-01487-4.pdf)，CC BY 4.0，证据 A（定向核读）。45 页、812,515 B，SHA `a425d22da6d4eb7cc2c14ac1cc4b38afb71251c030c058e7fb12120c1724e13b` 再核相符。 | 57 段；linear programming 5。 |
| #326 | Abate、Redig、Tkachev，[作者公开 arXiv v1](https://arxiv.org/abs/1311.3066v1) / [原 PDF](https://arxiv.org/pdf/1311.3066v1)，从 arXiv HTTP 200 application/pdf 下载。存档为 VERIFIED / public_preprint，证据 B（核作者稿正文，未逐式校定稿）。 | 16 段；conditional probabilities 9。 |

#326 PDF 8 页、223,200 B，SHA-256 `192dd76b2a9693a02355d8ba3538f8626ff22240159b8bc78ab43a1a3f34d687`。题名、PDF 的 arXiv v1 标志与作者上传记录相符；[授权页](https://arxiv.org/licenses/nonexclusive-distrib/1.0/)是给 arXiv 的非独占分发许可，不是一般性 CC 许可。只将仓储合法公开的作者稿存入私有文献库，公开 Git 不转发 PDF。出版 DOI [10.1016/j.spl.2014.01.009](https://doi.org/10.1016/j.spl.2014.01.009)记于版本侧车作关系，不将 v1 标成期刊正式版。对 DOI、arXiv 编号和规范化题名去重后才给新编号。

**与槽 5 的关系。** 作者稿定理 2 给初态及条件转移误差包络到全轨迹的乘积界；适用本模型仍需要实际发行构建、随机输入律、含槽 5 来源与槽 6 真实使用的增广状态，以及逐状态或 W 事件专属误差证书。源码/公式核对提供充分路线，不是证书，详见 [补证清单](WINDOW_EVIDENCE.md)；0.3333 个百分点目前未证。#325 的两两独立矩反例另见 [母史检查](MOTHER_CHECKLIST.md)，二者不互相补签。

## 复查

```sh
sha256sum literature.tsv 325-Berend-2026-K-Wise-Independent-Bits.pdf 326-Abate-2013-Conditional-Probabilities-TV-arXiv-v1.pdf
python3 - <<'PY'
from pathlib import Path
import hashlib, sqlite3, json
p=Path('ai-reading/ready')
s=json.loads((p/'summary.json').read_text())
assert s['entries']==326
assert s['source_manifest_sha256']==hashlib.sha256(Path('literature.tsv').read_bytes()).hexdigest()
db=sqlite3.connect('file:ai-reading/ready/search.sqlite?mode=ro',uri=True)
assert db.execute('pragma quick_check').fetchone()==('ok',)
for i,q,n in [(298,'molecular crowding',0),(323,'molecular crowding',8),
              (324,'informative cluster size',10),(325,'linear programming',5),
              (326,'conditional probabilities',9)]:
    a=db.execute('select count(*) from fts where fts MATCH ? and doc_id=?',
                 ('text:"'+q+'"',str(i))).fetchone()[0]
    assert a==n
    print(i,a)
PY
```
