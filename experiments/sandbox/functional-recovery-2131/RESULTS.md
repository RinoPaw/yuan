# LEO-20261220-2131 A｜可执行性否决，未启动正式实验

锁定 main d9fe28928f1c83401177223c1342f22d182a4b06 的 [预登记草案](../functional-recovery-2121/PREREG-DRAFT.md)及 [既有规则表](../compartment-inference/direction.py)。H_functional 预测实时恢复、真切断损失、假切断近似不变；H_boring 预测真切断可复现恢复、假切断同损或共同终态／等量打散复制恢复。在看功能结果以前先执行硬门：同一受损快照、同输入与时钟下，事前构造两段各 16 次实际改值；不能构造则淘汰该构造，不运行。被拒或状态无变化的提议计一次尝试、零实际写入；两个干预窗口分报，不事后拆账配平。

## 事前硬门：否决

给每槽状态赋秩 r(3)=2、r(2)=1、r(0)=r(1)=0。独立穷举四模式 × 四目标色 × 四见证色：每次实际改值总秩严格下降；读取实时或冻结只改变见证的颜色，不能增加任何目标秩。具体而言，原状态 0/1 不写、2 只落到 0/1、3 只落到 2 或 0/1。固定反例初态的上限：forward/reverse/neutral 为 11×1+1×2=13，speed 为 12；check.py 的单调填色初态同为 12。单段 16 都达不到，更不用说预登记的两段共 32。该上限限于档案中的原初态、原更新、无补槽；不声称一切放大或新初态都不可能。

最小副证（零基地址，c=0 或 1）：两臂均先提议 (target,witness)=(12,0)，把槽12从2写成c；再提议 (13,12)，实时臂把槽13从2写成c，冻结臂仍读到槽12窗初值2，不改值。同地址、同提议、同钟不保证实际写入相同，即使目标是不同的未写空槽。该序列保留为诊断反例，不从实验路径中筛掉。停写基线本来不属于等写入因果比较。

## 逐门状态与边界

预算门明确失败。本表只含颜色槽和局部转移，没有已实现的“地址和输入位→指定寄存器”任务接口；给读取直接贴 identity/NOT 标签会把评估目标写进解码器。两个功能版本、同受损快照的完整实验分叉、假切断和分窗口验收均因硬门未启动；完好 ≥28/32、受损 ≤16/32、恢复 ≥8/32、真切断损失 ≥8/32、假切断差 ≤2/32、两版本同时过门 ≥13/16 均未测（非 0/16）。逐对实验数据不存在；归档的是精确硬门证据。无开发或正式种子，无底层物理变更，无功能依赖、自维持或 P2/G1/A1 结论。

若另开构造，应明确实现操作输出接口，并事前证明同一接受规则支持每臂两段各 16 次实际改值；本批不扩窗、不换种、不把尝试计成写入。

## B｜判别器仪器校准（planted）

跑前锁定：16 组确定性配对，每组同测原样／翻转、每版本 32 条均衡探针；每臂 32 次实际改值。已知依赖新见证为正对照；只从旧源恢复、打散新见证仍由旧源恢复为两个负对照。沿用 13/16 联合门与 8/32、8/32、2/32 界线；发生任一类别误判或暴露原样执行泄漏，不将 A 解读作功能依赖。人工写入程序只校准仪器，不计涌现或运行 A。真实、恢复期真切断、假切断、验收期真切断依次如下：

| 夹具 | 两版本、每个重复的逐臂分数 | 双版本联合判正 |
|---|---|---|
| 已知新见证 | 32／0／32／0 | 16/16 |
| 只读旧源 | 32／32／32／32 | 0/16 |
| 打散新见证、只读旧源 | 32／32／32／32 | 0/16 |

每行适用于全部 16 个重复、两个版本；完好均 32/32，受损均 16/32，四臂均恰好实际写 32 次。以下为独立复演脚本，输出全部 96 行（16 调度 × 3 夹具 × 2 版本）。两组负对照没有被误判。脚本内人为产生见证与显式无输出编码只属于校准。

