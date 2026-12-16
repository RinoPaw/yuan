# P2 分期冻结｜48 槽、已知号段与实际封存的核验

2026-12-16 · 原档 [e19abc7](../p2_precommit_and_receipt_20261216/FREEZE.md) · **P2 HOLD。父入口未裁，R1–R4 无执行回执。** 只读原来已有的开发号记录和符号夹具，不生成、分配、预留任何新号，不读或运行正式 32，不启动 E3/E4、G1/G2，也不采纳新的治理规则。

## 1. 已能核验：旧规则的 48 槽结构唯一

[工程 §2](../engineering_v01/PROTOCOL.md#L7-L8) 的模型 m=0/1/2、浴 b=0/1，格序 a=2m+b，每格 k=0…7。候选旧公式记作 s=s₀+8a+k。若两槽同 s，则 8(a−a′)=k′−k，而右侧只在 [−7,7]，故 a=a′、k=k′；由 a 的奇偶还能唯一还原 m,b。旧 [RUN_MANIFEST 的 L8 列](../RUN_MANIFEST.json) 实有 48 个不同的已存整数，首尾和逐行差位吻合：六格各 8 条，原开发区间 2026121625–2026121672。与旧父 L2 24 条、E3 6 个配对号、[CAL v0.4](../calibration_v04/RUN_MANIFEST.json) 的 24 个存档条目，以及父 §10 明列排除的旧开发号，核对交集均为零。

这证实**在所核权威文字/清单中 48 个都是历史 E4 开发角色**；不是 48 个新号。旧 [工程调度](../native_engineering_20261216/run_native_engineering.sh#L14-L18) 的 (a,k) 定序和整数算术一致；旧 [v2 输出指纹](../native_engineering_20261216/v2/RAW_OUTPUT_SHA256SUMS) 恰有 48 个对应的 E4 physical 路径，[v2 补记](../native_engineering_20261216/v2/REVIEW_ADDENDUM.md) 明述此前按同工程计划重跑。它们只是旧使用记录，不能当新批许可、独立样本或 E4 全接受流。

**正式 32 的证据边界。** 当前取证不运行、不改号。父清单只声明正式号 `untouched`，规范和研究地图只声明冻结；本轮所核记录未见可验证的 32 成员原件或对候选集合的零交集回执。开发角色的文字与已知三批互斥，不能代替对受保护集合的实际比对，也不能代替历史 raw、私有清单及其他未覆盖档案的碰撞核查。封存审查只需有权限的持有人提交受保护清单身份/覆盖范围、候选摘要与零交集的独立核验结果；不必公开正式号。若没有这份核验，写“已核开发角色、正式号隔离未证”，不得写“32 号逐项排除通过”。

## 2. 程序与输入逐项审：公式确定，实际载荷尚未封

|查项|e19abc7 及旧件能证明|尚无何种实际原件|
|---|---|---|
|**唯一实际候选 S**|固定旧 48 槽映射有唯一整数关系；e19abc7 的 `S` 是 48 个 `T…` 符号夹具。|只有可行旧映射及候选建议。未见新父批选定的真实载荷字节、可核的唯一摘要、见证时间或候选编号；不能用夹具散列代替实际 S。若不用旧号，未见同等明确的新生成器及唯一输出。|
|**生成与读取范围**|旧 shell 的 E4 选号核心只对 a,k 作加法和乘法，不读 E3 指标。程序输出路径按 a,k 构造；并发完成顺序不等于映射顺序。|未见新父批生成程序/依赖及全部可读输入字节的封存，也未见禁止读取活清单、时钟、环境变量、回执或日志的独立证据。旧运行脚本与 e19abc7 的符号测试都不是新生产规约的实现。|
|**载荷固定字段**|已从 §2 读到模型/浴次序、OFF、空态、每链 100 万及 5,000 步检查点；第一波每格 k=0 是候选设计。旧 runner 的 arm 区间断言只验某个号能用于该格。|未见新批的协议/修订、实读模型表、源码/构建/RNG/库、初态、读出版本、命令、阶段预算与 48 槽、去重/次序、拒绝时不递补一起绑定。逐次允许区间不能保证八槽各出现一次，重复一槽且缺另一槽仍可满足每次区间条件。|
|**独立锚、用途与开发隔离**|旧原件和本次 Git blob 可回读；119/119 是旧字节核验，不是新资格。既有 v2 旧号重复只作工程回归。|未见父 A 的分期裁定、第一条新提议/结果前的独立锚、拟用旧号的适用性/冻结32隔离/全域查重原件，或新父范围 E3 回执。实际后置授权和新 (S) 摘要未形成；不推断其他渠道。|

**主要挑错。** 旧脚本在内部 E3 比较和回放之后直接进入 E4 编排；其 `E3_REFERENCE_PASS`、启动开关及 runner 的区间检查，都没有验证新父范围门级签收、后置号段裁定或独立 R4，不能代新入口。e19abc7 `bind` 只演示符号载荷：批准和冲突都是 Python 真值，`"false"` 仍为真、缺扫描若传 `None` 则为假；真实入口不能把这当明确批准或干净扫描。此外如果每次执行前从活目录重新计算 H，即使版本化的 `bind` 每次比较成功，也可能跟着换载荷；需要比较已独立锚定的那个实际摘要，不能在候选出现后自我确证。这些反例只检验证明范围，未测试生产入口。

## 3. 放行边界复核

在上轮 A 候选口径下，**同一个 S** 在两条合格 E3 后都不得改变；E3 回执、晚到扫描和授权只进放行壳，按同一已锚 S 继续或停。后者缺证、撞号、拒绝、未签父范围 E3、改构建或无 R4，停当前批，不递补、不换种、不挪到只批首波以外。事前锁定候选与后置的 Rino 号段批准是两件事：先封不保留、不准复用、不替冻结实际运行清单；新 E3 正式签收后才裁该候选号段，另核完整 E4 清单和 R4。未裁仍停父入口。

## 只读复算（已存清单，不造新号）

从 e19abc7 干净检出的 P2 目录执行下段；无生成器、无引擎、无 RNG、无私有原包。校验只读取已有号表和旧指纹，反例只用槽位及字面真值。

```python
import hashlib, json, re
from pathlib import Path

blobs = {
    "RUN_MANIFEST.json": "927b9c5d96f05fe2bc2c3bd85dbb57121a0b46de",
    "engineering_v01/PROTOCOL.md": "3780ade87ffdec396b73676391660dd919110e4f",
    "calibration_v04/RUN_MANIFEST.json": "4f761f9668652be71affe6aeabbc9358585cfeec",
    "native_engineering_20261216/run_native_engineering.sh":
        "1085999b43ce03a2f824a7c5445f7c4c487cb109",
    "native_engineering_20261216/v2/native_l8_run.cpp":
        "0a669fbdabbf27d5a4bb6fcef56916f1f3ebc8d1",
    "native_engineering_20261216/v2/RAW_OUTPUT_SHA256SUMS":
        "9bd3f5fd964598cc3f8c76e1fcdea1789b6d2715",
    "p2_precommit_and_receipt_20261216/FREEZE.md":
        "fe45ae087c4615b51c08b9e0171a5265d0527a2e",
}
def read(path):
    data=Path(path).read_bytes()
    assert hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()==blobs[path]
    return data.decode()
text={p:read(p) for p in blobs}
old=json.loads(text["RUN_MANIFEST.json"])
assert old["status"].startswith("pre-freeze") and old["frozen_formal_seeds"]=="untouched"
rows=old["seeds"]["L8"]
assert len(rows)==len(set(rows))==48 and rows[0]==2026121625 and rows[-1]==2026121672
slots=set()
for idx, already_recorded in enumerate(rows):
    a,k=divmod(idx,8)
    m,b=divmod(a,2)
    assert (m,b,k) not in slots and already_recorded-rows[0]==8*(2*m+b)+k
    slots.add((m,b,k))
assert len(slots)==48
cal=json.loads(text["calibration_v04/RUN_MANIFEST.json"])["seeds"]
assert len(cal)==24 and {x["seed"] for x in cal}.isdisjoint(rows)
assert len(old["seeds"]["L2_EQ"])==24 and set(old["seeds"]["L2_EQ"]).isdisjoint(rows)
assert len(old["seeds"]["observer_pairs"])==6 and set(old["seeds"]["observer_pairs"]).isdisjoint(rows)
assert all(not (138101<=x<=138108 or 138201<=x<=138208 or x==138299) for x in rows)
raw=text["native_engineering_20261216/v2/RAW_OUTPUT_SHA256SUMS"].splitlines()
e4=[re.fullmatch(r"[a-f0-9]{64}  e4/a([0-5])_([0-7])\.physical",s) for s in raw
    if "  e4/" in s]
assert len(e4)==48 and all(e4)
assert {(int(h[1])//2,int(h[1])%2,int(h[2])) for h in e4} == slots
# Membership tests within an arm do not enforce exact row coverage.
positions=[divmod(i,8) for i in range(48)]
positions[1]=positions[0]
assert all(0<=a<6 and 0<=k<8 for a,k in positions) and len(set(positions))==47
# A truthiness fixture is not authorization nor a scan result.
assert bool("false") and not bool(None)
print("48 old development slots, six blocks, known disjoint sets, matching old paths")
print("no production seal, no authoritative formal-32 set proof in these inputs")
```

范围结论：**旧映射的唯一性可复算；真实新载荷、完整读集、事前锚、正式号隔离和授权仍未齐。** 不将静态核对、原号历史用途或 119/119 写成批准、登记或门级通过。
