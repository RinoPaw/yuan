# WATCH-1601｜撤除顺序改变短时补产，未改变固定窗恢复
跑前 [8c837dc](https://github.com/RinoPaw/yuan/commit/8c837dcc243c1919eb5538d2dad85da2a29f53c6)；归档原方程与初态照用。两档无种子确定性 RK4。

| 第一次删除→第二次删除 | 间隔 δ | 删后来自间隔内再生的代表性自由催化物 | 固定 1200 窗内回到活态 | 窗尾八项最大浓度 |
|---|---:|---|---|---:|
| STU 族→SU 族 | 0.1 | STU 0.08197313 | 未恢复 | 8.34874e-13 |
| SU 族→STU 族 | 0.1 | SU 0.0003688518 | 未恢复 | 6.07126e-16 |
| STU 族→SU 族 | 10/3 | STU 0.8390507 | 未恢复 | 2.29050e-8 |
| SU 族→STU 族 | 10/3 | SU 0.03811699 | 未恢复 | 8.29051e-13 |
| 单删 STU 族（阳性） | — | — | 首次在 t=917 进 1% 的八项带，后续维持 | 45.8270 |
| 同时删两族（阴性） | 0 | 无 | 未恢复，仅 ST 指数衰减 | 6.45552e-156 |

步长复核：删后和终点的逐项最大差 1.11101e-6；完成时刻差 0；两档全步骤最大材料残差 9.77707e-12；最小态 0。同时删组与解析路径最大差 3.54650e-12。两条主臂的分阶段删除物料不同（附逐三元素账），故不能据此估计等剂量纯顺序效应；短时相对量方向与解析一致，不能把不同分子或短时瞬态当成功恢复。**依跑前规则淘汰这两种删除顺序的恢复区分设计：不扫 δ、不延窗。** 工程正参照支持已建反应网络的单损伤恢复，未证明双损伤恢复，更不回答自然起源。未修改物理、未使用 32 正式种子、不含 LDB 外推。

下一步转到不同撤除轴：在同一公开工程参照中比较保持活态时的「撤初始库存」和「撤持续供给」能否有不同的可计算物料上界。仅先算化学计量上界，不再试催化物删除顺序；若没有与初态无关的可区分预算，不启动实现或运行。

## 无依赖复算

用 Node.js 运行下列摘录，唯一输入为已归档 `summary.json` 的 `steady_03`。返回两档的窗口终态、删除账、最大守恒误差及采样时刻。提交前核对 HEAD 8c837dc。

```js
function run(init){
const N=[[-1,0,1,-1,0,0,1,0,0,1,0],[1,-1,0,0,0,0,0,0,-1,0,0],[0,1,-1,0,0,0,0,0,0,0,0],[0,0,1,0,-1,0,0,0,0,0,-1],[0,0,0,0,1,-1,0,0,0,0,0],[0,0,0,0,0,1,-1,0,0,0,0],[0,0,0,0,-1,0,1,-1,0,1,0],[0,0,0,0,0,0,0,0,1,-1,0]];
const M=[[1,2,2,1,2,2,1,2],[1,1,2,1,1,1,0,1],[1,1,1,0,1,2,1,2]];
const X=[[1,0,0,-1,0,0,0,-1,0,0,-1],[0,1,0,-1,0,0,0,0,0,0,-1],[0,0,0,-1,0,1,0,-1,1,0,0]];
const A=[0,1,2,7],B=[4,5,6,7], d=.3;
const dot=(u,v)=>u.reduce((s,x,i)=>s+x*v[i],0);
for(let i=0;i<3;i++)for(let j=0;j<11;j++)if(M[i].reduce((s,x,k)=>s+x*N[k][j],0)!==X[i][j])throw Error("wrong ledger");
function rhs(y){let [a,b,c,z,e,f,g,h]=y;let v=[40*a-10*b,20*b-10*c,2*c-a*z,d*a,z*g-e,e-f,.1*(f-a*g),d*g,.1*b-.05*h,.05*(h-a*g),d*z];return [...N,...X].map(row=>dot(row,v));}
function plus(a,b,s){return a.map((v,i)=>v+s*b[i]);}
function rk4(y,h){const a=rhs(y),b=rhs(plus(y,a,h/2)),c=rhs(plus(y,b,h/2)),d=rhs(plus(y,c,h));return y.map((v,i)=>v+h/6*(a[i]+2*b[i]+2*c[i]+d[i]));}
function go(first,delta,second,dt){
 let y=[...init,0,0,0],rem=[0,0,0],deletions=[],err=0,min=Infinity,negdev=0;
 const env=M.map(m=>dot(m,init));
 function check(){min=Math.min(min,...y.slice(0,8)); for(let i=0;i<3;i++)err=Math.max(err,Math.abs(dot(M[i],y)+rem[i]-env[i]-y[8+i]));}
 function cut(mask){let z=y.map((a,i)=>mask.includes(i)?a:0); let added=M.map(r=>dot(r,z));rem=plus(rem,added,1);deletions.push(added);for(let i of mask)y[i]=0;check();}
 function step(T){const n=Math.ceil(T/dt),h=T/n;for(let i=0;i<n;i++){y=rk4(y,h);check();}}
 function dist(){return Math.max(...init.map((x,i)=>Math.abs(y[i]/x-1)));}
 cut(first);step(delta);if(second.length)cut(second);const kept=y.slice(0,8);
 let streak=0,firstHit=null;for(let t=0;t<=1200;t++){if(t)step(1);if(first.length===7)negdev=Math.max(negdev,Math.abs(y[3]-init[3]*Math.exp(-.3*t)),...y.slice(0,8).filter((_,k)=>k!==3).map(Math.abs));streak=dist()<.01?streak+1:0;if(streak===10&&firstHit===null)firstHit=t-9;}
 return {kept,deletions,firstHit,final:y.slice(0,8),d:dist(),max:Math.max(...y.slice(0,8).map(Math.abs)),err,min,negdev};
}
let out={};for(let h of [.01,.005]){let rows={};for(let δ of [.1,10/3])for(let [first,second,name] of [[A,B,"AB"],[B,A,"BA"]])rows[name+δ]=go(first,δ,second,h);rows.positive=go(A,0,[],h);rows.negative=go([...new Set([...A,...B])],0,[],h);out[h]=rows;} return out;
}
const x=[5.98694413737717,23.260973689205787,45.9127373771676,14.320055904088425,35.241719408184395,33.44563616697124,2.5864286352976538,31.003375566625646];
console.log(JSON.stringify(run(x)));
```
