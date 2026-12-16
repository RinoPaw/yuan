# 观察器相对性｜死壳、双计对合成轨迹的污染

2026-12-16 · 基线 [667627b 迁移假说](../g2_observer_classification_20261216/TRANSFER.md) · **只做离线有真值的夹具。** P2 HOLD，不改物理或 G2 冻结判据，不启 G1/G2，不用正式号。下列数字是指定夹具的错量，不是阿原或原论文的估计值。

## 从源域迁移什么

[Sayama §3.5、p.352 脚注](https://bingdev.binghamton.edu/sayama/papers/ALIFE5-4-343.pdf#page=10) 的方框观察器能把留下闭壳的死结构计活，也能把仍属同一体的闭臂计成第二体；这是作者已指出的**测量**误差。[Mordvintsev 等，Distill 实验 2–3](https://distill.pub/2020/growing-ca/#experiment-3) 的目标形态保持/修复也只认证其所用形态终点；其 alpha 规则参与动力学，本夹具不改它，也不移植学习或自复制机制。

**迁移假设。** 若只替换只读图形观察器，同一份接受事件账中的 P→A 与“同一实例更晚被独立物理过程实际使用”应不变；活体框数、几何出生和“看着还在”可以变。观察器改变就改变事件终点时，否决的是该读出隔离，不能判阿原机制。真实生产依赖另外要求共同合法前态、等形/等供给的比较，且排除留存、旧体搬入、降低退出或提前成事；纸面夹具只检验识别原理，不作这项因果实验。

## 固定六帧真值，再开关两种伪影

“活”是**夹具预设生命周期**，不是由有无短窗事件猜的。帧 0、1 有宿主 H、旧体 D；D 在帧 2 前确证终止，新件 N 由一笔本地接受 P→A 出生。独立票记在以后见证 N 的一次真实用途。H 全程在，N 保留到末帧；真实活体数逐帧 `2,2,2,2,2,2`，合计 12 个体·帧，真实 `(N_phys,U_anchor)=(1,1)`。帧可包含多票，实际出生与用途有分开的票号。读数只见框标签；夹具核对者另握标签指向哪个真实体。

- **D 死壳开关**：D 终止后，原框标签仍在帧 2、3、4，不产生新标签。故多计 3 个活体·帧、看起来晚消失 3 帧，首次出现法不额外报出生。
- **K 双框开关**：H 在帧 3、4 多出第二个可单独计数的框，仍来自同一 H。不增物理出生，几何首次出现却多一；若把下帧仍可见当用途，还另多一笔伪用途。
- **M 漏检负控**：令真 N 在帧 2、3、4 被形态观察器漏掉。与 D 死壳叠加，帧帧总数正好抵消，仍有 3 个假活计数和 3 个真实漏检。
- **真双体正控**：保留 K 的完全相同视觉框序列，但在符号物理账中第二框改据一笔真正的新 P→A 和晚来用途，真实 `(N,U)=(2,2)`；于是两框不必总判双计。

|同一物理账的只读开关|逐帧框数|净误差：个体·帧／每帧|几何首次出生（误差）|净增数当出生（误差）|
|---|---|---:|---:|---:|
|无伪影|2,2,2,2,2,2|0／0|1 (0)|0 (−1)|
|D|2,2,3,3,3,2|+3／+1/2|1 (0)|1 (0)|
|K|2,2,2,3,3,2|+2／+1/3|2 (+1)|1 (0)|
|D+K|2,2,3,4,4,2|+5／+5/6|2 (+1)|2 (+1)|
|D+M|2,2,2,2,2,2|0／0（3 假活＋3 漏检）|1 (0，晚报三帧)|0 (−1)|

“首次出生”数非首帧新框标签；“净增出生”是 Σ max(0,本帧框数−上帧框数)，一般连这个干净替换例也会漏真出生。D 或 K 单开时净增出生恰好 1，**并不证明时间或来源正确**；K 报在帧 3，真实出生在帧 2。D+K 的活体·帧净增为 5/12≈41.7%，形态首次出生相对真值多 1。用“新框后续一帧仍见”错充真用，D+K 报 2 对真 1；D+M 的新框直到末帧才可见，后续“仍见”未观测，绝不能填 0。若把同一账的无伪影当“参照”、D+K 当“目标”，两臂真实 N/U 差为 0，形态读出却可造出 +1 个新生差；真实双体正控反过来说明框序列全同也能遮住真正的 +1 出生及 +1 使用差。

一般审计各字段分别报：框超额 = 死壳框数 + 活体额外框数 − 未观测的活体数；要计算这些分项，须有独立的物理真值或成因账。真实阿原没有明示活体清单时，不能拿夹具标签填实测：用**预定局部原生事件**与独立晚来用途检验，来源断轨、时钟/账本缺档或未满随访均保留 UNKNOWN；可靠完整窗无目标事件才可记零。若真实物理对照只有等形迁入、只减退出/加速或目标区间内证据不支持预定幅度，按相应零模型/阴性报告；数据不齐不判阴性。即使夹具通过，仍未识别任一真实个体、未证明 G2 生成依赖或 G3 约束闭合。

## 可复算夹具（标准库，只有字面事件及观察表）

```python
from fractions import Fraction as F
T = range(6)
B0,U0=((21,"n"),),((35,"n"),)
B2,U2=B0+((31,"q"),),U0+((42,"q"),)
def accepted_counts(births, uses):
    # in this fixture the named stamps are already designated physically true
    return len(births), sum(any(q==p and u>b for u,q in uses) for b,p in births)
def get(dead=False, double=False, miss=False, genuine=False):
    assert not genuine or double
    alive, maps = [], []
    for t in T:
        live={"h","d" if t<2 else "n"}
        if genuine and 3<=t<=4:
            live.add("q")
        visible={"H":"h"}
        if t<2 or (dead and t<=4):
            visible["D"]="d"
        if t>=2 and not (miss and t<=4):
            visible["N"]="n"
        if double and 3<=t<=4:
            visible["L"]="q" if genuine else "h"
        alive.append(live)
        maps.append(visible)
    frames=[set(m) for m in maps]
    live_n=tuple(map(len,alive))
    box_n=tuple(map(len,frames))
    errors=[len(fr)-len(ls) for fr,ls in zip(frames,alive)]
    death=dup=missed=0
    for ls,m in zip(alive,maps):
        death+=sum(p not in ls for p in m.values())
        hits={p:list(m.values()).count(p) for p in ls}
        dup+=sum(max(0,c-1) for c in hits.values())
        missed+=sum(c==0 for c in hits.values())
    assert sum(errors)==death+dup-missed
    seen=set(frames[0])
    first=[]
    for t in range(1,len(frames)):
        first.extend((t,k) for k in sorted(frames[t]-seen))
        seen |= frames[t]
    gain=sum(max(0,y-x) for x,y in zip(box_n,box_n[1:]))
    pseudo=sum(t+1<len(frames) and k in frames[t+1] for t,k in first)
    censored=sum(t+1==len(frames) for t,k in first)
    return box_n, (death,dup,missed), sum(errors), first, gain, (pseudo,censored), frames

args=((0,0,0),(1,0,0),(0,1,0),(1,1,0),(1,0,1))
cases=[get(*opt) for opt in args]
assert [r[2] for r in cases]==[0,3,2,5,0]
assert [len(r[3]) for r in cases]==[1,1,2,2,1]
assert [r[4] for r in cases]==[0,1,1,2,0]
assert [r[5] for r in cases]==[(1,0),(1,0),(2,0),(2,0),(0,1)]
assert cases[-1][0]==cases[0][0] and cases[-1][1]==(3,0,3)
assert cases[-1][3]==[(5,"N")]
genuine=get(double=True,genuine=True)
assert genuine[-1]==cases[2][-1]     # identical detectable shapes
assert genuine[1]==(0,0,0)
assert accepted_counts(B0,U0)==(1,1) and accepted_counts(B2,U2)==(2,2)
for (D,K,M),row in zip(args,cases):
    print(D,K,M,row[0],row[1],F(row[2],6),len(row[3]),row[4],row[5])
print("same visual two-box trace: false double or true second instance")
```
