# #328 回读与 IntervalMDP.jl 正式版方法映射

2026-12-16。本轮权威馆藏只读。328 条无重号；327/328 本版分别为独立作者预印本，#298 保持 PENDING。就绪索引 SHA-256 `2cef07dafeaac94b3bd0862e65b9438c3de64f89d90145b3a7cd08e982d50511` 对上 TSV，SQLite quick_check=ok，305 条可搜。旧清单没有新增条目。

| ID | 版本及文件 | 正文项与命中 |
|---|---|---|
| #298 | 正式版 PENDING，无活跃文件 | 0 段 / molecular crowding 0 |
| #323 | bioRxiv v1 VERIFIED，不替代期刊版 | 56 / molecular crowding 8 |
| #324 | Kahan 正式版 VERIFIED | 27 / informative cluster size 10 |
| #325 | Berend 正式版 VERIFIED | 57 / linear programming 5 |
| #326 | Abate 作者稿 v1 VERIFIED | 16 / conditional probabilities 9 |
| #327 | Mazouz 作者稿 v2 VERIFIED，CC BY 4.0 | 26 / dynamic obstacles 16 |
| #328 | Bian–Abate 作者扩展稿 v3 VERIFIED | 40 / trace equivalence 20 |

**#328**：[arXiv 官方 v3 版本页](https://arxiv.org/abs/1701.04547v3)、[原件 PDF](https://arxiv.org/pdf/1701.04547v3)，2017-04-27。arXiv 版本页提供的是[平台非独占分发许可](https://arxiv.org/licenses/nonexclusive-distrib/1.0/)，不推定为 CC 或可公开转发；文章未混写为会议定稿。库中 27 页、2,265,197 B，哈希 `ae96057582c0543b12e1bbe2034424c07c0c0bb012dd74e59f20c6da399cdf86` 对上官方源记录、许可侧车和索引；证据 B，核作者稿的定向方法论，VERIFIED 只指文件身份。复核命令与预期沿用 [#328 入库记录](../p2_exact_review_20261216/BIAN_ABATE_CATALOGUE_328.md#只读命令)，本轮再核了每件实际 PDF 哈希与索引相等、旧 #298 活动路径不存在。

## IntervalMDP.jl：A 级，同行评议正式版方法映射，未分配新馆号

Mathiesen、Lahijanian、Laurenti (2024)，*IntervalMDP.jl: Accelerated Value Iteration for Interval Markov Decision Processes*，[DOI 10.1016/j.ifacol.2024.07.416](https://doi.org/10.1016/j.ifacol.2024.07.416)；[代尔夫特理工机构库正式版](https://repository.tudelft.nl/file/File_b1bcc167-1cdf-46a4-bb51-e6c07857044c)，校内封面明确标 Final published version，正文 CC BY-NC-ND 4.0。本轮核正文式 (1)、(3) 和按下游值排序、分配剩余质量的解释；没有复现 GPU 性能或原文算例。

- **一行可查、不能任意拼上界。** 已证每个后继的概率区间 [lᵢ,uᵢ] 时，求续命中期望应同时约束 Σpᵢ=1。对最大化任取 λ，`λ + Σ max_{pᵢ∈[lᵢ,uᵢ]} pᵢ(vᵢ−λ)` 是可验的行级上界；每项线性最值取端点。最小化反向得下界。这是对论文所用行优化的独立对偶复核，不采信求解器结果本身。
- **刚好一票命中、下一票不命中的小反例。** θ∈[2/5,3/5]，给定同一 θ 且两票条件独立时，事件序列 1,0 的概率 θ(1−θ)∈[6/25,1/4]。若只证任何正概率前缀下下一票的条件概率位于该区间，并允许这些行独立取极值，合法外包是 [4/25,9/25]。边际概率相同还不够：若两票同值，1,0 概率为 0。行外包更宽，只说明证书保守，不证明真实 W 超界；前者仅在同一 θ 的共同约束本身可审时使用。不能从同一代码、随机浴或观察相关性推共同约束。
- **阿原应用边界。** 要形成保守 W 全窗概率界，先在不泄漏未来信息的相关增广状态上给 P、Q 各自正确的条件行覆盖、守恒与来源标签，再做有限窗回推。某两个前缀的局部几何相同，不保证 Q 的隐藏根后验或下一票条件核相同。路径内的条件行证书不提供跨母史联合独立；使用共享参数收紧区间也不授权新链。未齐则保持负筛未决。

```python
from fractions import Fraction as F
l,u=F(2,5),F(3,5)
separate=(l*(1-u),u*(1-l))
same=(min(l*(1-l),u*(1-u)),F(1,4))
assert separate==(F(4,25),F(9,25))
assert same==(F(6,25),F(1,4))
print(separate,same)
```
