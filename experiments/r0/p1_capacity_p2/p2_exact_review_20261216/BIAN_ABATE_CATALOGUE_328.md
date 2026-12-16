# #328 作者扩展稿入库｜#327 版本和旧文献索引回读

2026-12-16。权威清单已扩至 328 条，编号按整数核对无重号或缺号，前 327 行逐字节未动。就绪索引和清单 SHA-256 同为 `2cef07dafeaac94b3bd0862e65b9438c3de64f89d90145b3a7cd08e982d50511`，SQLite quick_check=ok；305 条可搜，16,616 段。

## #328 Bian–Abate 作者扩展稿

Gaoang Bian、Alessandro Abate，[On the Relationship between Bisimulation and Trace Equivalence in an Approximate Probabilistic Context (Extended Version)](https://arxiv.org/abs/1701.04547v3)，arXiv v3，作者公开扩展稿，**B 级**（定向核作者稿，未以会议版替代）。[arXiv 的非独占分发许可](https://arxiv.org/licenses/nonexclusive-distrib/1.0/)是作者给 arXiv 的公开分发授权，不把它写作 CC 复用许可。权威私有文献库留原 PDF，公开 Git 仅留核验和映射。

从 [作者仓储官方 PDF](https://arxiv.org/pdf/1701.04547v3)取得 HTTP 200 原件，并以同 URL 的 12 个 HTTP 206 分段核远端。远端拼接原件与云端一次下载哈希相等，核题名、作者、首页 arXiv v3 水印、头尾与页数。27 页、2,265,197 B，SHA-256 `ae96057582c0543b12e1bbe2034424c07c0c0bb012dd74e59f20c6da399cdf86`。DOI/作者稿编号/规范化题名均无旧匹配后登记 #328 VERIFIED / public_preprint。索引 40 段，正文短语 `trace equivalence` 命中 20 段。

**映射到 W：** 有限期标签轨迹误差可在可核的近似双模拟/匹配核下包络；要舍弃完整日志，先证明保留的标签和状态能判定 W，并给控制失配的反馈核。实现随机根配对与观测标签投影不能混为一谈。[f586c20 的定向核读](../p2_first_hit_usage_20261216/NEW_READING_1212.md)已有有限根暴露的反例；[本轮两路线](W_FINAL_ROUTES.md)仍标整窗缺证。这篇论文不会签 S1 或 G1。

## #327 与旧条目现场复核

| 条目 | 版本状态 | 正文命中 |
|---|---|---|
| #298 | 期刊正式版 PENDING，无活跃 PDF 与 PDF URL，仅书目 | molecular crowding 0 |
| #323 | 独立 bioRxiv v1 VERIFIED，不顶替期刊版 | molecular crowding 8 |
| #324 | Kahan 期刊正式版 VERIFIED | informative cluster size 10 |
| #325 | Berend Springer 正式版 VERIFIED | linear programming 5 |
| #326 | Abate 作者 v1 VERIFIED | conditional probabilities 9 |
| #327 | [Mazouz arXiv v2 作者预印本](https://arxiv.org/abs/2604.20208v2)，CC BY 4.0，VERIFIED/public_preprint，B 级 | dynamic obstacles **16**（26 段正文） |

#327 已重新核库内 PDF SHA-256 `b955f7c4e0623d944772bc1230cda531fd901cec6011c84a0459adaa06f15819`、8 页、852,383 B，与 [官方 PDF](https://arxiv.org/pdf/2604.20208v2)归档证据同版。合法来源与许可核验不确认定理无误。原归档提到的旧映射路径名称有误，应读 [READING_NEXT_1201.md](../p2_evidence_route_20261216/READING_NEXT_1201.md)；本轮只在新档勘误，原件及旧散列不回写。

## 只读命令

```sh
sha256sum literature.tsv 327-Mazouz-2026-Stochastic-Barrier-Certificates-arXiv-v2.pdf 328-Bian-Abate-2017-Approximate-Probabilistic-Bisimulation-arXiv-v3.pdf
python3 - <<'PY'
import hashlib,json,sqlite3
from pathlib import Path
p=Path('ai-reading/ready')
s=json.loads((p/'summary.json').read_text())
assert s['entries']==328
assert s['source_manifest_sha256']==hashlib.sha256(Path('literature.tsv').read_bytes()).hexdigest()
d=sqlite3.connect('file:ai-reading/ready/search.sqlite?mode=ro',uri=True)
assert d.execute('pragma quick_check').fetchone()==('ok',)
for i,phrase,n in [(298,'molecular crowding',0),(323,'molecular crowding',8),
 (324,'informative cluster size',10),(325,'linear programming',5),
 (326,'conditional probabilities',9),(327,'dynamic obstacles',16),(328,'trace equivalence',20)]:
 got=d.execute('select count(*) from fts where fts MATCH ? and doc_id=?',
               ('text:"'+phrase+'"',str(i))).fetchone()[0]
 assert got==n
 print(i,got)
PY
```
