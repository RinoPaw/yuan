# 观察器污染｜逐帧、逐事件指标与部分识别

2026-12-16 · 基线 [edc61df 六帧夹具](../g2_adversarial_g3_spec_20261216/OBSERVER.md) · **仅离线合成复核，P2 HOLD，不改物理、不启 G1/G2、不碰正式种子。** [Sayama §3.5、脚注](https://bingdev.binghamton.edu/sayama/papers/ALIFE5-4-343.pdf#page=10) 证实方框观察器可把死壳计活、把一体两框计成两个体；[Distill 实验 2–3](https://distill.pub/2020/growing-ca/#experiment-3) 的修复终点是形态。两篇不提供阿原的误报率或个体真值。

## 1. 帧级：净差之外，两类错必须分数

固定母窗、帧序、空间域、物理对象粒度和完整性。令 Sₜ 为报告的框数，Lₜ 为独立已证的目标对象数；这里的“活”只指夹具给定状态或事前声明的物理状态，并非见到形态就定义活。以可信物理溯源连框到对象，同一活对象只给一个 TP；多出来的框算 DUP。令 Dₜ 为确证已终止的壳框，Xₜ 为其他已确证假框，Kₜ 为重复框，Mₜ 为真实活对象未检出数。各假框类别互斥，只有真实活对象的额外框计 K；完整已核时：

    FPₜ = Dₜ + Kₜ + Xₜ,   FNₜ = Mₜ
    eₜ = Sₜ−Lₜ = FPₜ−FNₜ
    Gₜ = FPₜ+FNₜ = |eₜ| + 2 min(FPₜ,FNₜ).

逐帧留 `母窗/帧号｜S/L/TP｜死壳D/重复K/其他假框X｜FN｜未判定及原因`。汇总同时给净差 Σe、总数的帧级绝对误差 Σ|e|、逐对象总错 ΣG 和抵消对数 Σmin(FP,FN)，附分母：精确率 ΣTP/ΣS，召回率 ΣTP/ΣL，分母零记 NA。存在未知标签时另报已核覆盖，不把已核子集的精确率代成全量精确率。前两项即使都是 0，仍可有大量对象级错。多个帧属于同一母窗，不当作独立样本。

|六帧同一真实账（L合计12）|S合计|死壳 D／双框 K／漏检 FN|Σe，ΣG，抵消对数|精确率／召回率|
|---|---:|---|---|---|
|无伪影|12|0／0／0|0，0，0|1／1|
|死壳 D|15|3／0／0|+3，3，0|4/5／1|
|双框 K|14|0／2／0|+2，2，0|6/7／1|
|D+K|17|3／2／0|+5，5，0|12/17／1|
|死壳＋真体漏检|12|3／0／3|0，6，3|3/4／3/4|

最后一行不只总数对，**逐帧 Sₜ=Lₜ**；帧 2–4 每次是一真漏一假活。D+K 的 +5/12≈41.7% 只指这个夹具的个体·帧净偏差，不泛化为误报率、显著性或真实阿原结果。

## 2. 事件级：先锁物理匹配和时间，再报污染

分别建**出生**与**晚来实际使用**两张事件表。一笔出生用真实原生接受票与该次转变的物理实例去重；一次用途须独立从更晚的原生接受读到被用物理角色，才与同一产物锚连接。一个母窗的载体复活段数、载体数、新材料和使用事件各有键，不能借“匹配成功”互换。观察器报出的候选与真实原生事件一对一匹配：同种类别、同一实例/票和事前冻结的时钟精度；只看同址、同帧、存活继续、端点相等不能自证匹配。真实连续追溯若只够说“是那一件”却不能说“在这帧出生”，分别报告定位延迟与出生事件错误，不后验放宽容差。

- **出生计数审计。** 六帧真值是一笔帧 2 原生出生。在提前冻结的同帧事件口径，干净或单死壳首次框读数都是 TP=1；双框在帧 3 多报一次，成为 TP=1、FP=1、FN=0。死壳＋漏检只在帧 5 首见 N：总数仍 1，**TP=0，FP=FN=1**；若另审实例最终被看见，记延迟 3 帧，不把延迟修饰成按时命中。
- **用途计数审计。** 真值一笔更晚的物理使用。双框使“下帧仍在就算用”的替代规则输出 2，而原生用仍 1。夹具知道第二框无出生且无后续物理实收，可判伪用途；第一框虽持续，也**必须独立匹配**真实使用，而不是凭持续自动记 TP。若末帧才首次检测，下一帧缺失，代理用途留 UNKNOWN。这档的真值记录按物理票而非视觉持续。
- **对照。** 同形态双框的正控可有第二真实出生及实际用途；不能一律去重视觉上的第二个。形态留存/迁入不能填原生产，真用断轨不能填 0；惰性/随机对照无共同物理终点标 NA_STRUCTURAL，不进零样本。只在完整的族和时标下分报 TP/FP/FN 与事件时间差，不把纠正后的原生出生/用途数写成 G2 成立。

## 3. 可校正、只能给界、必须停判

|证据|可报结果|不能从这里推出|
|---|---|---|
|**完整独立的真值和原生匹配**|定点校正 `T=S−FP+FN`，保留 D/K、迟报/漏报等错误账。夹具 D+K：17−5=12；D+漏：12−3+3=12，二者校正总数相同而事件身份错误不同。|只对已核窗/与其定义相符的端点；不是用平均“去掉几个假框”替未核逐票链。|
|**总真值数量已核，关联有歧义**|已证配对是强制边，其余只放有物理依据的候选边；在合法的一对一匹配上取 TP 的最小/最大值，转成 FP=S−TP、FN=L−TP。例 S=L=2，第一框锁定 A，第二框可能是 B、A 的重复、或无对应；TP∈[1,2]，FP/FN 同为 [0,1]，总错∈[0,2]。|最大匹配存在不证明那是实际配对；最低/最高须受同一完整轨迹约束，不能把同一材料跨两个时点分配给不同身体。只用逐帧候选图可给外包，不保证所有极端可实现。|
|**总真值数量也未核，但有封闭的未知上限**|S 已知，确证假框 f、确证漏检 m、其余至多 u_F 个假框与 u_M 个漏检，则真值保守在 `[max(0,S−f−u_F+m), S−f+m+u_M]`。例 S=12、f=2、m=1、u_F=2、u_M=3，得 [9,14]。|区间非点估计，两极未必能同取；u_M 不能只由画面数量猜。若无经证的遗漏上限，就不报有限的校正上界。|
|**只有形态、关键账断档或不可比**|可留“看见多少框”、已独立核查的原生下界或真独立子窗；其余 UNKNOWN/NA。|总数相等、两个脚本共用坏映射或截窗下置信区间含零，均不能证实无污染或机制失败。关联歧义横跨预定判据则停，不选有利匹配。|

**以后若只审样本：** 可在预先定义的母窗簇内按已知正入审概率 πᵢ 抽独立复核，有限目标批的总数校正候选为 `ΣSᵢ + Σ已审(FNᵢ−FPᵢ)/πᵢ`；每窗纳入前已确定，且审中的真值完备时，设计期望为真总数。分层/相关性按母窗留在不确定性里，不把帧当独立；只挑肉眼最像缺件的窗口、π 不明、审中仍未知或终点不可比，不能套这个点校正。**合成静态例**：把无/D/K/D+K 当四个符号母窗，观测合计 58、真值 48；穷举等概率审 2 窗的六种可能，π=1/2，校正得 52、54、48、48、42、44，均值 48。单次结果可以偏离，未抽实际样本，不能据此给真实污染率或错误概率。

## 静态复算（固定符号表，无动力学）

```python
from fractions import Fraction as F
from itertools import combinations

def obs(dead=False, double=False, missing=False):
    frames=[]
    for t in range(6):
        live={"h", "d" if t<2 else "n"}
        detections={"H":"h"}
        if t<2 or dead and 2<=t<=4: detections["D"]="d"
        if t>=2 and not (missing and t<=4): detections["N"]="n"
        if double and 3<=t<=4: detections["L"]="h"
        freq={p:list(detections.values()).count(p) for p in live}
        cold=sum(p not in live for p in detections.values())
        dup=sum(max(0,k-1) for k in freq.values())
        fn=sum(k==0 for k in freq.values())
        s,l=len(detections),len(live)
        assert s-l==cold+dup-fn
        frames.append((s,l,cold,dup,fn,s-l,min(cold+dup,fn),set(detections)))
    seen=set(frames[0][-1])
    events=set()
    for t,row in enumerate(frames[1:],1):
        for k in row[-1]-seen:
            events.add((t,k))
        seen|=row[-1]
    tp=len(events & {(2,"N")})
    return frames,(tp,len(events)-tp,1-tp)

cases=[obs(),obs(dead=True),obs(double=True),obs(True,True),obs(True,False,True)]
assert [sum(row[5] for row in fr) for fr,e in cases]==[0,3,2,5,0]
assert [sum(row[2]+row[3]+row[4] for row in fr) for fr,e in cases]==[0,3,2,5,6]
assert [e for fr,e in cases]==[(1,0,0),(1,0,0),(1,1,0),(1,1,0),(0,1,1)]
fr,e=cases[-1]
assert all(row[5]==0 for row in fr) and sum(row[6] for row in fr)==3
tp_frame=sum(row[1]-row[4] for row in fr)
assert F(tp_frame,sum(row[0] for row in fr))==F(3,4)
assert F(tp_frame,sum(row[1] for row in fr))==F(3,4)
S,f,m,uF,uM=12,2,1,2,3
assert (max(0,S-f-uF+m),S-f+m+uM)==(9,14)
pairs=[(2-tp,2-tp) for tp in (1,2)]  # one proven link, one optional
assert pairs==[(1,1),(0,0)]
batch=sum(row[0] for fr,_ in cases[:4] for row in fr)
corr=[sum(row[4]-row[2]-row[3] for row in fr) for fr,e in cases[:4]]
ests=[batch+2*sum(corr[i] for i in sel) for sel in combinations(range(4),2)]
assert batch==58 and ests==[52,54,48,48,42,44] and F(sum(ests),len(ests))==48
print("frame cancellation, timely-event mismatch, partial bounds, sample-design toy: OK")
```
