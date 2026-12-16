# 13:43 文献复核｜私人清单封存与独立时戳各能证明什么

静态核读与候选协议边界。没有真实读取/比对正式号、没有封存或送第三方盖章、没有发号或执行。本轮 [父入口裁定单](DECISION.md) 未签；P2 HOLD、R1–R4 空，正式 32 不动。权威目录查重见 [CATALOGUE](CATALOGUE.md)，不占号、不转存源 PDF。

## 新篇｜Haber、Stornetta 1991：How to Time-Stamp a Digital Document

*Journal of Cryptology* 3, 99–111 (1991)，[Springer 正式全文](https://link.springer.com/content/pdf/10.1007/BF00196791.pdf) · [DOI 10.1007/BF00196791](https://doi.org/10.1007/BF00196791)。**A 级**，从出版社直接核读 13 页正式刊版本相关段落，首页标 © 1991 International Association for Cryptologic Research。本稿只链接、自写映射，不声称原文再分发许可。

**读到的机制。** §4.1–4.2 将文件压缩为摘要，再由时戳服务签名；签名能核谁给哪个摘要签了哪个时间，但服务自身不可信或串通仍可能出错。§5.1 的链接方案把早期请求信息连入后续证书，一并利用其他人保留的后续证书，约束插入或回填；§5.2 的分散方案在受控诚实比例、签名和伪随机假设下把信任分摊到若干见证者。硬盘 mtime、文件内日期、单人可改的内链都不构成这种外部约束。论文关注证书登记时间，不自动证明文件最初何时产生、登记人有授权或文件陈述为真。

## 对非公开 48 槽及 E4 后置裁号的映射

1. **先承诺唯一、实际可打开的字节。** 若 Rino 批准 A，按新批适用的截止点锁定唯一候选账，将父范围、阶段、版本、48 槽顺序与归属、生成程序/输入（若用）、拒收及停止规则、编码方式一起写入规范化的承诺载荷，私下保留可打开的原件。简单拼接字段 $(1,23)$ 与 $(12,3)$ 都可生成同一字串“123”，即使用强哈希也没有绑定两个结构中哪一个。应先定字段边界、类型与顺序。若名单未公开且可能被枚举，普通哈希摘要不是保密证明；候选方案是在私有载荷内纳入独立高熵秘密盲化值，按威胁模型审查隐藏性，公开仅最小必要的摘要。盲化值与原件仅给授权核验者，不发布逐号摘要，也不从“有一个盲化值”推正式根独立。
2. **独立锚要能核时序，还须排除备选套利。** 由已批准、与项目执行者相分离的见证或受控时间服务给同一阶段摘要回执。时间戳和新批首次提议的真实起始位置各需可核时间域或可靠的见证顺序；若都用有精度区间的时钟，至少要证回执最迟时间早于起始最早时间，区间相交则不能签事前。提前给两份不同摘要盖的章可能都真实，仍无法防止看新 E3 后挑其一；必须同时证明此阶段槽只登记**一个有效承诺值**，同值多副本/多见证不构成备选。登记变更若允许，旧项撤销与重新冻结只能按明确批准的前瞻规则留下历史，不能在看过结果后择优。
3. **绑定内容、证明隔离、授予权限是不同证据。** 回执至多支持被正确打开的字节不晚于约定界已存在，并让事后改字节可被检测。正式 32 与开发候选是否零交集，仍由获授权的私下核验者按同一身份/种号规范、数量与完整性对照，回执绑定两份实际清单和方法；摘要名单间没有重复摘要，不能证明底层号段无交集。也应核真实启动时实际读取的名单/构建/协议指纹与预承诺一致。在当前 A 候选下，封存不准用号、不替签 R3；新 E3 父范围有效签收后才裁 E4 使用资格，再锁实际清单、另批 R4。历史结果或晚开具的回执不能证明事前冻结，不倒签。

### 仅纸面的边界复算

给付同一阶段唯一有效值、独立回执先于启动、真实使用值匹配三项分别留结果；批准另列。遇到多个不同有效摘要、时间区间重叠、失去独立见证或启动使用了另一摘要，保持未决或报告错配。下列数字与字符为合成例，不是实际种号，不生成真实承诺，没有联系人或外部服务调用。

~~~python
def decide(receipts, earliest_start, runtime_digest, scoped_approval=False):
    # 回执范围和签名仅作已核的前提；这里只模拟时间与唯一性。
    vals = {value for value, _, _, _ in receipts}
    if len(vals) != 1:
        return "UNRESOLVED_UNIQUE"
    value = next(iter(vals))
    if not any(independent and hi < earliest_start
               for _, _, hi, independent in receipts):
        return "UNRESOLVED_TIME"
    if runtime_digest != value:
        return "MISMATCH_RUNTIME"
    return "ANCHOR_AND_APPROVAL_PRESENT" if scoped_approval else "PREBOUND_NOT_APPROVED"

one = [('toy-a', 9, 10, True)]
same = one + [('toy-a', 10, 11, True)]
two = one + [('toy-b', 10, 11, True)]
assert "".join(("1","23")) == "".join(("12","3"))
assert decide(one, 12, 'toy-a') == "PREBOUND_NOT_APPROVED"
assert decide(same, 12, 'toy-a', True) == "ANCHOR_AND_APPROVAL_PRESENT"
assert decide(two, 12, 'toy-a') == "UNRESOLVED_UNIQUE"
assert decide([('toy-a', 11, 12, True)], 12, 'toy-a') == "UNRESOLVED_TIME"
assert decide([('toy-a', 9, 10, False)], 12, 'toy-a') == "UNRESOLVED_TIME"
assert decide(one, 12, 'toy-b') == "MISMATCH_RUNTIME"
print(decide(one,12,'toy-a'), decide(two,12,'toy-a'),
      decide(one,10,'toy-a'), decide(one,12,'toy-b'))
~~~

## 三篇旧文献的映射边界复核

- [Green、Karvounarakis、Tannen，PODS 会议刊排全文](https://web.cs.ucdavis.edu/~green/papers/pods07.pdf#page=1)，**A**；§3–4 是正查询上的来源多项式，可把共同基事件、共同变换和有据的替代派生分开。两个账重读同根仍只是一份来源，撤共享来源后尚有形式推导也不证明实测为真、统计独立或零交集。缺记录不能由正查询零输出签真零。正向来源链给签证输送什么字段有参考价值，未覆盖时间锚或权限本身。
- [TraceLink 作者页正式刊排](https://fhackett.com/files/oopsla25-tracelink.pdf)，**A**；§7 检偏序相容及一步侧路，用于找反例；合法解释不能顶替原生顺序记录。绑定真实启动所读取的候选摘要，有助连接来源与运行，却仍须完整接受/拒绝提议日志与独立参考核核验，不能回补失去的旧 E4 逐事件流。
- [Avin–Shpitser–Pearl，IJCAI 官方全文](https://ijcai.org/proceedings/2005/0100.pdf)，**A**；定理 4–5 关乎给定因果图与干预分布能否识别跨世界路径效应。不泄露种号或先锁名单可压缩事后选择，不能识别只形成路径；即便时序与原生真用账都核好了，天然路径仍可能需额外耦合。只设计，不启动任何受控对比。