```js
// Planted instrument, deterministic replay of B's published fixture recipe.
const rows=[];
for(let k=0;k<16;k++) for(const mode of ["positive","old","shuffle-old"]) for(const m of [0,1]) {
 const scores=[]; const writes=[];
 for(const arm of ["live","recovery-cut","sham","terminal-cut"]){
  const EMPTY=-1, NO_OUTPUT=-2; const state=Array(33).fill(EMPTY), initial=state.slice();let n=0;
  const write=(i,v)=>{if(state[i]!==EMPTY||v===EMPTY)throw Error("not actual write"); state[i]=v;n++;};
  for(let i=0;i<16;i++)write(i,mode==="shuffle-old"?((i+k)&1):m);
  for(let i=0;i<16;i++){
   if(arm==="sham"&&initial[32]!==state[32])throw Error("sham target changed");
   const j=(i+k)%16;
   const v=mode!=="positive"?m:arm==="recovery-cut"?initial[j]:state[j];
   write(16+i,v===EMPTY?NO_OUTPUT:v);
  }
  if(n!==32)throw Error("budget");
  let s=0;
  for(let i=0;i<32;i++){
   const q=(i+k)&1; const j=16+(((i>>1)+k)%16);
   const w=mode==="positive"&&arm==="terminal-cut"?NO_OUTPUT:state[j];
   if((w===0||w===1)&&(q^w)===(q^m))s++;
  }
  scores.push(s);writes.push(n);
 }
 const [live,cut,sham,terminal]=scores;
 const adjudicated=live-16>=8&&live-cut>=8&&Math.abs(live-sham)<=2;
 if(adjudicated!==(mode==="positive"))throw Error("misclassified"); 
 rows.push({schedule:k,mode,inputVersion:m,intact:32,damaged:16,scores,writes,adjudicated});
}
console.log(JSON.stringify(rows,null,2));
```

静态审计：原表冻结仍查询当前目标 `first[t]` 决定是否改写，前序写入可经占位改变受理及写入账；读取路径、选择/时序与记录不能通过相同提议次数宣称配平。不得按当前占位动态补提议，或通过事后筛选补预算。原表没有版本化读日志、隔离测试探针或后续按成绩调度的实现；终点汇总本身只读、不反馈。A 在硬门停手，对其共享状态、计数、时序、选择、汇总与探针隔离均未作运行级无泄漏认证。B 只通过人工仪器门，不能挽救本构造。

## C｜第二问停在「输出→原结构维修」接口

竞争解释：能力输出若确实维持结构，选择性阻断返回通路应加快具名结构丢失，假切断正常，按原时址补回应救援；若真假同损、真切断不影响结构、或不能救援，则不支持该路径。结构保持与任务是否还能答出须分账。本轮只静态审计，不增反馈、无正式互维持运行。

- [PR #28 方向表](../compartment-inference/direction.py#L10-L45)：更新颜色和后续见证，得分在观察端，无已实现的任务输出寄存器、无输出→修复执行结构的通路。当前构造不可测第二问。
- [数字区室 1601](../digital-compartments-1601/screen.py#L47-L96)：更新槽位后计算直方图/TV，分裂补料由外部给；冻结见证可查见证→改写，不能查能力→维修。原判保留，不重跑。
- [C0 人工植入三元组协议](../../r0/c0_seeded_motif/PROTOCOL.md)及[验收边界](../../r0/c0_seeded_motif/EXECUTION.md)：候选能力是局地产生活性与跨类构造，结构是三类角色及其支持关系。须具名切断一个真实供给源、配等扰动假切断，观察原支持关系是否重新出现；类别计数或替代个体不证明修复同一载体。事件级验收历史未闭合，不绕过、不重跑。
- [2017 Stringmol 工程参照](../reverse-3to2/README.md#L5-L16)：文献给出 E 读 G 形成 E/C、C 复制 G，是最具体的现有角色级返回路径候选，尚非本仓原版复现。可先只读确认原版具名表达/复制日志，再考虑同合法状态阻断原生边、等扰动假切断、预锁磨损/供给与定位补回；分别记录同一实例是否修复、替代补充与后续能力。建议仅在 Rino 明批后先做原版事件能力验收，不重启暂停中的 3→2 撤除工作，不把角色级更新写成物理实例原位修复。

未动正式种子或底层物理，未开展 A 的正式批或 C 的互维持实验，不宣称自维持、不宣称 P2/G1/A1。
