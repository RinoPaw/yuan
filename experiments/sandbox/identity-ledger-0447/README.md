# 0447 · 同票身份旁账（合成规格，未接原生运行器）

**交付边界。** 这是两个独立输出：旧 16 项计数票；以同一票键关联的身份旁账。计数生产器只消费人工编排的输入和受理结果，先封存字节，再交观察器读取其副本。没有真实世界、真实票、真实随机源或活体实验。参见 [逐字锁源与 0417 字段表](SOURCE-LOCK.md)。

## 审批需要定的三条规则

1. **秩绑定。** 每族本地／浴各有编号固定的座位；材料 ID 随材料换座，不随座位换名。在票前状态内按「活性座在前，同类按座号升序」建立秩映射。目标用 `a`，交换对端用 `idx`，另一族旁观者用 `c`，复用本票已有抽样。内反应中的 `idx` 选 F/W，不赋模板身份。未受理只写同票空动作。预定座位分配是观察约定；无法用它还原匿名旧票。
2. **局部连续性。** 激活产生新的**本地连续活性段**，不造载体。逆转使该段终止；外送同样终止该本地段，并与浴中对端交换两份既有材料。回流按浴秩取原材料，不造 ID，不计内部生产；对浴内活性的连续性未作观测假设，所以一律记 `UNKNOWN`，不复活已终止的本地段。回流者仍可作为真实受理事件的旁观者：报已知材料、不可归活性段。下一次独立的本地逆转再激活才有新的已知段。燃料／非模板不发身份。若需宣称浴内段连续，须另定观察范围。
3. **输出与截尾。** 只保存实收物料变化与退出；无论受理、非法、拒绝、空票或触界，每个已发旧票都附一条旁账。触界票照常进物料，不在触界前机会门内；旁账不得重算截尾、更改顺序、受理或 RNG。旁账缺失只令身份结论未知。身份反作用于受理、另抽一次随机数、改旧票字节、真实运行均须 Rino 另批。

|字段|类型|来源，事件|取值方式（均不调用 RNG）与权限|
|---|---|---|---|
|ticket_key|[int,str,int]|既有 pair,arm,tick；所有票|照抄本票|
|action|枚举|既有 k,sign,verdict；所有票|依已定结局分类；含 fuel_exchange、各类空动作|
|material|str/null|新增固定材料登记，实收模板事件|内反应取本地 a；交换记录实际过界的活性载体|
|active_spell|str/UNKNOWN/null|新增：本地激活或初始编号；受影响模板|由族、票键派生（例内单窗简写）；从前态引用或新建；不可归写 UNKNOWN|
|origin|枚举/null|新增本地段登记；受影响模板|initial／window_activation／external_return；指活性来源，不作材料亲子关系|
|reader_material, reader_spell|str/UNKNOWN/null|新增前态映射；实收正／逆内部反应|同票 c 绑定另一族活性载体；保留空与 UNKNOWN 的区别|
|product|[str,str]/null|实收正反应新活性段|沿用相同 material，只记录被激活者与段；回流为 null|
|exit|对象/null|反应方向、地域和已定 cut|reverse→inactive_local；export→bath 并记是否触界|
|exchange_peer|str/null|交换另一端已有载体|本地、浴按既选 a、idx 一并换座；不丢去向|
|cut, before_first_crossing|枚举或空、bool|原生 end；所有票|后者只表时间位置，不是“合格实收”；机会资格仍按原账|

所有 ID 在真实接口中须以 (run,pair,arm) 命名空间隔离；此处所有样例是不同的虚构运行。测试两种初始座位分配，沿用**相同**秩绑定规则；两个 Y 都激活后同一秩可选出不同的 Y。去旁账后的票字节与调用序全同。该反例证明观察工具可以区分两条给定合成历史；不推断旧票的真实归属，不证明涌现或 3→2。

## 拟接线文本（未应用）

```diff
# kernel.py L148–151：初态；独立登记，不传 rng，初始化失败仅令旁账不可用
+ observer = maybe_observer(pair=i, arm=name, counts=start, predeclared_seats=layout)
# L153–160：保留五次既有抽样。仅在受理结局已定后、身份状态仍为前态时绑定
  t,d,v=transition(s,k,a,idx,c,sel,arm)
  hit=cut(t)
+ if observer: binding = observer.bind_prestate(s,k,a,idx,c,d,v)
# L166–173：票行、序列化、摘要、输出、写回、break 顺序都不动；旧票输出后旁写
  if trace: print(raw.decode())
+ if observer: observer.write_side_only(i,name,tick,binding,t,hit,end)
  s=t
  if end: break
```

原生接线预计约 5–15 行；映射、生命周期及输出为数十至百行量级，未计时。本件未改 kernel、未运行原生运行器，只作规格。生产系统还须定义旁账写入失败／中断为 INCOMPLETE，不阻塞物理且不补猜身份；大浴映射体积、原生字节和调用序等价性未实测。外送终止本地段是与 0139 兼容的选择；不把 UNKNOWN 链算作见证。

## 复核

```sh
python3 -I -B identity_ledger_0447.py
python3 -B -m unittest -v test_identity_ledger_0447.py
```

脚本的 SHA 是**人工合成票字节** SHA。旧档仅引用 0431 已核结果，未解包／重算：16,384 票、16 完整窗、触界 0、0/8 过门、模板回流 0；互促 632/582、28/24、445/392；弱环 632/582、26/15、436/398；旧档 SHA-256 `4b8addffb8f9ff905e84ec2dd77848ff0d12b2f9f8e6b9c61f0986c2bd1c3e1b`。无新模型票、无种子，原生接线未获批。
