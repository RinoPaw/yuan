# LEO-20261220-2141｜预算可控，双版本判别失败

源基线 e6d4d4853a3e4739b55616d1e8c89b1da3535198。三线独立。既有档案、底层物理及 32 正式种子不动。不开正式功能恢复或互维持批。

## A｜外生固定写入 vs 实时轨迹轭式

先定：H_functional 要真切断损失、假切断稳定且两相反功能均成立；H_boring 预测真切断、等量打散或共同终态仍可恢复，或真假同损。正式批须先通过实写预算、真盲和双版本 planted 三门并获 C 预算口径确认，保留 ≥13/16 对、恢复/真切断各 ≥8/32、假切断差 ≤2/32。任何门不过不启动，不换默认、扩窗或筛轨迹补救。
- 候选一：两段各 16 个外生预排的互异空槽，每次从 null 写入合法二值记录，固定地址和时钟。选作最小 planted 夹具；无空操作或只变标签计数。
- 候选二：以实时臂实际受理的时刻与地址来驱动冻结臂，虽可配数却携带受理信息，冻结臂可从时序／选址读出。否决；完全外生且与两臂无关的日程才有资格，仍须证明真写。

预算门：人工诊断每臂均两段 16+16 次有效改值。真盲门：仅读取器覆盖测试，将假想新版本访问器的返回值 0/1 换置，切断臂完整日志和状态相同，因为该读取器没被调用；独立末端探针不回馈。未改写真实见证，未证明对任意共享状态的非干涉，最小 sham 为实时同路径，未实现同机制独立假屏蔽或验收期切断，**完整真盲未过验**。
判别门：顺序实时／恢复期切断／假切断。人工正例原样 32／32／32、翻转 32／0／32，负例两版本均 32／32／32。固定的默认执行值 0 本身就能完成原样，真切断零损失，低于 8/32，**不通过**。不能把无输出当成有效执行写补齐预算，也不能拿人工预置线索与硬编码重建程序冒充系统自发重建。此为最小确定性诊断，非新开发批。正式双版本及 13/16、8/32、2/32 未测，不记为零。当前构造族按停线条件收口，留待重比方向；不对所有固定写入设计宣称不可能。

复演代码与输出：
```js
// Minimal planted diagnostic, not the full three-gate instrument.
function f(m,kind,arm,poison){
 const slots=Array(32).fill(null),log=[];
 for(let t=0;t<32;t++){
  const v=t<16?"old":kind==="positive"&&arm!=="cut"?"epoch1":"old";
  const x=t<16?m:v==="epoch1"?(poison??slots[t%16]):kind==="positive"?0:m;
  if(slots[t]!==null||![0,1].includes(x))throw Error("not an actual semantic write");
  slots[t]=x;log.push([t,t,v,x]);
 }
 let score=0;
 for(let q=0;q<32;q++)score+=(((q&1)^slots[16+(q>>1)])===((q&1)^m));
 return {slots,log,score};
}
const rows=[];
for(const m of [0,1])for(const k of ["positive","negative"]){
 const traces=["live","cut","sham"].map(arm=>f(m,k,arm));
 if(JSON.stringify(f(m,k,"cut",0))!==JSON.stringify(f(m,k,"cut",1)))throw Error("accessor overlay leaked");
 rows.push([m,k,traces.map(x=>x.score),traces.map(x=>x.log.length)]);
}
console.log(JSON.stringify(rows));
```
```text
[[0,"positive",[32,32,32],[32,32,32]],[0,"negative",[32,32,32],[32,32,32]],[1,"positive",[32,0,32],[32,32,32]],[1,"negative",[32,32,32],[32,32,32]]]
```

## B｜2017 Stringmol 只读裁决：替代补充，非同一实例修复

先定：H_reciprocal_candidate 必须同时有现成返回路径、具名真切断、匹配假切断和同一结构的补回救援；若只能定位替代出生或任一落点缺失，按 H_replacement_only 不立项。只读 [2017 原论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC5454285/)与版本 0.2.3.3，固定 `ed5dffcc59a655142e35c8d4684ee3d4a5b227d4`。

