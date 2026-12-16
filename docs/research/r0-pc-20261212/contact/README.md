# 阿原 · 接触重建与材料接替
2026 年 12 月 12 日。GitHub 基线 RinoPaw/yuan 4bbb2dc5fcbabb2e02b8449d563e56d8a13cb08c。未发布的本地 V2 研究。先用浏览器打开 yuan-contact-20261212.html。两个反例可切换反应条件。所有运行属于开发研究，正式验证种子不动。没有修改上游文件、底层模型或文献库。contact_evidence.json 按仓库证据格式校验通过。阅读锚点沿用上轮腾讯云摘录。

## 复核
解压到独立副本，所有文件同一目录。以下绝对路径为示例。按解压位置与工具路径调整。仅需 Python 标准库。先验包，再复算。脚本会在同目录重写汇总表、报告和日志，保留原始 ZIP。

~~~powershell
$root = 'D:/Projects/YuanContact'
$py = 'D:/Environment/Python/python.exe'
$gcc = 'D:/Environment/msys64/ucrt64/bin/g++.exe'
Get-Content -LiteralPath "$root/SHA256SUMS.txt" | ForEach-Object {
    $expected, $entryName = $_ -split '  ', 2
    if ((Get-FileHash -LiteralPath "$root/$entryName" -Algorithm SHA256).Hash -ne $expected) { throw $entryName }
}
& $py -B "$root/contact_test.py"
& $py -B "$root/contact_rare.py"
~~~

如需从所有种子重跑物理轨迹，在解压的工作副本执行以下两行。会重写本副本中的原始记录。模拟使用 22 个线程，稀有案例核验最多使用 8 个 Python 进程。

~~~powershell
& $py -B "$root/contact_test.py" --simulate $gcc
& $py -B "$root/contact_rare.py"
~~~

本机 Python 3.14.7，MSYS2 UCRT64 g++ 16.2.0，C++17，-O3 -fopenmp -Wall -Wextra。保留断言。每个程序接受本目录中的绝对路径前缀 contact_，顺序 i0、i、j、k、l、m。K 和 L 读 J 起点。全部六个程序已分别编译运行。统计与校验入口已单独执行，未再通过 --simulate 把整套原始模拟重复一遍。Windows 的 CSV 换行、浮点舍入和库版本不同可能导致字节比较失败，先保留不匹配记录，再核对逐世界值。I0 并行预查行顺序不固定，按种子和环境对齐。建议按整数或文本读取 CSV 中的长编号和散列。

## 文件说明
均以 contact_ 开头。i0.txt 为支持检查方案，protocol_i 到 protocol_m 为逐轮实验方案。i0.csv 与 old_e.csv 核对旧批次终态散列。old_e 仅保留上批 E 的种子、历史散列、源文件名和源文件 SHA256。上轮归档为 yuan-organization-20261212.zip，SHA256 a8ea63cc45c3894cca781ad82beccdf3866e4b22f44f755d389cde376b444ded。复算不依赖外部原包。

|批次|数据|用途|
|---|---|---|
|I|i_starts、i_raw、i_audit、i_ledger、i_worlds、i_summary|接触的功能和恢复。inj 为 0 原状、1 断开目标、2 断开另一侧。mode 为 0 正常、1 局部暂停、2 全场暂停。两位 code 顺次是 inj 和 mode。A 是 20 减 10，B 是 10 减 11，Passive 是 10 减 12。|
|J|j_starts、j_phase、j_audit、j_ledger、j_early、j_late、j_pairs、j_summary|首次恢复前后。原始 mode 0、1、2、3 对应二进制 00、01、10、11，两位依次为前后是否允许。total 为 11 减 00，after 为 11 减 10，before 为 10 减 00。前 12 组延长 00 和 11，其他都到 2048 步。|
|K|k_replay、k_crosscheck、k_cases、k_table、k_selected、k_rotations|重放 J 前缀，pre 和 post 为第一次空间分歧前后。h00、h11 为首次接上或到期的散列。若没发生分歧，位置字段用负值，网格字段为空。action 为 0 移动、1 转向、4 边界事件，who 为 1 原中心、2 原目标、0 其他。direct 表示发生首次结构分歧时成功侧立刻接回。|
|L、M|l_long 和 m_long、对应 count、worlds、summary、examples 及 M 的独立 starts 和 audit|长窗固定格点接替。mode 0 暂停至 2048，3 正常。long 的事件数仅计当前时段，世界表与 summary 是累计事件出现率，period_ 是分段率。examples 仅用于找例子，不作统计分母。|

bath 为 1 驱动、3 平衡、13 两浴效应相减。每条配对用同一 z。state、pre、post 均按行主序从 0 编到 63。0 为空位，1–4 是被动、5–8 是活跃，封闭方向按东、北、西、南排列。9 为燃料、a 为废料。材料编号随移动保持，serial 是初始最高编号。E 是模拟能量，dx 是转向干预引入的能量改变。L 和 M 的 E0 已含转向。t、u 均按尝试计数，事件时间为 0 表示截止时未发生。early 是原接触在 2048 步内的时间占比，recover 只要求发生过一次。网格中的同一坐标不能代替相同材料。

L 和 M 的 adopt 需要用燃料的目标为新 ID、中心活跃且双向相接。both 还要求中心是新 ID。success 再要求两个旧 ID 已离开。linked 还需从早期首次恢复到这次接手有连续接触链，wide 为更宽松版本。chain 表示各检查点当时仍有链，与此前曾有成功事件不同。每次进入都有新编号。世界频率按种子等权。t 区间未作多重校正，两臂差全为零时长窗表区间留空。分支很少的结果优先看配对计数。I、J、M 使用不重叠种子，K、L 不提供独立样本。

## 质量与限制
audit.txt 为统计重算和抽样日志。rare_audit.txt 单列 12 对极少数严格接手的完整重放，成功配对只取一次。contact_report.py 用模板和表生成报告，正文是冻结的本轮解释。单一研究者编写并复核，不主张独立团队复现。理论来源和假设见证据文件。先前宽口径双新结果未被新样本确认。转向可以有正反两种效果。原格接触链中断不排除身份依靠移动结构或短暂沉默继续。
