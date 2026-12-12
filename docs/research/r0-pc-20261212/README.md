# 阿原自主性组织研究 · 2026-12-09 至 12 日

**接触会帮助材料使用燃料，反应也会略微提高受损后重新接触的概率。旧材料退出后，还没有稳定证据表明这份帮助能让新材料重建原组织。**

按 [R0](../../../foundations/R0_CHARTER.md) 判断，本批属于探索。尚未通过 A1。没有使用保留的 32 个正式验证种子。项目现状以[研究地图](../../../RESEARCH_MAP.md)为准。以下记录保留各次研究当时的基线与判断。

## 从结果查证据

| 问题 | 观察和限制 | 报告与复现入口 |
|---|---|---|
| 如何确定方向 | 当时的仓库与腾讯云文献阅读笔记。保留版本、引用和研究计划，不同步论文原文或另建采集目录。 | [研究笔记](review/yuan-reread-20261212.html) · [R0 计划](review/yuan-r0-plan-20261212.md) |
| 能否按储备变化分配行为 | 9D1 用镜像需求、回放和策略消融考察储备调节。这里已有设计好的行动者。 | [方案](9d1/README.txt) · [留出结果](9d1/holdout/summary.json) · [消融](9d1/ablation/summary.json) |
| 花代价获得信息是否有用 | 已知模型的最优决策允许探测后，预选条件下存活概率增加 6.658 个百分点。简化学习实验中 learn 比 never 低 6.308 个百分点。连续任务中两组分别存活 897 与 1,052 局，各 1,920 局。模型和策略不同，不能合并。 | [GPU 方法](signals/yuan_gpu_methods.txt) · [最优值](signals/yuan_gpu_final/summary.json) · [连续任务](signals/yuan_probe_physical_data/summary.json) · [账目复核](signal-audit.json) |
| 谱系归属能否识别功能再现 | Batch49 观察到 189 条三代链。固定事件后，允许的归属给出 170 至 206 条。主要匹配门槛通过 0/8。 | [判据和限制](lineage/README.txt) · [核验](lineage/results/verified_summary.json) |
| 有利布局能否再生 | 特定筛选下转向让两步接力由 0.235% 升至 0.704%。平衡环境中也有作用。 | [方向研究](direction/yuan-direction-20261212.md) · [复算](direction/yuan_direction_readme.txt) |
| 恢复活跃是否代表原组织还在 | A–C 的 576 个驱动起点到第 65,536 步均已中断原活跃链，场内仍平均有 22.43 个活跃材料。 | [报告](autonomy/yuan-autonomy-20261212.html) · [复算](autonomy/autonomy_readme.txt) |
| 材料共享会不会创造下次共享的条件 | D–H 中材料会用到其他材料放出的燃料。新样本未稳定支持共享促进后续共享。 | [报告](organization/yuan-organization-map-20261212.html) · [反例和复算](organization/README.md) |
| 接触能否自我重建 | I–M 中保留接触使优先使用指定燃料的概率增加 5.322 个百分点。J 中允许局部反应使短时重接增加 0.098 个百分点。平衡组也增加 0.074 个百分点。大部分重接在暂停下仍发生。 | [报告](contact/yuan-contact-20261212.html) · [方案和复算](contact/README.md) · [证据](contact/contact_evidence.json) |
| 移动后还能辨认原来组织吗 | N–P 中，放开追踪范围后，约 99% 的可比接触标记合流。原方向对后续决定性帮助的差为 +0.004 个百分点，名义 95% 区间为 −0.180 至 +0.187。 | [报告](mobile/yuan-mobile-20261212.html) · [罕见个案](mobile/mobile_trace_notes.txt) · [复算](mobile/README.md) · [证据](mobile/mobile_evidence.json) |

N、O 重用 L、M 的历史。P 新增 32 个开发种子，驱动和平衡合计 177,568 条后续轨迹。统计按世界等权，分支彼此相关。原方向的结论仅针对四向都保持孤立且等能的候选者。局部当步必要性检验不能说明移除支持者后的长期效果。尚无外部独立验收。

**待检验的解释**是旧过程可能改变周围空位、燃料和废料的排列。要分别检验旧过程是否创造这种排列、原材料退出后排列是否帮助接手、新工作是否能再次形成该排列。对照应区分等能重排、被动回归和边界输入。这是建议，尚无实验结果。

## 还原并校验

本目录包含 [4,238 条记录的清单](MANIFEST.json)、可直接阅读的源码和汇总、19 个无损数据包及[还原程序](restore.py)。为减少传输中断，部分压缩包按序分卷。还原程序自动拼接，再用原 SHA-256 校验。完整还原约 900 MB。原包内的相对路径保持不变。HTML 报告请在本地浏览器打开。各实验 README 中的运行命令适用于还原后的对应子目录。计算脚本会写入文件，使用独立工作副本。

