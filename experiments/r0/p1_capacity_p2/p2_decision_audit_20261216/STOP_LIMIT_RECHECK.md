# 720 万止损复核｜只读旧档，执行未获批

**保留首波拦错，删除任何按峰值判过或判停的解释。** 首波无差只解除这批的内部检查屏障。R3、R4 都空白；P2 HOLD，旧 v2 仅回归，旧 FAIL、PASS-COND 和阴性不变。

依据：9bc6e44 的 [STOP_AUDIT](../p2_review_20261216/STOP_AUDIT.md) 与 [P2_PENDING](../p2_review_20261216/P2_PENDING.md)，受控旧包 SHA-256 见下。只读 60 条历史 physical，核调用预算对应的提议时标及累计峰；不从快照推算逐事件史，不追认旧顺序。

## 1. 先固定谁跑，再决定跑不跑

三模型 A/A2/A3 取 m=0/1/2，浴 EQ/DRIVE 取 b=0/1，格 a=2m+b。对**未来**批次，事前把以下编号、全长、先 k 后 a 的顺序、每波白名单、版本/构建、异常门、核验器和输出契约连同 SHA-256、UTC 封存。旧结果已见，只能防止根据新结果换链，不能称历史盲选、随机抽样或代表八链。不得按完成速度、接受数或峰值挑链，旧脚本按 a 外 k 内取前六会全落在 a=0。

- R3：每格 2026121673+a 做 ON/OFF 同号配对，2×10 万提议，6 格共 120 万。核毕停，先有新 E3 签收，再另批同构建 R4；禁止预排。
- R4：每格 2026121625+8a+k，k=0…7，各一整条 OFF 100 万提议。W0 只开放 k=0 的六个开发号（20261216 后接 25、33、41、49、57、65），6×100 万=600 万。拒绝、无效均计提议数。连 R3 每格 120 万，累计 720 万。余 6×7×100 万=4,200 万；全程 4,920 万。含各自起点，每 5,000 票记一点，R3/W0/余波各 252/1,206/8,442 点。
- 只有 R4 **事前全量获批**且 W0 六链逐一核完、签认齐全、无差无未决时才可放余下 42 条。仅诊断票到点停，不可事后拼批。未跑 42 条不能满足 48 条合取要求；720 万只限首波屏障前，后段仍可能首见错误。

## 2. 12 与 15 是覆盖见证，不是止损线

A3/DRIVE 历史峰依 k 为 **12、13、12、14、15、12、14、13**。12 只指该格首链；W0 全格最高为 13（A3/EQ）。15 在该格 k=4，开发号 2026121669。对这 8 条固定记录做事后敏感性分析，假设某条路径只有累计峰达到 h 才可能被访问：

| 假想 h | k=0 可达 | 尾七条峰 ≥h | 八条中若只取一条，有几种选择漏掉 h |
|---:|:---:|---:|---:|
| 13 | 否 | 5/7 | 3/8 |
| 14 | 否 | 3/7 | 5/8 |
| 15 | 否 | 1/7 | 7/8 |

这些是旧档枚举频数，不是未来漏错概率。达到 h 仅为假设中的必要条件，未证明某条特定路径已发生，更未发现这类缺陷。

- **假通过**：若以 W0 无错推出全量无错，或从 12 推断本格峰不超过 12，后者已被旧档否定，前者缺余波证据。峰 ≥15 方可能暴露的假想故障就无法由 W0 排除。
- **假止损**：若要求 W0 单格必须达 15，否则停止，则在旧档中会错过后续达到 15 的链。把 A/A3 高于 12 视作非法也没有协议依据。低峰、零覆盖、高峰都只记诊断，禁止据此换号、延长或改阈值。A2 出现三价另属硬违规。
- **真止损**：在合规输入下核实任一冻结断言、逆键、位点或双账本失配，即停派并封存首差，可否决本批工程一致性，不能断言机制失败或定位根因。缺票、错序、资源中断记阻断/HOLD；流缺重乱、哈希或回放错记证据链失败，不能据此断言物理错误。未启或未完成项未决。

## 3. 离线核算（Python 3，无 -O）

```sh
python3 -B - <<'PY'
import hashlib,os,tarfile
raw=os.getenv('RAW','Yuan-P2-native-adapter-20261216.tar.gz')
with open(raw,'rb') as f:
    assert hashlib.sha256(f.read()).hexdigest()=='74299a3cf18c4323f6edbf75f42a7202114639be3322f4bc83b6b4f14eede55b'
sets=[[f'e{g}/a{a}_{k}.physical' for a in range(6) for k in ks]
      for g,ks in [(3,range(2)),(4,[0]),(4,range(1,8))]]
p={}
with tarfile.open(raw,'r:*') as t:
    for m in t:
        if not m.isfile() or not m.name.endswith('.physical'): continue
        assert m.name not in p
        r=[line.split() for line in t.extractfile(m).read().splitlines()]
        limit=1000000 if m.name.startswith('e4/') else 100000
        assert [int(x[0]) for x in r]==list(range(0,limit+1,5000))
        z=[int(x[25]) for x in r]
        assert sorted(z)==z
        p[m.name]=(len(r),int(r[-1][0]),max(z))
assert set(p)==set(sum(sets,[]))
totals=[tuple(sum(p[n][j] for n in s) for j in (0,1)) for s in sets]
assert totals==[(252,1200000),(1206,6000000),(8442,42000000)]
q=[p[f'e4/a5_{k}.physical'][2] for k in range(8)]
assert q==[12,13,12,14,15,12,14,13] and max(p[n][2] for n in sets[1])==13
print(totals,q,[(h,sum(x>=h for x in q[1:]),sum(x<h for x in q)) for h in (13,14,15)])
PY
```
