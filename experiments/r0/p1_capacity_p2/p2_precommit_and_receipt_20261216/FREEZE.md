# P2 分期冻结｜防看 E3 结果选 E4

2026-12-16 · 基线 [bd2598a](../p2_parent_intake_20261216/FATHER.md) · **P2 HOLD；此稿只供 Rino 裁 A 入口，不生效。** 父 [§§10、13](../PROTOCOL.md#L1499-L1691) 原要求完整开发号清单先冻；[1317](../p2_minimal_close_20261216/RULES.md) 又要求新 E3 签收后才裁 E4 号段。分期可以分开「固定选择」和「批准使用」，不能分开「执行」和「事前锁定选择」。未裁仍停父入口，不预裁 E4，不动正式 32，不启 G1/G2。

## 1. 父框架最少锁到哪一级

父入口冻结时封存下列语义字段，最晚在**本批任何新动力学第一票之前**，且不能先见新 E3 结果；旧 E3/E4 已见的结果仍是历史，不称盲法或新独立样本。

|必须事前锁|封到的粒度|段后可以补什么|
|---|---|---|
|父验收用途与顺序|指定一份父协议/有效修订的完整摘要，A/A2/A3、EQ/DRIVE、L2/L3/L8 的原规则/门槛；父序 1→1B→全 P2-2→新 E3→新 E4→5→§12。固定预算、必做格位、失败/缺件停法、独审回执条件，阶段分开。|填写已实际发生的签收对象、时间、有效批准和工件哈希；不能以此改门序或把工程回执升格为父回执。|
|E4 **唯一候选载荷** S|绑定 Q 的拟用事件核、构建/RNG 与读出契约、初态、OFF、全链长度及报告范围；六格对应 a=2m+b、每格 k=0…7、各 100 万的 48 槽顺序明确。每一槽都有唯一的候选号来源与映射，含与历史号的关系；没有结果决定能切换的多个候选。首波固定每格 k=0，余 k=1…7。|复核本批实际构建等于新 E3 签收的构建；填清单头的签收/授权 SHA 及本次新号裁定。新构建或实际载荷不匹配时停，不拿新程序现挑号。|
|选择机制和证据|首选直接封 S 的精确字节与 canonical 格式；若保留生成程序，锁定程序/解释器/依赖摘要、全部输入字节、排序和去重规则、无多解的消歧规则及**唯一输出 S 的摘要**。输入必须来自封存快照，不含 E3 指标、回执、UTC、运行日志、活仓 `HEAD`、环境变量或实时可用号。独立事前锚连同签收/权限校验原件保留。|新 E3 输出或晚到的用于冲突检查的材料只进入**放行壳**，不进入载荷计算。回执 SHA 可以成为证据链父指针，不能成为种子盐。|
|批准与止损|E3 先单批 R3，随后独审并明确授权人签父范围的新 E3；只有在此之后才请 Rino 裁 S 的 E4 号段/用途。R4 另签并冻结完整子清单后才排程。首波 720 万含 E3 为止损点，不是通过；只有事前已批全量、首波核验齐才续余 42 条。|Rino 可拒绝或只准预定首波诊断。拒绝、资格不明、号冲突、缺档、未预批全量、审计不符时停相应门，不另挑段、延长、补抽或把首波事后转正。|

**做得到的单一映射（候选，非发号）。** 若将[工程 v0.1 §2](../engineering_v01/PROTOCOL.md#L7-L8) 的老 E4 排列作为唯一待裁载荷，a=2m+b 后每格第 k 条按旧原式 2026121625+8a+k。事前由独立审阅者见证其**候选**字节、历史用途及顺序未改，仅作为将来看过父门新 E3 签收后可选择“准或不准”的一个对象。封存不保留号段、不批准复用、不成为有效开发种子清单。若计划采用新号，须在任何此次 E3 结果出现前另定唯一的前瞻算法/快照；不把“原号失败则现场找新号”写成同一方案。晚扫描出冲突时按上游规则否决，不能跳到下一可用号。

**校验建议。** 执行前分别核 `S_sha`、`gate_envelope_sha` 和父框架锚。授权、清单、回执中引用的 S_sha 必须相同；两份合格 E3 的门回执可不同，但导出的 S_sha 必须相同。先验锚应有独立可查的时间/因果凭证，如 R3 前的审查回执引用摘要且入口拒绝未锚定的计划；单靠事后新算 SHA、Git 作者或文件时间不能证明先验。程序封存还需确保只读声明的内容寻址输入；若不能证无外部读取，宁可封存最终载荷并核实物字节，也不把有哈希的程序当成不自适应证明。

## 2. 反例：相同生成器不等于相同段

|两条 E3 都能合格时|坏选择会改变什么|应怎样拦|
|---|---|---|
|接受键峰值、数量等指标互异。即便两套 E4 号都在一份事前列表里，程序写「峰值高选第一套，否则选第二套」。|两个合规 E3 得到不同的号段。候选列表固定仍无法防自适应。|只允许一个 S。E3 可以使本轮停，但不能改变 S。|
|未显示读取 E3 日志，但调用 `first_unused(latest_registry)`、在线接口的“latest”、`now()` 或构建环境变量。E3 后登记表新添了一笔，原第一候选号被略过。|代码 SHA 不变，输出改了；外部服务也可曾通过读日志间接携带结果。|用于生成的扫描底稿先封。后续新扫描只做「继续同一 S／停」；禁将活状态用于选择。新冲突不自动递补。|
|用父框架 SHA 与 **E3 回执 SHA** 拼接生成 E4 候选号，公式看似纯函数。|回执包含运行完成状态、原包、签收 UTC 等，故选段成为事后变量。|回执 SHA 只在放行壳和证据链；S 的纯输入只来自先验封存快照。|
|原号被拒，只换个 batch ID 用另一个段；或首波观察到结果较好再把仅首波授权扩成全量。|拒绝分支变相横跳，或看一部分后再挑到足量；固定第一个封存哈希不能约束此后换件。|本批停并保留失败/拒绝及已见数据。未来真要改，只经新的前瞻提案、明确披露旧见证与不合并、不补旧批，不以本条自动授权。|

**极小静态检查。** 下例只有符号片段，不生成实际种子、运行器或回执；`eligible` 等为测试替身。不同合格 E3 的壳不同，载荷必须相同；冲突或拒绝不能输出备选。

```python
from hashlib import sha256
import json

def digest(o):
    return sha256(json.dumps(o, sort_keys=True, separators=(",", ":")).encode()).hexdigest()

S = tuple((a, k, f"T{8*a+k:02d}") for a in range(6) for k in range(8))
assert len(S) == len({x[2] for x in S}) == 48
H = digest(S)
e3_a = {"passed":True, "peak":12, "receipt":"receipt-A", "scope":"parent"}
e3_b = {"passed":True, "peak":15, "receipt":"receipt-B", "scope":"parent"}

assert ("A" if e3_a["peak"]>13 else "B") != ("A" if e3_b["peak"]>13 else "B")
def moving_registry(used):
    return next(k for k in ("A","B") if k not in used)
assert moving_registry(set()) != moving_registry({"A"})
assert digest(e3_a["receipt"]) != digest(e3_b["receipt"])

def bind(e3, proposed, eligible, fresh_conflict, R4):
    if not (e3["passed"] and e3["scope"]=="parent" and eligible and R4):
        return "HOLD"
    if fresh_conflict or digest(proposed) != H:
        return "HOLD"
    return {"payload": H, "prerequisite": e3["receipt"]}
accepted_a, accepted_b = (bind(v,S,True,False,True) for v in (e3_a,e3_b))
assert accepted_a["payload"]==accepted_b["payload"]==H
assert accepted_a["prerequisite"]!=accepted_b["prerequisite"]
assert bind(e3_a,S,False,False,True)=="HOLD"
assert bind(e3_a,S,True,True,True)=="HOLD"
assert bind(e3_a,S,True,False,False)=="HOLD"
assert bind(e3_a,S[::-1],True,False,True)=="HOLD"
assert bind({**e3_a,"scope":"engineering"},S,True,False,True)=="HOLD"
print("fixed 48-slot payload, receipt wrapper, conflict/refusal/no-ticket stop: OK")
```

## 3. A 入口最小可签原文（未签）

> 仅对 `[父批 ID、协议/修订 SHA]` 批准前瞻分期冻结以落实父 §§10、13。父批第一条新动力学提议及新 E3 结果暴露前，先交独立可核的父框架锚、唯一候选 E4 载荷及其映射、全部可读输入和生成规则、固定顺序/预算/失败门的摘要。阶段子清单在本段执行前完整冻结；后补的回执和外部冲突扫描只用于验放行或停审，不得改载荷。E4 号段资格须等本批父范围的新 E3 正式签收后，另裁该唯一对象，另签 R4 才能执行。拒绝、缺档、碰撞、构建变化或不能证明封存在先，本批停，禁换下一候选或补签旧事。此条只批准 A 的分期冻结办法，不直接冻结未填清单，不预裁 E4，不代任何门级签收或 B–D/R1–R4 批准。

**未定字段**：Rino 确切决定与 UTC、新父批与有效协议版本、唯一候选载荷和实读输入、独立事前锚及留存人、签收授权、号段裁定、各自的前置/R 票。现阶段未封成可执行清单。若不批分期或以上隔离无法落地，保持父入口 HOLD；旧 FAIL/PASS-COND 和所有阴性不动。