Python 3.14 标准库已实测。第一条命令只核验。第二条只还原 N–P，连同引用的 512 份旧输入。第三条还原全套。示例路径请换成本机的绝对路径，输出目录应尚不存在且上级目录已存在。

```powershell
$study = 'D:/Projects/yuan/docs/research/r0-pc-20261212'
$py = 'D:/Environment/Python/python.exe'
& $py -B "$study/restore.py"
& $py -B "$study/restore.py" --study mobile --output 'D:/Projects/yuan-mobile-copy'
& $py -B "$study/restore.py" --output 'D:/Projects/yuan-pc-copy'
```

七份原始交付包的 SHA-256 记录在清单的 `source_packages` 中。公开副本仅将 direction、autonomy 两份说明里的本机用户目录换为示例路径，并更新对应的校验清单。原说明与公开副本的散列对应见 `readme_path_edits`。原始数据未改。原文中的“本地”“未发布”描述运行当时的状态。保留本机原包，仓库不重复存放原 ZIP、安装缓存、可执行文件或工作区专用打包脚本。

## 复核、差错与缺口

- 全套还原后按清单逐文件核对。带独立校验表的五组另核对了 4,100 条 SHA-256。N–P 在本机从干净目录完整编译重放，731 个 CSV 与第一次逐字节相同。重复运行不计为新增证据。
- `preliminary` 隔离了 22 份时钟修正前的 E 文件和一份额外的朝向试跑表。前者 33,440 行里 31,350 行轨迹散列有变化。只使用修正后的 64 份 finale 表。详见 [D–H 差错记录](organization/README.md)。`lineage-extra` 保留单线程与小样本运行，`9d1-extra` 保留早期留出记录。都不重复计入样本。
- 归档核查发现[旧探测核验脚本](signals/yuan_probe_audit.py)按 160、320、480 步检查存活。两个版本的引擎都按种子先抽两段长度，各为 128 到 192 步。按固定三等分检查会使三组分别有 206、13,252、4,767 条不符。[修正版](audit_signal_phases.py)按原种子重建分界。三组共 793,600 局均通过阶段存活、储备、队列和配对完整性检查。没有改模拟器、数据或主结果。NumPy 2.5.4 下可对还原后的各个 `episodes.npz` 分别运行以下命令。
- 早期留出实验与 GPU 回放只保留了版本散列和结果。归档时从后续脚本撤回新增部分，分别还原出[早期 9D1 版本](recovered_9d1_holdout.py)与[早期 GPU 版本](recovered_gpu_replay.py)。两个文件的 SHA-256 分别与[旧配置](9d1-extra/yuan_9d1_holdout_results/config.json)及[旧回放](signals/yuan_gpu_final/paired_replay.json)的 source_sha256 完全相同。两份恢复文件单列于总目录，不计入 4,238 条原始记录。恢复的 9D1 脚本重现了 240 局试跑，并完成 2,688 局留出实验。逐局表、汇总表、配置文件与旧版逐字节相同。GPU 脚本只核验了版本，未重新跑 GPU。

```powershell
$s = 'D:/Projects/yuan-pc-copy/signals'
foreach ($run in 'probe_pilot_1000000','probe_confirm_2000000','probe_prior_confirm_3000000') {
  & $py -B "$study/audit_signal_phases.py" --reduced "$s/$run/episodes.npz" --initial 1400 --cap 2000
}
```

## 探测系列运行说明

以下为原有模拟程序的复现用法。使用新输出路径。简化世界的两批配置和初值干预分别保存在各目录的 config.json。还原后同目录的 cells.csv、paired.csv 和 episodes.npz 可直接分析。GPU 参照使用 Python 3.12、CuPy 14.2、NumPy 2.5.5、CUDA 驱动和 NVRTC，设备细节在原始摘要中。其余探测程序用 Python 3.14 和 NumPy。

```powershell
& $py -B "$s/yuan_probe_engine.py" --first-seed 1000000 --seeds 256 --workers 2 --chunk 128 --output 'D:/Projects/probe-pilot'
& $py -B "$s/yuan_probe_engine.py" --first-seed 2000000 --seeds 16384 --workers 4 --chunk 1024 --output 'D:/Projects/probe-main'
& $py -B "$s/probe_prior_source/probe_prior.py" --workers 4 --output 'D:/Projects/probe-prior'
& $py -B "$s/yuan_probe_physical.py" --workers 20 --output 'D:/Projects/probe-physical'
$gpu = 'D:/Projects/gpu-env/Scripts/python.exe'
& $gpu -B "$s/yuan_gpu_planner.py" --output 'D:/Projects/probe-gpu'
& $gpu -B "$s/yuan_gpu_replay.py" --output 'D:/Projects/probe-validation.json'
```
