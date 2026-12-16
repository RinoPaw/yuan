# #325 Berend 等正式版入库及权威目录回读

2026-12-16。Daniel Berend、Philip A. Ernst、Aryeh Kontorovich、Rishi Kumar，*Exact Expressions for the Maximal Probability that all k-wise Independent Bits are 1*，*Journal of Theoretical Probability* 39:58。[正式全文](https://link.springer.com/article/10.1007/s10959-026-01487-4)，[出版社下载](https://link.springer.com/content/pdf/10.1007/s10959-026-01487-4.pdf)。出版社页和原件许可均核 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。本次从原下载入口取得 HTTP 200 application/pdf，最终仍为 Springer 同一 DOI 路径（附出版社 cookie 提示查询参数），未用镜像、二次渲染或截图替代。首页题名、作者、DOI及许可证与 45 页 PDF 实物相符。**A 级方法文献**：定向核读正式全文与二阶矩问题；不等于阿原流独立性得到认证。

- 权威库 #325 VERIFIED / version_of_record，原 PDF 45 页、812,515 B，SHA-256 `a425d22da6d4eb7cc2c14ac1cc4b38afb71251c030c058e7fb12120c1724e13b`。去重按 DOI 和规范化题名；为真正新条目，既往 324 条逐字节不变。版本侧车记录原始源、许可与用途。
- 索引重建、SQLite quick_check=ok；#325 45 页有提取正文、57 段，正文短语 `linear programming` 命中 5 段。清单 SHA-256 `965ba820e28bde8225b945b949ca20cbb41e42f8d4715f094c83f405cb7e0b1a` 与索引一致，325 条，302 可搜，16,534 片段。公式与字体提取仍回原件，不把索引当作逐字核读。
- #298 期刊版保持 PENDING，无活动 PDF、索引仅书目，对 `molecular crowding` 正文命中 0；#323 bioRxiv v1 VERIFIED，正文同词 8；#324 Kahan 正式版 VERIFIED，`informative cluster size` 正文命中 10。三条原状态、来源与旧 PDF 指纹均未变。

槽 5 映射见 [独立性稽核](MOTHER_INDEPENDENCE.md)。反例是母史命中边际相同、任意两条独立，但联合全零概率 21.6%，说明二项式检验前必须审联合分布，而非只查种子重复或相关系数。它不诊断阿原实际流有关联。

## 只读回读

在文献目录内执行：

```sh
sha256sum literature.tsv 325-Berend-2026-K-Wise-Independent-Bits.pdf
python3 - <<'PY'
import csv,hashlib,json,sqlite3
from pathlib import Path
p=Path("ai-reading/ready")
t=Path("literature.tsv")
with t.open() as f: rows=list(csv.DictReader(f,delimiter="\t"))
r={int(x["id"]):x for x in rows}
s=json.loads((p/"summary.json").read_text())
with (p/"manifest.jsonl").open() as f: ix={int(x["id"]):x for x in map(json.loads,f)}
assert len(rows)==325 and set(r)==set(ix)==set(range(1,326))
assert hashlib.sha256(t.read_bytes()).hexdigest()==s["source_manifest_sha256"]
assert all(r[i]["status"]==ix[i]["archive_status"] for i in r)
db=sqlite3.connect("file:ai-reading/ready/search.sqlite?mode=ro",uri=True)
assert db.execute("pragma quick_check").fetchone()==("ok",)
for i,q,n in [(298,"molecular crowding",0),(323,"molecular crowding",8),
              (324,"informative cluster size",10),(325,"linear programming",5)]:
    hits=db.execute("select count(*) from fts where fts MATCH ? and doc_id=?",
                    ('text:"'+q+'"',str(i))).fetchone()[0]
    assert hits==n
    print(i,r[i]["status"],hits)
PY
```

Git 只归档来源、核验与映射，不放原 PDF。
