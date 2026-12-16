# 文献源、版本与正文索引复核｜12:51 批次

## IntervalMDP.jl：正式版 A 级方法证据

[Mathiesen, Lahijanian & Laurenti, IFAC-PapersOnLine 58(11), 1–6](https://doi.org/10.1016/j.ifacol.2024.07.416)。[TU Delft 机构库 PDF](https://repository.tudelft.nl/file/File_b1bcc167-1cdf-46a4-bb51-e6c07857044c)封面标 Final published version，正文注明 CC BY-NC-ND。引用未改版本；公开仓库放方法映射和链接，不放全文。§4 式 (3) 和算法对每个状态动作的有界概率行优化：保留下界，把剩余质量按下一步价值排序分给有余量的后继，一行必须同时满足归一化与全部分量界。固定策略/原生代理的选择语义必须维持，不能把模拟器抽样动作换成可抢最优动作的策略。

对 P2/W，这是直接路线的**计算器**，可对已经证明覆盖真实条件律的行做上下包络、吸收命中和有限窗递推。可用独立有理数小例、行极值或单调 Bellman 不等式复核浮点/GPU 结果；论文 §5 的 200 步性能实验不证明阿原 100 万票可运行，工具也不从计数中建立真实随机输入律，不鉴定来源记录语义或母史独立。相同 θ 的跨行相关与合并后的历史充分性都需要单独证明；放松后保真但可能太宽。本轮未编号、未改正式验证口径。

## Quatmann 等：保留 B 级方法映射，暂不新占条目

[arXiv 作者稿 v2](https://arxiv.org/abs/1602.05113v2)与[ATVA 正式会议版](https://link.springer.com/chapter/10.1007/978-3-319-46520-3_4)对应；只读作者稿支持 1240 状态局部参数松弛/分盒证明，尚未逐式比对付费正式版。作者稿公开可读与正式版全文可收录分开。权威 TSV 按标题及 arXiv ID 检索未见同条。暂不新占馆号：对本轮 W，尚未冻结实现共享参数或真值域，参数提升目前只支撑证书设计，历史映射已保留，不替代随机输入律与来源等价的取证。若实际提出可验证的参数共享假设，再优先入库。未将不入库理由说成来源非法。

## 权威目录与正文检索，独立只读

TSV SHA256 `2cef07dafeaac94b3bd0862e65b9438c3de64f89d90145b3a7cd08e982d50511`；SQLite `PRAGMA quick_check` 得到 `ok`。#298 Das 期刊版为 PENDING、pdf_url 为 `-`；未用 #323 预印本顶替。#323–328 均 VERIFIED，六份 PDF 实测 SHA 与既有登记一致，正文 FTS 如下：

|编号|核验对象|正文检索词|命中片段|
|---|---|---|---:|
|323|Das bioRxiv v1|molecular crowding|8|
|324|Kahan 正式版|informative cluster size|10|
|325|Berend 正式版|linear programming|5|
|326|Abate 等作者稿 v1|conditional probabilities|9|
|327|Mazouz 等作者稿 v2|dynamic obstacles|16|
|328|Bian–Abate 作者稿 v3|trace equivalence|20|

查询使用 `select count(*) from fts where fts MATCH ? and doc_id=?`，第一参数限制正文 `text:"检索词"`，第二参数为字符串编号。命中是可检索片段数，与版本许可、阅读证据等级和实验验证是不同指标。#298 正式版保持原状。
