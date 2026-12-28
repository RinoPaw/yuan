# PC L8 开发批量运行（2026-12-16）

目的：Rino 要求电脑空闲时直接跑实验、让风扇转起来。本批是开发探索与工程压力测试，不冒充 P2 正式验收，不启动 G1/G2，不使用 32 个正式验证种子，不修改物理规则。

## 配置（跑前固定）

- 模型：A（P 容量 2、A 容量 3）、A2（固定容量 2）、A3（固定容量 3）。
- 浴：EQ、DRIVE。
- 共 6 臂，每臂 48 条链，每链 100,000,000 次提议，总计 28,800,000,000 次提议。
- 初态：空 L8 方格。
- 开发种子：`881000001 + arm*1000 + replica`，arm 顺序为 A/EQ、A/DRIVE、A2/EQ、A2/DRIVE、A3/EQ、A3/DRIVE，replica 为 0..47。
- RNG：xoshiro256**，splitmix64 播种；提议键采样与原生 `sample_key06` 的分布一致（锚点均匀、槽均匀、方向/位点按槽均匀）。
- 接受：`exp(-max(0, (ΔE-work)/20 + ΔK ln2))`；work 只在槽 4 边界交换时按 EQ/DRIVE 化学势计算。
- 并行：22 个 worker；PC 有 24 个逻辑处理器，留 2 个给系统与 Chrome。
- 观察器积分：port/pair/legal 按状态持续时间积分；接受事件在 tick t 时，旧状态积分到 t-1，新状态从 t-1 起算（与回放约定一致的统一偏移，六臂相同）。
- 每链记录：接受/有效提议、出生/死亡、槽接受数、化学/自发/边界功/热/K 账本、三价峰值、最终与时间平均计数/B/三价/E/K、port/pair/legal 积分、槽 2/3/5 的 dport/dlegal、最终状态 SHA-256、10 个检查点。
- 判据：288 条链全部完成；每链计数、能量、K、键数账本闭合；A2 三价峰值为 0；失败链保留 seed/config/error，不换种子、不改参数重跑冒充本批。
- 汇总：每臂报告 accepted、births、deaths、final B、trivalent peak、mean B、mean trivalent、phi_match、phi_legal、mean counts 的 mean/SD/min/max。phi 只作开发描述，不作 G1/G2 结论。

## 运行

```powershell
go build -o ayuan-l8.exe main.go
.\ayuan-l8.exe -workers 22 -replicas 48 -steps 100000000 -seed-base 881000001 -out run-20261216-1955
```

先用不同 seed-base 跑小规模冒烟测试验证编译与账本；冒烟结果不并入正式开发批。冒烟测得单链 200,000 次提议约 0.04 秒，因此在正式批启动前把规模放大到上述配置，让空闲 PC 持续满载数分钟并降低初态瞬态占比；种子公式和判据未因冒烟结果改变。
