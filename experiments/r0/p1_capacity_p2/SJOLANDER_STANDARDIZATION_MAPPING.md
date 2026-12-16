# 槽 5 四格：同样两张母态，为什么相对交互会反号？

2026-12-16 · 方法映射与静态复算 · 基线 `e42f0f9` · 只供候选设计审查

**可直接采用的检查：先给四个后态使用同一套母史权重，列四格命中概率与绝对交互，再考虑是否归一化。** 下面两张合法母态权重各半；先除各自基线再平均得 **+1/12**，先平均四格再除共同基线得 **−1/8**。分歧来自估计对象，两套计算使用完全相同的票和母态。它与[前一篇竞争退出映射](STENSRUD_COMPETING_EVENTS_MAPPING.md)中的分母选择是两种独立风险。

## A｜同行评议方法论文，定向核读出版商全文

Arvid Sjölander (2018), [*Estimation of causal effect measures with the R-package stdReg*](https://link.springer.com/article/10.1007/s10654-018-0375-y), *European Journal of Epidemiology* 33:847–858，[DOI](https://doi.org/10.1007/s10654-018-0375-y)。Springer 正式版 “Rights and permissions” 明示 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。以下为中文转述及本项目独立算例，未复制原图、数据或全文，未复跑论文的 R 应用分析。

- “Regression standardization” 式 (1)、(2)：在可充分控制混杂等条件下，给每个暴露水平都用同一目标总体的协变量分布，对各自的条件风险求平均。之后才把这些边际概率组合成总体效应。论文的 NNT 分析还演示了只对特定人群求平均会改变目标总体。
- “The RERI” 式 (9)：记四种组合的风险为 `p00,p10,p01,p11`。加性交互 `D=p11−p10−p01+p00`；相对超额风险 `RERI=D/p00`。正基线下两者在**同一总体**必同号。按时点定义结局时，RERI 也依赖时点。式 (9) 后的例子提醒：四格都有数不保证干预本身定义清楚。
- “Discussion”：总体与分层效应有不同解释。这里借用标准化及对比顺序，直接数数字模型的合法票，不以回归拟合代替四个合法后态，也不把下文反号例归给作者。

## B｜原生头文件静态枚举，未生成轨迹

按[槽 5 方案二](G1_SLOT5_CONTROLS_20261216.md)、[位置与朝向](lhidden/events01.hpp)、[活化和迁移](lhidden/events25.hpp)、[槽 6](lhidden/events6.hpp)。A 模型、开放 L8，格号从 0 起。无边，u 在 27 为 P、屏蔽北向；北邻 19 为 F，东邻 28 为空。其余材料一律屏蔽南向，未列格为空：

- 甲：26、29、36 为 P。
- 乙：26、35 为 A，29 为 P。

各取槽 7 自环、0 向东、3 向北、5+ 用北侧燃料向东，按 `(移动,活化)=00,10,01,11` 排列。比较条件后态的**下一票 u 经任意端口与任一伙伴新成键**。不按四种前置事件的自然发生频率混合。令 `R_i,R_k` 为原位和新位相容邻居的空口数和。合双锚，每对合法口的质量为 `2×21/387072=1/9216`，故四格分子为 `2R_i,2R_k,3R_i,3R_k`。

| 母态 | R_i,R_k | 9216 × (p00,p10,p01,p11) | 9216 × D | RERI |
|---|---|---|---:|---:|
| 甲 | 2,4 | 4,8,6,12 | +2 | +1/2 |
| 乙 | 6,2 | 12,4,18,6 | −4 | −1/3 |
| 两母态等权，先平均四格 | 4,3 | 8,6,12,9 | −1 | −1/8 |

两层局部相对量等权平均为 `(1/2−1/3)/2=1/12`；总体相对量等价于按基线质量 4:12 加权两层局部相对量。后者让基线机会多的乙占 3/4。绝对交互是线性的，等权先后顺序不影响结果。三行均有 `p11×p00=p10×p01`：乘法尺度无交互，加法尺度却可正可负。此处只需几何空口与票数相乘就会出现这一现象。

## C｜对候选预注册的影响，未冻结

1. 预先指定可分叉母史总体及母史内取点、选键权重，四格共用；不按后验命中数或暴露量改权。报告四格概率、绝对差和 D。若另报总体 RERI，用四格标准化值计算；逐母史 RERI 的平均必须另名，不可替换总体指标。四叉不增加独立母史数。
2. 合法格中 `p00=0` 仍给绝对差贡献，局部相对量未定义；不删这些母史，不补伪计数。总体基线为正时总体 RERI 仍有定义，但按局部 RERI 加权的等价式需区分零基线层。四态不合法或某臂根本没有真实成键终点则另列支持缺口，不填零。
3. 上表只核对下一票，无法给出 H 步的效应符号。H 窗若获批，按同一固定窗、全分叉母史报告首次真实成键与竞争退出；保留原生三臂全母史总出生主比较。移动、燃料与废物布局仍共同变化，正交互不能单独判定生产使能。

**#322 的可用边界：** G1 固定全母史提议窗，真实成键与竞争退出分账；剔除竞争退出后条件命中率上升不保证累计使用增加，累计增加也可仅由保护造成，G2 仍须验证同一新生产终点的反事实增量与直接生成链。

## 复算

在本目录执行以下命令（仅静态提议枚举和分数运算，无采样）。首个代码块仅含 shell，后两个块为对应源文件：

```sh
d=$(mktemp -d)
awk '/^```cpp$/{f=1;next} /^```$/{f=0} f' SJOLANDER_STANDARDIZATION_MAPPING.md > "$d/check.cpp"
g++ -std=c++17 -I. "$d/check.cpp" -o "$d/check" && "$d/check"
awk '/^```python$/{f=1;next} /^```$/{f=0} f' SJOLANDER_STANDARDIZATION_MAPPING.md | python3
```

预期三行：`4 8 6 12`、`12 4 18 6`、`OK 1/12 -1/8`。

```cpp
#include "lhidden/events6.hpp"
#include <iostream>
using namespace lhidden;
int main() {
    Lattice l(8);
    const Model m = Model::A;
    const int i = 27, j = 19, k = 28;
    assert(denominator06(l) == 387072);
    for (int b : {0,1}) {
        MicroState x;
        x.material.resize(l.N); x.edge_slots.resize(l.edges.size());
        x.material[i] = 2; x.material[j] = 9;
        x.material[26] = b ? 8 : 4; x.material[29] = 4;
        x.material[b ? 35 : 36] = b ? 8 : 4;
        assert(valid_state(l,x,m));
        int c = 0;
        for (Key06 key : {Key06{7,i,0}, {0,i,0}, {3,i,1}, {5,i,4}}) {
            // Slot 7 is a self-loop; use the input state.
            auto y = x;
            if (key.slot != 7) {
                auto e = propose(l,m,x,key);
                assert(e.valid);
                for (auto bath : {Bath25::EQ, Bath25::DRIVE})
                    assert(probability06(l,x,e,bath) > 0);
                y = e.target;
            }
            int u = (c%2) ? k : i, n = 0;
            assert(y.material[u] == (c<2 ? 2 : 6));
            each_key06(l, [&](Key06 q) {
                if (q.slot != 6) return;
                int v = l.neighbor[q.anchor][q.direction];
                if (q.anchor != u && v != u) return;
                auto e = propose(l,m,y,q);
                if (!e.valid) return;
                assert(e.proposal_weight == 21 && !e.delta_energy && !e.delta_K);
                ++n;
            });
            int expected[2][4]={{4,8,6,12},{12,4,18,6}};
            assert(n == 2*expected[b][c]);
            std::cout << n/2 << (++c == 4 ? '\n' : ' ');
        }
    }
}
```

```python
from fractions import Fraction as Q
def delta(z):
    a,b,c,d = z
    return d-b-c+a
def reri(z):
    return Q(delta(z),z[0])
u,v = (4,8,6,12),(12,4,18,6)  # units of 1/9216
m = tuple(Q(x+y,2) for x,y in zip(u,v))
assert (delta(u),delta(v),delta(m)) == (2,-4,-1)
assert (reri(u),reri(v)) == (Q(1,2),-Q(1,3))
assert (reri(u)+reri(v))/2 == Q(1,12)
assert reri(m) == -Q(1,8)
assert all(a*d==b*c for a,b,c,d in (u,v,m))
print('OK', (reri(u)+reri(v))/2, reri(m))
```

**原件核验。** 从 [NIH PMC 开放数据 PDF](https://pmc-oa-opendata.s3.amazonaws.com/PMC6133040.1/PMC6133040.1.pdf) 取得正式版，12 页、2,681,667 字节，SHA-256 `96366d0801136e0bd5ecf01ed776d982008451eca1f9275236ec28bce74b5637`，并核 [PMC 元数据](https://pmc-oa-opendata.s3.amazonaws.com/PMC6133040.1/PMC6133040.1.json)的 DOI、版本及 MD5。Git 只归档映射与核验信息，不放论文原件。
