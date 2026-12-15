# M4 统一物理审查 II：显式占位竞争与拓扑依赖的反应可达性
2026-12-15。理论候选与局部组合恒等式核查，未采用新基质、未执行候选动力学、未改变 V3.2 或 R0。正式32冻结。依据 [机制精读 I](MECHANISM_READING_01.md)、[V3.2 完整序列](../../../experiments/r0/v32_predecessor_sequence/RESULTS.md)、[旧动态拓扑](../driven-topology-20261211/REPORT.md)、[互惠维持可辨识性](../m4-reciprocal-maintenance-identifiability-20261212/REPORT.md) 及 RESEARCH_HISTORY_20261213.md 的历史证据。此前明确拒绝的操作不重试。单代理自审，不是独立复核。

## 1. 先排除共同门控的无效自由度
设局部材料 P/A 有两个可逆路径，非耗能及耗能。若相同结构因素 g(x,y)=g(y,x)>0 同时乘在两条路径的正逆速率上，则合并速率比不受 g 影响。更一般，若两路径在给定结构下具有相同的通道相对权重，合并激活速率比可写为 exp(-DeltaH) times a topology-independent constant. 在图变化保持激活总数、且图变化自身满足同一能量的可逆性时，该粗粒化模型可存在有效 Gibbs 能量偏置，故燃料周转并不证明结构非平衡维护。与 2026-12-11 旧报告的解析反例一致，不是新发现。结构需要对不同反应机会产生可区分的影响；即使出现粗粒化非零循环亲和势，也不直接证明功能、净生产、结构连续性或闭合。

## 2. 候选：同质端口图的占位竞争
最小可讨论的物理假设（尚待确认）：材料节点有3个等价但显式编号的端口，P/A两种状态；材料间无向键各占一个端口；两端口不得重复使用。反应资源 F/W 是单端口配体，另一种显式介质 S 可以在同一节点的两个不同端口上结合（双齿占位），其反应后仍为 S。S 是抽象的催化/介质粒子，不声称真实水分子符合双齿规则。每个配体属于一次实际占位，非观测标签。端口竞争是候选几何假设，不从 Schnitter 实验直接推导。所有同类节点、配体、端口共享生成规则；不存在指定目标关系或功能类别。

考虑有限带标签材料槽，槽可空或为P/A，原型为充分混合图，无空间距离或运输性质。材料间绑定/解离仅改变一对空闲端口上的键，P/P、P/A、A/A均允许；不人为取消被动成键。单齿配体可结合/解离任意单个空闲端口；双齿S可结合/解离同一材料两个空闲端口。已绑定S催化 P<->A 且不消耗S，已绑定F驱动 P+F<->A+W（配体位置不变）。孤立P（无材料键及配体）可与储库通过空槽可逆交换，供给/流出有物质与化学势账本；A须先经允许路径转回P才可通过该通道交换，这也是候选限制而非已采用规律。身份标签随实际插入/退出变化，仅观察器可读。F/W/S 的结合/脱离可与各自均匀储库交换，保留通道特定物质数；在更完整封闭版本中须保留显式游离库存。本原型不描述膜、空间扩散、资源输运或真实几何屏蔽。充分混合碰撞配对的计数与体积标定仍需冻结。

候选无量纲能量可写 H=epsilon_A*N_A-J0*B-J1*B_AA+sum_l epsilon_l*N_l(bound)，其中 B 是材料键数，B_AA 是活化-活化键数，每条物理键/配体计一次。F/W 绑定能相同、配体绑定能不依赖P/A是以下解析极限的假设。基元事件 k_e=kappa_e exp(min(0,w_e-DeltaH))，正逆相同 kappa，逆事件还原同一端口、粒子种类、物质数及储库变化。w_e 为化学势乘输入物质数（输入为正），直接内部 F->W 转化不再另计储库功。封闭系统对应资源内部交换；储库条件使 F->W 循环有净功。若后续采样离散提议，正逆提议差必须进入 LDB。不得把同一物理匹配重复计数；以带编号端口及无序材料对/无序双齿端口对定义事件。材料库存与配体物质守恒按每个通道显式核验（F与W具有相同载体计量，P与A同材料计量）；H 是候选自由能，不宣称真实化学量标定。

