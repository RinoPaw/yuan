# 核验勘误与库存诊断 · 2026-12-29

跑前版本 [1ca3b03](https://github.com/RinoPaw/yuan/commit/1ca3b033fde825ee113c98c6a673a986b0e9db91) 保留。4,096 条开发历史和重放均已完成，原检查两次在 check.py 第 109 行退出 1。两次 cases.csv、summary.json、events.jsonl.gz 已逐字节匹配。首个差异在 400003、010、light、blind、第 171 步。原生和干预都使用 142W2，输出分别为 2 和 3。同一步组装 171R2，原件和新件内容随之从 23 变为 33。原检查要求连这两个下游字段也完全相同，与 trial.span 先写后造的顺序冲突。

另开只读核验批次 check_v2.py。首个分叉点仍须保持行动、付款、反馈、读写件、退场名单及组装对象、原料、制造者一致。仅当同一步复制 R2 时允许字段 5 和 8 一同随写入变化。用每个分支逐步重建的亲本逐格检验复制内容，包括没有分歧的其他步骤。保持原实验脚本、原始结果、分母、门槛和对照不变。此修正已见结果，只作为自查。

按协议的库存分支追加描述性读数。只在原 joint 通过组统计 130 步库存、后 50 步制造次数、原料何时入库与实际出库、相关 W 被调用的机会。该条件分组不进入配对估计。另按记录先后取首条在 C/D 原料干预及延期制造时段干预下分别失去通过的 light 历史作示例。原先规定的同史交集另报，不能用此例替代。

```sh
python3 -B check_v2.py out audit2
python3 -B check_v2.py replay replay_audit2
cmp audit2/audit.json replay_audit2/audit.json
```

原始输入及旧检查日志摘要保留如下。

```
6aeddf7878b7162c96f6db7d1ef497abb4ebe18f8347bef674534282cb4f2f33  out/cases.csv
24ef1171c461a80720d09e4a45a364ae860d8a48e9e0f5d0abda629a12f29fc4  out/events.jsonl.gz
2a99c37c5e0c702090df3e38744a3fef31b0e6d2e3a7df42bc98eae07dcde435  out/historical.json
f9e3cc6a7a095f1ae93dbbb8b761f55895d921875284f1e222923ef83b084ba2  out/summary.json
42389769fed5531499ace636e5903dcd9d2ccacc6c28f027d6cf7c00435389bd  run.log
d87cf3020d2da58ee86fe3f5c0a980aa8a4a407f2a6aa2043f974e999c6b181e  check.log
d87cf3020d2da58ee86fe3f5c0a980aa8a4a407f2a6aa2043f974e999c6b181e  recheck.log
```
