# 3→2：后继接手的合成事件验收（1241）

基于 [#20 的读写端点](README.md#第一步实验性撤掉尚在场的创始-e0-实例) 与 [旧档筛查](S3-STOP-AND-RECOVERY-AUDIT.md)。不运行模拟器、不重跑旧档。本次只测试读出能不能区别周转与接手；合成 ID 和事件都不是原生证据。

## 输入契约

已锁定同一轨迹、完整初始集合（seed 只允许出现在输入前缀）、观察窗覆盖创始表达器撤除、后续事件按原生顺序且声明连续。每条实收事件带当时的实例读写角色与产物 ID，外援分列，拒绝不算读/写。这个小夹具假定产物立即释放、无融合/复合态中的实例迁移；真实适配器需要从原生绑定、出生、释放、退场和检查点证明这些前提（若不成立先扩展日志契约，不能补猜）。明确缺票、ID 断链或死亡实例仍被读取为 UNKNOWN。完整合法记录但观察窗口未达指定端点为 NOT_OBSERVED；两者不可合并。只锁一个充分的识别见证，其他生理路径未被排除，不当成所有接手的充要条件。

WITNESS：创始 E 已全部退场；一个内生表达器读 G 产出新 C；实际由这只 C 复制出 G'；一个内生表达器随后明确读 G'。只看到同类型 C 有读印、G' 数量增加，或票被拒，不通过。七个预定案例的离线实算：

|案例|判定|
|---|---|
|native|WITNESS|
|external E|NOT_OBSERVED|
|founder C copies|NOT_OBSERVED|
|copied G never read|NOT_OBSERVED|
|rejected only|NOT_OBSERVED|
|missing birth|UNKNOWN|
|actor removed|UNKNOWN|

四个阴性完整案例的种类库存均无法单靠最后一个状态区分（拒绝臂可少一个新生 E，前三个阴性与正例末态种类数相同）。本轮不判真实 Stringmol 是否具有该路径，更不判自发涌现。下一步仅核发布版或可信作者原件是否可提供该契约的绑定/出生/读写/退出字段与原运行环境；缺失继续停。S3 已停纸面，S2/双通道审批状态不变。

## 复核修正 · #20

原七例的判定保持不变。下方历史脚本把缺失的 ID 当作可相等的键。例如将 C1 的出生和执行两处都改成 `null`，或把 G1 的出生和读取两处都改成空串，它仍返回 WITNESS。移除 E0 后再插入 `["seed","E9","E"]` 也会误报，因为旧脚本没有检查初态前缀。三例均应为 UNKNOWN。

后续合成检查用 [assess](synthetic-handoff.mjs) 与[回归用例](synthetic-handoff.test.mjs)。在仓库根目录执行 `node --test experiments/sandbox/reverse-3to2/synthetic-handoff.test.mjs`。只检查上表的单轨迹格式，类型限 E/C/G，ID 用无首尾空白的非空字符串，退场后不可复用。拒绝记录为 `["reject", actorId, inputId]`，不产生读写。出现见证后仍校验到记录末尾。

日志是否漏掉整行、是否混入另一轨迹、初态是否齐全，都需要[导出端证据](EXPORT-GATE-AND-ORIGIN-BOUND.md)。合成检查只能核对给出的事件，无法代替这些证据，也不证明没有更早的外援。

## 原七例复算（历史版本，仅供复核）

```js
console.log((() => {
const base=[
 ["seed","E0","E"],["seed","C0","C"],["seed","G0","G"],
 ["express","E0","G0","E1","E"],["remove","E0"],
 ["express","E1","G0","C1","C"],["copy","C1","G0","G1","G"],
 ["express","E1","G1","E2","E"]
];
function assess(records){
 const live=new Map(),ids=new Set(),founders=new Set(),expr=[],copies=[];
 let removedAt=-1;
 function put(id,kind,source){if(ids.has(id))throw Error("instance reused");ids.add(id);live.set(id,{kind,source});}
 for(let i=0;i<records.length;i++){
  const row=records[i];if(row===null) return "UNKNOWN";
  const [op,a,b,c,d]=row;
  if(op==="seed"||op==="feed"){put(a,b,op);if(op==="seed"&&b==="E")founders.add(a);}
  else if(op==="remove"){if(!live.delete(a))return "UNKNOWN";if(founders.size&&[...founders].every(f=>!live.has(f))&&removedAt<0)removedAt=i;}
  else if(op==="express"||op==="copy"){
   const actor=live.get(a);if(!actor||live.get(b)?.kind!=="G"||actor.kind!==(op==="express"?"E":"C"))return "UNKNOWN";
   if(op==="copy"?d!=="G":!["E","C"].includes(d))return "UNKNOWN";
   put(c,d,op);
   (op==="express"?expr:copies).push({a,b,c,d,i,actorSource:actor.source});
  }else if(op!=="reject")return "UNKNOWN";
 }
 return removedAt>=0 && expr.some(e=>e.i>removedAt&&e.d==="C"&&e.actorSource==="express"&&copies.some(c=>c.i>e.i&&c.a===e.c&&expr.some(n=>n.i>c.i&&n.b===c.c&&n.actorSource==="express")))?"WITNESS":"NOT_OBSERVED";
}
const swap=(i,row)=>base.map((x,j)=>j===i?row:x);
const samples=[
 ["native",base,"WITNESS"],["external E",swap(3,["feed","E1","E"]),"NOT_OBSERVED"],
 ["founder C copies",swap(6,["copy","C0","G0","G1","G"]),"NOT_OBSERVED"],
 ["copied G never read",swap(7,["express","E1","G0","E2","E"]),"NOT_OBSERVED"],
 ["rejected only",swap(7,["reject","E1","G1"]),"NOT_OBSERVED"],
 ["missing birth",swap(3,null),"UNKNOWN"],
 ["actor removed",[...base.slice(0,5),["remove","E1"],...base.slice(5)],"UNKNOWN"]
];
return samples.map(([label,rows,expected])=>{let got;try{got=assess(rows)}catch{got="UNKNOWN"};if(got!==expected)throw Error(label);return [label,got]});
})());
```