## 3. 局部组合学：共同阻碍与差异占位
固定材料图与节点激活状态，f=3-degree 为未被材料键占用的端口数（0..3）。仅作为快配体平衡极限，忽略激活转化及材料键变化；储库权重 z_F,z_W,s>0 已吸收相应结合能和化学势，令 u=1+z_F+z_W。没有双齿配体时每空闲端口独立三态：空/F/W；因f<=3，最多一个双齿S，选任意两个端口，其余仍可空/F/W。
Z_f=u^f+C(f,2)*s*u^(f-2)，f<2时第二项为0。
期望配体数 m_F=z_F*partial(log Z_f)/partial z_F，m_W=z_W*partial(log Z_f)/partial z_W，m_S=s*partial(log Z_f)/partial s。
若S也是单齿，则 Z_f=(u+s)^f，m_S:m_F:m_W=s:z_F:z_W 与 f 无关，共同门控反例成立。双齿时，m_S/m_F 在f=1为0，在f=2为s/(2*z_F*u)，在f=3为s*u/(z_F*(u^2+s))。高s时f=3相对f=2的比例未必增加，不预设拓扑与可及性单调关系。f=0时两路径均阻断；材料键的解离仍合法，不设置吸收冻结状态。

假设激活正逆同一局部能量差，F/W等绑定能，S不改变身份，配体对P/A无能量偏好，两类反应基本尝试率相等；快配体平衡下两激活路径的合并正逆比
R_f=exp(-DeltaH)*(m_S+m_F)/(m_S+m_W)。
R_f在f=1的额外倍数为z_F/z_W，f=2且s>0、z_F>z_W时更小。若其余条件成立，材料键在快极限的边际正逆率满足由原能量及端口配分函数构成的有效势；沿 P(f=1)->A(f=1)->A(f=2)->P(f=2)->P(f=1) 的环路，保守能量项和配体配分函数项抵消，剩下 log[(m_S+m_F)/(m_S+m_W)]_f1 minus corresponding value_f2，非零。要求这四个构型与对应键变化均合法，另一端点状态固定，资源平衡条件相同。z_F=z_W时亲和势消失。这个条件性的粗粒化例子只证明显式占位可以产生区别于共同门控的通道分配，不能把该环路直接当作完整图模型的通量或驱动组织证据。快配体假设须通过显式模型验证而非硬设极小倍率；全模型的时间尺度、稳态、真实接替率未知。

## 4. 组合恒等式核查（无动力学）
对 f=0..3、整数 z_F,z_W=1..3、s=1..4 固定笛卡尔积，逐项枚举端口占位，比较 Z 及三种配体数的未归一化一阶矩与上述闭式，精确整数等式要求零差异。144组、576项全部通过。以下z_F=3,z_W=1,s=2仅为组合计算示例，非拟合或拟议生产参数。f=0:Z1,三矩0；f=1:Z5,F3,W1,S0；f=2:Z27,F30,W10,S2；f=3:Z155,F243,W81,S30。额外比值f1=3,f2=8/3,f3=91/37；四态环例亲和势 log(9/8)=.11778303565638346。无随机数、动力学或独立样本。可复算：
```js
let cases=0,checks=0;
for(let F=1;F<=3;F++)for(let W=1;W<=3;W++)for(let S=1;S<=4;S++)for(let f=0;f<=3;f++){
 let u=1+F+W,Z=0,nF=0,nW=0,nS=0;
 const pairs=[[]];for(let i=0;i<f;i++)for(let j=i+1;j<f;j++)pairs.push([i,j]);
 for(const p of pairs){
  const rest=Array.from({length:f},(_,i)=>i).filter(i=>!p.includes(i));
  for(let k=0;k<3**rest.length;k++){
   let n=k,a=0,b=0;for(const _ of rest){const d=n%3;n=Math.floor(n/3);a+=d===1;b+=d===2}
   const wt=(p.length?S:1)*F**a*W**b;
   Z+=wt;nF+=wt*a;nW+=wt*b;nS+=wt*(p.length?1:0);
  }
 }
 let c=f*(f-1)/2;
 let z0=u**f+(f>=2?c*S*u**(f-2):0),sf=f>=2?c*S*u**(f-2):0,
 base=f>0?f*u**(f-1):0,extra=f>=3?c*S*(f-2)*u**(f-3):0;
 for(const [a,b] of [[Z,z0],[nF,F*(base+extra)],[nW,W*(base+extra)],[nS,sf]]){if(a!==b)throw Error("mismatch");checks++}
 cases++;
}
console.log(cases,checks);
```

