# 阿原 R0 · 组织候选与反例
2026 年 12 月 12 日，本机 V2 开发记录。离线打开 yuan-organization-map-20261212.html。报告中有可切换的真实布局和配对差图。GitHub 研究基线为 RinoPaw/yuan 的 4c00ad3e8709dca2c1d436361694a4982b41c8a4。保留 32 个正式验证种子。未修改上游仓库。腾讯云文献编号和页码见报告。包内没有复制论文。

## 复算
包内文件放在同一目录。下面的 PowerShell 示例假定已把副本解压到 D:/Projects/YuanStudy。按本机实际位置修改三个绝对路径。Python 只用标准库。检查脚本会重写副本中的统计表和日志，完整重跑还会替换副本中的原始数据并生成可执行文件。需要留档时保留原 ZIP。先检查 SHA256SUMS.txt，再运行脚本。

~~~powershell
$root = 'D:/Projects/YuanStudy'
$py = 'D:/Environment/Python/python.exe'
$gcc = 'D:/Environment/msys64/ucrt64/bin/g++.exe'
Get-Content -LiteralPath "$root/SHA256SUMS.txt" | ForEach-Object {
    $digest, $itemName = $_ -split '  ', 2
    if ((Get-FileHash -LiteralPath "$root/$itemName" -Algorithm SHA256).Hash -ne $digest) { throw $itemName }
}
& $py -B "$root/orgstage_test.py"
& $py -B "$root/orgstage_report.py"
~~~

需要重跑全部物理历史时单独执行下行。测试环境是 Windows、UCRT64 GCC 16.2、Python 3.14.7。使用 C++17、OpenMP 22 线程和 -O3，不关闭断言。此步会占用较多 CPU。不要给 Python 加 -O。

~~~powershell
& $py -B "$root/orgstage_rebuild.py" $gcc
~~~

完整重跑会编译 8 个程序。每个程序的参数都是解压目录下以 orgstage_ 结尾的绝对路径前缀。preflight_f 把记录写到标准输出，脚本会补上表头，按种子排序。初次归档时预查行按线程完成顺序排列，预查结果按键比较。生成的 6 张汇总表按 SHA256 比较。跨平台浮点、换行和 Python 版本可能改变逐字节结果，保留不匹配提示，先核对断言、起点和世界差值。图表程序从汇总表和 H 快照加载图、表及网格，正文是本轮固定的研究记录。

## 数据字典
以下均省略 orgstage_ 前缀，只有 D 的 C++ 文件名为 orgstage.cpp。每份 protocol 文件对应一轮原先的方案。support 与 pilot 是旧样本支持检查。prior.csv 只摘录旧 A 批 48 条主历史的 1,152 个时间点，用于核对活跃数、材料数、能量，与重新模拟出的 .check 比对。checklog.txt 含本机测试记录。

|批次|数据|核查重点|
|---|---|---|
|D|case、prefix、ledger、all、byworld、summary|几何分类 H 是移走会堵，G 是移走会开。arm 0 保持，1 令失活，2 撤销反应，3 立即挪动。used 是次数，used_at 在原始表是第一次使用的时刻，汇总时取是否发生。|
|E|finale、eworlds、esummary|model 0 直接，1 可跨材料，2 允许原材料取回，3–10 邻接归属随机化，11–18 同边距层随机化。汇总时后两组分别合为 3 和 4。window 自 0 开始。|
|F|preflight_f、share、origin、fledger、fall、fworlds、fsummary|预查用 E 历史，F 用新历史。share 为 1 时保留共享，0 时互换。其余处理完全相同。|
|G、G2|g_ 或 g2_ 开头的 share、origin、fledger，与 gall、gworlds、gsummary 或 g2all、g2worlds、g2summary|主项 renew 是 success 大于 0，nsuccess 是次数。deferred 按逆反应开始时刻计算。joint 同时要求供者离场后、新供者和新资源。后两项只在 G2 中。|
|H|h_origin、h_block、hsummary|单例的 f、s 是互换起点，−1/−1 代表保留布局。subtract 指从该行布局中减去哪个参照。seven 为七份初始资源的净转换。其余资源的结果列为 rest。|

bath 为 1 表示驱动，3 表示平衡，13 表示驱动效应减平衡效应。inside 表示资源格不在最外一层。u、lag 按单次尝试计时，拒绝也占一步。t 为预热开始以来的时刻。z 是配对未来随机种子。状态按 0 到 63 行主序，0 为空，1 至 4 是被动材料，5 至 8 是活跃材料，9 为燃料，a 为废料。ids 是材料编号，serial 是当时发出的最大编号。整数能量单位是热能单位的 1/20。分支以初始状态为条件，后续采用相同随机数。原始账本中的 hash 用来检查模拟轨迹，SHA256SUMS.txt 用来核对文件。CSV 里的 64 位整数应按文本或整数读取，表格软件可能丢精度。

## 失败与边界
E 首轮窗口内时钟与重放的全局时钟不一致，断言触发后统一时钟并重跑。22 个旧文件共 33,440 行，31,350 行的轨迹 hash 改变，其他字段逐行一致。旧文件不参加任何统计。正式记录只有修正后的 64 个 finale 文件。预查和重放均通过。C++ 与 Python 是同一研究者的两套实现。Python 复核包括 D 全部布局和 38 条延续、E 两个首窗和例外窗、F 的 6 条、G 的 4 条、G2 的 10 条和 H 的 13 条延续。没有完成外部独立复现。
开发主项和辅助探索分开，未按多重比较校正。位点配对无法消除全部局部环境差异。自然历史以种子为统计单位，H 只能解释一个起点。当前观察不足以把共享事件认定为持续的组织。
