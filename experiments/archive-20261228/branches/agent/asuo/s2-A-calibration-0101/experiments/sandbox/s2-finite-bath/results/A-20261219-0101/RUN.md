# ORCH-20261219-0101 | A 库存校准，一轮
Rino 2026-12-19 01:00 批准。运行 [`90cd787`](https://github.com/RinoPaw/yuan/commit/90cd787ae2ebb5652a9398dffe3a9616febf0f23)；其 [相对 `5cadf19`](https://github.com/RinoPaw/yuan/compare/5cadf19...90cd787) 的运行前改动仅是 kernel.py 第 148 行的 X/Y 初值各 1→24。随机调用、开发种子命名空间及票行、截尾均不改。首轮 8 对×2 臂，每臂 1,024 票上限。正式种子、B、双通道均未动。

## 判定与总账

**1/8 对过工程机会门（pair 3）；净补产与净外送的联合门无见证。A 仅留作库存对照，不启动效应批、不补跑。**

- 16 臂实际走 9,401 票（含触界票），首次越界前 9,385 票；完整窗 0，容量截尾 16（X 外流触界 10、Y 外流触界 6）。触界票仅入原物料账、单列，不计入机会门的分子或分母。模板回流 0。
- pair 3 两臂都在 X/Y 各达到 20 次合格外流后，于第 733 票因 Y 浴越界。越界前：互促臂 X/Y 的 J=7/2、E=20/20、ΔN=−13/−18；弱环臂 J=7/1、E=20/20、ΔN=−13/−19。Y 第 21 次外流入完整物料栏。两臂均不满足两族在同一有效票各 `min(J,E)≥18`；16 臂都没有这种有效票。
- `eligible-for-separate-preregistration` 是旧运行器仅针对机会门写出的标签。它不代表 2334 补产判据通过。截尾界未提供与库存对照分开的支持；这些窗也不能排除截尾后发生什么。只凭净外送不追认具体外送实例是新生成的。
- 纸面 **29.1793%** 与 **88.5252%** 来自零生产、零回流的库存模型，分别考虑或忽略触顶；本轮是有原生生产/逆反应与合格 F/W 交换要求的配对批。1/8 不是那两个概率的估计，不拿不同分母作检验。纸面口径和旧批 0/8 均未变化。

## 运行、记录与校验

环境：rino-tx，Python 3.14.4，未优化。开始 2026-12-18T17:04:13Z；PID 2156029；运行器与离线报告各 exit 0。HEAD 跑前跑后均为 `90cd787ae2ebb5652a9398dffe3a9616febf0f23`，工作树均干净；本目录仅是跑后归档。逐票导出的各臂 SHA-256 与摘要逐项一致，离线报告逐票检查 `ΔN=J−E` 无异常。

执行入口由 0028 模板实现，只调用一次 `[k.pilot(i,a,True) for i in range(8) for a in k.ARMS]`。实际命令的核心如下（`OUT` 为单独结果目录，无覆盖、一次性运行）：

```sh
unset PYTHONOPTIMIZE
python3 -B - ORCH-20261219-0101-A "$OUT" > "$OUT/tickets.jsonl" 2> "$OUT/runner.stderr" <<'PY'
import inspect, json, os, sys
from pathlib import Path
import kernel as k
out=Path(sys.argv[2])
assert __debug__ and "s=start=(24,24,24,1,1,5100)" in inspect.getsource(k.pilot)
assert tuple(k.ARMS)==("mutual","weak")
print("PILOT_PID",os.getpid(),file=sys.stderr,flush=True)
k.guard_test()
exact=k.exact()
assert exact==json.loads(Path("first-batch.json").read_text())["exact"]
print("PASS exact same as frozen old summary",file=sys.stderr,flush=True)
rows=[k.pilot(i,a,True) for i in range(8) for a in k.ARMS]
pairs=[i for i in range(8) if all(k.opportunity_eligible(r) for r in rows if r["pair"]==i)]
obj={"mode":"engineering-only","exact":exact,"pilot_rows":rows,
     "calibration_pairs_meeting_exposure_gate":pairs,
     "efficacy_decision":"eligible-for-separate-preregistration" if pairs else "NO-GO"}
(out/"summary.json").write_text(json.dumps(obj,indent=2)+"\n")
PY
python3 -I -B family_report_2351.py "$OUT/tickets.jsonl" "$OUT/summary.json" > "$OUT/family-report.json"
```

上述命令已执行一次，不为复核另跑。只读复核可解压原票并进入离线报告器；[逐对逐臂表](arm-ledgers.csv)、[运行器摘要](summary.json)、[完整分族报告](family-report.json)、[运行日志](runner.stderr)及[逐票档](tickets.jsonl.gz.b64)均保留。

| 原件 | SHA-256 |
|---|---|
| 解压后的 JSONL | `2a96fe63e30a43cdfd0ac482206a45febc47b31eba7973adab4d55f620501c0b` |
| gzip 字节 | `50f428b42f6af1d5938308bcaa15a5b9d57d0f8c104650cf46e6668f88c0ca70` |
| 摘要 | `8f366620b6bc4e7eeaedb58ed792c2e7df046734fcb6c29f8bbf909a2ffcc7c5` |
| 分族报告 | `f46b2f55104bf2a4a847bd3a671263f60142c2f374d05ce576e729b4cbcec0ed` |
| 逐臂 CSV | `9412afe1aad8a4a1f7f3bfac3199fc1583ae9e8c44fea898eb579a4e831d7f98` |