## 5. 下一轮筛选与否决条件（未冻结实验协议）
- 首先比较显式单齿S对照和双齿S、相同H的EQ以及共同门控的有效平衡模型；在指定状态/投影与干预上检验差异，不能把人为外设S尺寸差当作已验证生命机制。
- 在有限状态候选上分辨F/W/S占位竞争、完整反向事件、局部生产/损失和储库循环。先问新机制在显式占位时间尺度下是否仍有不同通道可及性，而非先假设配体极快。比较速率、资源库存、实际工作及吞吐，不因观察结果事后调参。
- 逐一跟踪材料身份和键、结构与功能的寿命。保护也可能造成所有反应阻塞或无法更替；即使形成非零循环亲和势，若只有普通团聚/滞留、保护与生成无功能依赖、完整材料更新时功能丢失，则不推进A1候选。与历史同度图反例及被动慢弛豫比较。
- 当前图变化仅改变端口匹配及连接，快速极限仍可能退化为度依赖速率。新意是显式资源竞争与可观测的占位因果中介，不宣称比V3.2已经具有更强C表达能力。进一步可变能量模式、不同图反应片段、结构读写和生成路径需另审。没有预置读出器/慢记忆标签；B与C仍需独立的内部功能干预与同因果历史联合证据。
- 尚无冻结的有限状态规模、能量、各通道基本速率、储库化学势、观察窗口或验收阈值。先完成候选审查和反例对照设计，提交具体物理参数与协议待负责人批准，不能直接写入原生内核或启动新候选动力学。

## 文献与证据边界
继承本目录精读I的#299、300、301、302、303、304、309及已知历史反例；本次新公开检索（fast，2026-12-15）三个相邻方向：
- rule based modeling biochemical reactions thermodynamic consistency energy patterns Kappa graph rewriting binding site competition stochastic
- nonequilibrium chemical reaction networks kinetic asymmetry competitive binding fuel waste catalyst microscopic reversibility local detailed balance
- phase separation reaction diffusion chemical reactions accessibility protection hydrolysis condensates fuel driven self assembly turnover

检索片段支持的关联：[Kappa platform](https://pmc.ncbi.nlm.nih.gov/articles/PMC6022607/)（带端口的agent/site graph及CTMC建模）；[Non-equilibrium Steady States in Catalysis, Molecular Motors, and Supramolecular Materials](https://doi.org/10.1021/jacs.2c12665)（非平衡耦合与动力学不对称性）；[Chemical reactions regulated by phase-separated condensates](https://doi.org/10.1103/PhysRevResearch.6.043092)（相分离耦合反应扩散改变速率/产率）；[Molecular Ratchets and Kinetic Asymmetry](https://doi.org/10.1002/ange.202400495)（局部详细平衡与通道选择）。均为本次初步检索片段，未查其完整正文，不新建获取队列或声称已完成权威目录去重。双齿端口原型和组合公式为本轮推导，不是这些论文给出的实验模型。
