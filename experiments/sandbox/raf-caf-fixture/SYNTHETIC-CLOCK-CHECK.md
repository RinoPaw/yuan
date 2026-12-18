# S2 合成轨迹时钟验收：通过

按 [预先登记的读出契约](SPATIAL-CLOCK-CONTRACT.md) 做离线验收。固定合成数据输入；无种子、无物理状态或反应核、无空间运行。A–G 七条轨迹，A 有两个片段；E 没有合格片段；G 是 RUN_FAIL，单列，绝不记作正常删失。G 从本玩具曲线排除只为检验失败标记；真实运行需另审失败偏倚，不能静默删轨。

独立的时钟输入 r=1、3。第二臂把每个时刻除三；观察时间从各片段进入开始。精度舍入只用于这组有理时刻合成数据，不能据此规定真实数据的并列阈值。预期：标定前时刻不同；标定后事件表和曲线重合；同时退出和行政删失共用时点处理前的风险集；歧义首终点留独立质量。逐行核守恒 FX+FY+FU+S=1。按风险集与事件分数读出，无参数拟合。

| 校准时间 | 时点前风险集 | X 首回 | Y 先失 | 不分先后 | 行政删失 | FX | FY | FU | S |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2 | 6 | 1 | 1 | 1 | 1 | 1/6 | 1/6 | 1/6 | 1/2 |
| 3 | 2 | 0 | 1 | 0 | 0 | 1/6 | 5/12 | 1/6 | 1/4 |
| 4 | 1 | 1 | 0 | 0 | 0 | 5/12 | 5/12 | 1/6 | 0 |

实算：校准前快钟事件时刻为 2/3、1、4/3；校准后与基准逐行同值；风险集、质量守恒及运行失败/零片段账通过。此处没有估计量置信区间，不把片段当独立重复。空间试验仍卡在获批内核与浴、可证与动力学无关的原生参考转换及机会预算。双通道只保留纸面验算，不开分支。旧 S1/S2 不重开。

## 复算

在 ECMAScript 环境运行下段。返回的 equal、correct、mass 应为 true；fail、zeroEpisodes 均为 1。

```js
console.log((() => {
const episodes=[
 ["A",2,4,"X"],["A",5,8,"Y"],["B",1,3,"Y"],["C",1,3,"C"],
 ["D",2,6,"X"],["F",1,3,"U"],["G",1,3,"FAIL"]
]; // E has no eligible episode; 7 trajectories total (A–G).
function curves(records,r){
 const rows=records.filter(x=>x[3]!=="FAIL").map(([id,s,e,k])=>({id,u:Math.round((e-s)*r*1e12)/1e12,k}));
 let n=rows.length,S=1,F={X:0,Y:0,U:0};
 return [...new Set(rows.map(o=>o.u))].sort((a,b)=>a-b).map(u=>{
  const counts={X:0,Y:0,U:0,C:0};
  rows.filter(o=>o.u===u).forEach(o=>counts[o.k]++);
  const d=counts.X+counts.Y+counts.U, before=n;
  for(const k of ["X","Y","U"]) F[k]+=S*counts[k]/n;
  S*=1-d/n;
  n-=d+counts.C;
  return {u,risk:before,...counts,FX:F.X,FY:F.Y,FU:F.U,S};
 });
}
const shifted=episodes.map(([id,s,e,k])=>[id,s/3,e/3,k]);
const baseline=curves(episodes,1), calibrated=curves(shifted,3), wrong=curves(shifted,1);
const near=(a,b)=>Math.abs(a-b)<1e-12;
const equal=JSON.stringify(baseline)===JSON.stringify(calibrated);
const correct=baseline.map(x=>x.risk).join(",")==="6,2,1" &&
 near(baseline[0].FX,1/6)&&near(baseline[0].FY,1/6)&&near(baseline[0].FU,1/6)&&near(baseline[0].S,1/2)&&
 near(baseline[2].FX,5/12)&&near(baseline[2].FY,5/12)&&near(baseline[2].FU,1/6)&&near(baseline[2].S,0);
const mass=baseline.every(x=>near(x.FX+x.FY+x.FU+x.S,1));
return {baseline,wrongTimes:wrong.map(x=>x.u),equal,correct,mass,fail:episodes.filter(x=>x[3]==="FAIL").length,zeroEpisodes:7-new Set(episodes.map(x=>x[0])).size};
})());
```
