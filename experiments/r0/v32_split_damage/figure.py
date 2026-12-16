"""Plot the six reported intervals directly from the bundled summary. Requires Matplotlib and YaHei."""
from pathlib import Path
import json
import sys
import zipfile
from matplotlib.figure import Figure
from matplotlib.font_manager import FontProperties

HERE = Path(__file__).resolve().parent
FONTS = Path(sys.argv[1]) if len(sys.argv)>1 else Path('C:/Windows/Fonts')
REG = FontProperties(fname=FONTS/'msyh.ttc')
BOLD = FontProperties(fname=FONTS/'msyhbd.ttc')
with zipfile.ZipFile(HERE/'raw.zip') as z:
    report = json.loads(z.read('summary.json'))

fig = Figure(figsize=(12.2, 7.35), dpi=150, facecolor='white')
ax = fig.add_axes([0, 0, 1, 1])
ax.set(xlim=(0, 1220), ylim=(735, 0))
ax.axis('off')
ink, mid, faint = '#112D40', '#4A6070', '#DAE4EA'
teal, blue = '#087B75', '#305CB2'


def label(x, y, value, size=12, color=ink, bold=False, align='left'):
    ax.text(x, y, value, fontsize=size, fontproperties=BOLD if bold else REG, color=color,
            ha=align, va='center')


def xpos(value):
    return 584 + 13.7*value


label(38, 35, '阿原研究    /    V3.2     ·     驱动组     ·     349 条独立历史', 12, teal, True)
label(38, 85, '保留接替关系后，周围的生产有增加吗？', 23, ink, True)
label(38, 134, '六项区间都跨过零。点表示平均差，横线表示校正区间。数值换算成每 1,000 条分支的次数差。', 13, mid)
ax.axhline(169, xmin=.03, xmax=.97, color=faint, lw=1)
label(38, 198, '比较方式', 11, mid, True)
label(920, 198, '平均差', 11, mid, True)
label(1089, 198, '校正区间', 11, mid, True, 'center')
for tick in [-20, -10, 0, 10, 20]:
    x = xpos(tick)
    label(x, 198, f'{tick:+d}' if tick else '0', 11, ink if tick == 0 else mid, tick == 0, 'center')
    ax.plot([x, x], [220, 604], lw=1.25 if tick == 0 else .9, color='#728896' if tick == 0 else faint)
label(38, 239, '下游新关系生成', 13, teal, True)
label(38, 384, '下游资源净处理', 13, blue, True)
groups = [('birth', 'KL2', '保留接替关系', 288),
          ('birth', 'deltaKL', '保留效果的速率差', 338),
          ('net', 'KL2', '保留接替关系', 432),
          ('net', 'deltaKL', '保留效果的速率差', 482),
          ('net', 'deltaRK', '删除远端关系的速率差', 532),
          ('net', 'I', '等量损伤对比的速率差', 582)]
for metric, contrast, name, y in groups:
    r = report['primary'][metric][contrast]
    lo, mean, hi = (1000*r[k] for k in ('lo', 'mean', 'hi'))
    assert r['n']==349 and -20 < lo < 0 < hi < 20
    color = teal if metric=='birth' else blue
    label(38, y, name, 12)
    ax.plot([xpos(lo), xpos(hi)], [y,y], lw=2.8, color=color, solid_capstyle='round')
    for x in [xpos(lo), xpos(hi)]:
        ax.plot([x,x], [y-6,y+6], color=color, lw=1.5)
    ax.scatter([xpos(mean)], [y], s=89, color=color, edgecolors='white', linewidth=1.1, zorder=4)
    label(946, y, f'{mean:+.2f}', 12, color, True, 'center')
    label(1089, y, f'[{lo:+.2f},  {hi:+.2f}]', 12, ink, False, 'center')
ax.axhline(629, xmin=.03, xmax=.97, color=faint, lw=1)
label(38, 662, '保留效果比较邻域组不动与只删接替关系。速率差表示同一对照在邻域速率下的差值减去统一速率下的差值。', 11, mid)
label(38, 699, '每条分支 4,096 步。区间按独立父历史配对计算，六项共同采用 Bonferroni 校正，族覆盖率按 95% 设计。', 11, mid)
fig.savefig(HERE/'intervals.png', dpi=150)
