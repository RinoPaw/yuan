# 文献清单 1–324 与正文索引回读

2026-12-16，本轮只读复核。清单 SHA-256 `363ec9d6c73946d09367c0a9aa6ff7fad447c74bca50042398ef704a4060b1d9` 匹配就绪索引；324 条书目，301 条可搜，16,477 个片段。编号 01–09 有前导零，按整数核验 1–324 无缺号、无重复，逐行 archive_status 与清单一致。SQLite `PRAGMA quick_check` 为 `ok`。

| 编号 | 状态 | 文本索引 | 实际正文检索 |
|---|---|---|---|
| #298 | 期刊 DOI 10.1098/rstb.2025.0104，PENDING，pdf_url 为 `-`；无活动 PDF。 | 0 片段，仅书目 | `molecular crowding` 0 |
| #323 | [bioRxiv v1](https://www.biorxiv.org/content/10.1101/2025.02.01.636016v1.full.pdf)，CC BY-NC 4.0，VERIFIED，公示为预印本。 | 21 页，56 片段 | `molecular crowding` 8 |
| #324 | [Kahan 等，期刊正式版](https://pmc-oa-opendata.s3.amazonaws.com/PMC9908044.1/PMC9908044.1.pdf)，VERIFIED。 | 10 页，27 片段；原件第 10 页底部另篇评论不索引。 | `informative cluster size` 10 |

#324 的原件题名、作者、DOI `10.1093/ije/dyac131` 与 [NIH OA 元数据](https://pmc-oa-opendata.s3.amazonaws.com/PMC9908044.1/PMC9908044.1.json)相符，`is_manuscript=false`；PDF 首页明示 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。439,393 字节，SHA-256 `8257ff2d3942d62b52ca13b8b30f14849e584e4b4c61733873c0e71e3296c0a6` 对上云端和权威库，MD5 `21fe0eb0020b5ee6c27cff5eb8c8c3ca` 对上发布记录。以 DOI、PMCID 和正规化题名关键词查当前全清单，仅 #324 命中；未找到并列预印本或旧重复行，不据此断言库外不存在版本。派生索引中 #324 未命中另篇评论 DOI dyac174；原件未重新裁页。#323 的许可和字节没有借给 #298。

## 只读复查命令

在权威库目录执行，无写入：

```sh
sha256sum literature.tsv 324-Kahan-2023-Estimands-Cluster-Randomized-Trials.pdf 323-Das-2025-bioRxiv-Protocell-Populations-v1.pdf
python3 - <<'PY'
import csv, hashlib, json, sqlite3
from pathlib import Path
t=Path('literature.tsv')
with t.open() as f:
    rows=list(csv.DictReader(f,delimiter='\t'))
r={int(x['id']):x for x in rows}
assert len(r)==len(rows)==324 and set(r)==set(range(1,325))
p=Path('ai-reading/ready')
which=json.loads((p/'summary.json').read_text())
assert which['source_manifest_sha256']==hashlib.sha256(t.read_bytes()).hexdigest()
with (p/'manifest.jsonl').open() as f:
    m={int(x['id']):x for x in map(json.loads,f)}
assert set(r)==set(m) and all(r[i]['status']==m[i]['archive_status'] for i in r)
db=sqlite3.connect('file:ai-reading/ready/search.sqlite?mode=ro',uri=True)
assert db.execute('PRAGMA quick_check').fetchone()==('ok',)
for i,q,n in [('298','molecular crowding',0),('323','molecular crowding',8),
              ('324','informative cluster size',10)]:
    ids=db.execute('select chunk_id from fts where fts match ? and doc_id=? order by chunk_id',
                   ('text:"'+q+'"',i)).fetchall()
    assert len(ids)==n
    print(i,r[int(i)]['status'],len(ids),[x[0] for x in ids])
assert not db.execute("select chunk_id from fts where doc_id='324' and text like '%dyac174%'").fetchall()
PY
```

#323 八个命中位于 PDF 第 2、3、12、13、15、21 页；#324 十个命中位于第 1、2、3、5、6、7、8、9 页。查询限制 text 字段，未用标题命中代替正文。此处全文可搜不承诺逐字提取准确或全文已逐页精读。