| 要件 | 一手落点与裁决 |
| --- | --- |
| 返回路径 | 论文 §3.2.2、§3.2.4、图 3/4：C×G 产新 G，E×G 产新 E/C/载荷。能力是具名表达／复制事件；原结构是执行这些操作的有 ID 的 C/E/G 实例。§5 的角色接替不能当作维修旧实例。 |
| 真切断 | [百分号解释及调度](https://github.com/franticspider/stringmol/blob/ed5dffcc59a655142e35c8d4684ee3d4a5b227d4/src/stringPM.cpp#L2111-L2153)、[cleave 出生](https://github.com/franticspider/stringmol/blob/ed5dffcc59a655142e35c8d4684ee3d4a5b227d4/src/stringPM.cpp#L1864-L1916)能定位新实例出生。禁用指令同时影响母串和执行状态；没有同一实例维修专用途径可切。 |
| 假切断 | 论文 §3.2.2／图 1 的 E×C 无产物反应很快停止，未证等时序、耗能与占用，不能充当匹配 sham。 |
| 救援 | [make_ag 分配新 idx](https://github.com/franticspider/stringmol/blob/ed5dffcc59a655142e35c8d4684ee3d4a5b227d4/src/stringPM.cpp#L1009-L1026)，[衰变释放实例](https://github.com/franticspider/stringmol/blob/ed5dffcc59a655142e35c8d4684ee3d4a5b227d4/src/stringPM.cpp#L1230-L1252)；同序列补回仍是新 ID。[HEAL THE PARENT](https://github.com/franticspider/stringmol/blob/ed5dffcc59a655142e35c8d4684ee3d4a5b227d4/src/stringPM.cpp#L1911-L1924)只截去临时产物尾部、重算长度，对不上新产物回读修复。 |

候选门未过，不发布可开跑预登记。若以后出现能追踪同一 ID 的已有回读维修边，才重新审假切断和同 ID 救援。作者仓库 README 描述深程重启与出生来源日志限制；未验原始补档可下载，未编译、安装或执行。3→2 创始退场后继接手继续暂停，未改名重跑。

## C｜因果口径裁决，A 不准继续

先定：H_strict 要证实事前等真实写入且信息隔离；H_relaxed 只有在识别假设明确且反例不误判时可用于相同归因。PR #28 总序列 157609+123599+22044+1452=304704；共同双写、额外写入、合计净色差 −132、+1188、+1056，同乘 4/(7×24×304704) 得 −11、+99、+88 除以 1066464。共同双写只是事后分项。

| 口径 | 假设、击穿反例与裁决 |
| --- | --- |
| 等实际写入 | 关心事前控制实际语义写入的效应；相同次数不保证相同机制。两臂各一次，但只有一臂在验收前写，足以造差。可选外生预排地址/时点与内容遮蔽，须真盲、等量打散与终态反例。 |
| 等提议 | 可描述等机会下整套策略的总效应；它包括多写的贡献，#28 固定两提议仍总差正而双写分项负。不能用于本轮同预算功能归因。 |
| 配对轭式 | 日程须独立于干预、轨迹、内容与受理，否则实时臂可把隐藏位编码成早写/晚写，即使冻结不读取值也泄漏。只准外生盲轭且验证事前实际写入。拒绝 A 候选二。 |
| 事后协变量 | 写次数是处理后的量，不能当普通混杂。独立公平位 T、U，令 W=T XOR U、Y=U：总效应 0，固定 W=0/1 却分别得到 +1／−1 的假效应；本任务淘汰。 |

等实际写入不是所有问题唯一口径，它会扣掉通过多写起效的总效应路径。A 候选一的外生固定实写可估计条件受控效应，但没有过真盲全验与双版本正对照，因此不准正式开跑。保留失败档；不因口径原则可用而放宽仪器门。
