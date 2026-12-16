# 667627b 独立干净检出｜14:36 批次

**P2 HOLD，R1–R4 留空。** 仅固定 Git、纸面辨识性和云端合成夹具。不重审 A，不读正式 32、不查 Leo 本机、不做实物计划、不启链或 G1/G2；旧 FAIL/PASS-COND 与阴性原样保留。

- **版本和清单。** 新 Git 目录抓取当时 `main` 后钉 `667627be7260045fb6b96a2b2efe5378474b8352`，detached 稀疏取 P2。父 `932ca0ff58b18691cf6c90f96229b8d43d9006ce`，全仓树 `50058bba4ff6b91c8c5be163a4967c3dd658042d`、P2 树 `b210e8f45f554e03860ea8cb543ac6e6b6d737fa`。P2 343 个跟踪文件，前后干净。旧二十组 **170/170**、[新组](../g2_observer_classification_20261216/SHA256SUMS) **9/9**，合计 **179/179 项**；新清单自身 SHA-256 `48f10689f0eb5a6879a12da918677a6947af2f65514d9732285b04ba0ef092eb`。仅加 8 份 Markdown、1 个补测 Python、1 份清单；父/CAL/工程协议、冻结 G2 候选和原 checker 均未变。散列、预期静态结果及补测均无差异。
- **[形态、迁入、原生生产、后续使用](../g2_observer_classification_20261216/G2.md)。** 四轴可能在同一母窗共存（同票迁移并活化亦须两条分账），不能加成一个“个体数”。原生实际接受的 P→A 候选 `N_phys` 与带可核物理溯源锚的晚来 `U_anchor` 分证；改变任意 ID 或形态分割不能改变同一原生账的主读出。时序、口号、同件绑定和全窗覆盖必须保留。共同合法终点不存在不是命中零，缺原始证据留 UNKNOWN，观察器负控通过不签 G2。
- **[静态夹具](../g2_observer_classification_20261216/TRANSFER.md)。** 原块重跑形态计数 1→2、事件读出 0/1/unknown。独立 BFS 核两方环经桥相连时组件大小 [9]，切去桥边为 [1,4,4]；只数含环组件得 2，另有孤立桥点，不混作全部组件数。完整窗内旧实例使用或本票自计均不出同件出生后使用，较晚同一实例使用可入 1，缺窗未知。这是象征性接受证件，未证明实际末环合法、结构因果或出现过用途。
- **[Leo 四项补测](../g2_observer_classification_20261216/LEO.md)。** 核旧 520 行 checker SHA-256 `d3a1beb9416a0424713277acfba1580bb48caa3a67147661e3f67be184924ff0`；已审读的补充脚本只加载这份固定源码。云端临时合成 **4/4 OK，零跳过**：同字节链接仍拒且不读内容，拒绝权限不写查无，只有错误名含正确字节时不认作目标命中，两个准确名同摘要仍各给状态（重复同名 ZIP 成员留 UNKNOWN）。历史 14 项不并入此次测试数、未重跑。无合格正式资料、Windows、本机、外发或实物定位结论；`evidence_binding=NOT_ASSESSED` 与门状态不改。
- **文献边界。** [本提交目录报告](../g2_observer_classification_20261216/CATALOGUE.md)与[阅读映射](../g2_observer_classification_20261216/READING.md)仅核归档声明、合法链接和候选顺位，不在干净检出重读或改写权威库。#329 Sayama 是此固定版本的候选提案，不宣布已分配/VERIFIED，也不据形态恢复、跨环输入或后继研究证明阿原的局部生产/功能或 G2。另行权威目录对账与本 Git 检出分列。

## 复现命令

Bash，Git 2.56.1、Python 3.12.16。实际取当时 `main` 后核固定提交；以下第一段直接钉全长 SHA，便于以后重跑。第二段仅静态代码；第三段只创建并清理合成临时夹具，不使用真实查档计划或电脑。

```bash
set -euo pipefail
W=$(mktemp -d "$PWD/clean-66762.XXXXXXXX")
SHA=667627be7260045fb6b96a2b2efe5378474b8352
P=experiments/r0/p1_capacity_p2
git init -q "$W/src"; cd "$W/src"
git remote add origin https://github.com/RinoPaw/yuan.git
git -c protocol.version=2 fetch --filter=blob:none --depth=2 --no-tags origin "$SHA"
git sparse-checkout init --no-cone
git sparse-checkout set --no-cone "/$P/"
git checkout --detach FETCH_HEAD
git rev-parse HEAD HEAD^ 'HEAD^{tree}' HEAD:"$P"
git ls-tree -r HEAD "$P" | wc -l
cd "$P"
```

```bash
set -euo pipefail
export GIT_OPTIONAL_LOCKS=0 GIT_NO_LAZY_FETCH=1
D=g2_observer_classification_20261216
test "$(git rev-parse HEAD)" = 667627be7260045fb6b96a2b2efe5378474b8352
test -z "$(git branch --show-current)"
test -z "$(git status --porcelain --untracked-files=all)"
test -z "$(git diff --name-only HEAD^ HEAD -- PROTOCOL.md calibration_v04/PROTOCOL.md engineering_v01/PROTOCOL.md G2_CANDIDATE_V01_FROZEN.md p2_closeout_review_20261216/leo_readonly.py)"
for d in p2_evidence_route_20261216 p2_bias_independence_20261216 p2_decision_audit_20261216 p2_review_20261216 p2_followup_20261216; do
    (cd "$d"; printf '%s ' "$d"; sha256sum -c --strict SHA256SUMS | wc -l)
done
sha256sum -c --strict p2_decision_20261216/SHA256SUMS | wc -l
for d in p2_first_hit_usage_20261216 p2_exact_review_20261216 p2_scope_and_sharpness_20261216 p2_evidence_boundaries_20261216 p2_evidence_owners_20261216 p2_receipt_and_tail_20261216 p2_minimal_close_20261216 p2_parent_intake_20261216 p2_precommit_and_receipt_20261216 p2_custody_and_runtime_20261216 p2_entry_decision_20261216 p2_gate_interpretation_20261216 p2_entry_signoff_20261216 p2_closeout_review_20261216 "$D"; do
    (cd "$d"; printf '%s ' "$d"; sha256sum -c --strict SHA256SUMS | wc -l; sha256sum SHA256SUMS)
done
awk '/^```python$/{f=1;next} /^```$/{f=0} f' "$D/TRANSFER.md" | python3 -I -B
test -z "$(git status --porcelain --untracked-files=all)"
python3 -I -B - <<'PY'
from pathlib import Path
import hashlib,re
d=Path("g2_observer_classification_20261216")
checker=Path("p2_closeout_review_20261216/leo_readonly.py")
assert hashlib.sha256(checker.read_bytes()).hexdigest()=="d3a1beb9416a0424713277acfba1580bb48caa3a67147661e3f67be184924ff0"
V={(x,y) for x in (0,1,3,4) for y in range(2)}|{(2,0)}
def count(cut):
    remaining=set(V)
    sizes=[]
    while remaining:
        p=remaining.pop()
        q=[p]
        size=1
        for x,y in q:
            for v in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
                if v in remaining and (not cut or (2,0) not in ((x,y),v)):
                    remaining.remove(v);q.append(v);size+=1
        sizes.append(size)
    return sorted(sizes)
assert count(False)==[9] and count(True)==[1,4,4] # two cyclic components, plus isolated bridge
birth=("test-instance","physical-role",1)
def endpoint(whole,late):
    if not whole: return "UNKNOWN"
    return int(late[:2]==birth[:2] and late[2]>birth[2])
assert endpoint(True,("old-instance","physical-role",4))==0
assert endpoint(True,("test-instance","physical-role",1))==0
assert endpoint(True,("test-instance","physical-role",4))==1
assert endpoint(False,("test-instance","physical-role",4))=="UNKNOWN"
assert "`execute=false`" in (d/"G2.md").read_text()
for f in d.glob("*.md"):
    for l in re.findall(r'\]\(([^)]+)\)',f.read_text()):
        assert l.startswith(("http","#")) or (f.parent/l.partition("#")[0]).exists(),(f,l)
print("symbolic sizes [9] vs [1,4,4]; older/same-ticket/later/unknown use; source pinned")
PY
test -z "$(git status --porcelain --untracked-files=all)"
```

```bash
TMPDIR=/tmp python3 -I -B g2_observer_classification_20261216/test_leo_extra.py p2_closeout_review_20261216/leo_readonly.py
test -z "$(git status --porcelain --untracked-files=all)"
```

## 本轮另行取证与停做边界

[现场目录/OCR 抽查](CATALOGUE.md)是独立于 Git 的只读／临时派生检验，不能算进 179 条散列。G2 对抗夹具和 G3 图例是候选或合成静态结论；文献 A 级表示核到一手正式版本，不给实验判级。无新实物、裁定或具体反例，继续停做 A 红队及旧数值重复审；本轮只复现用户指定的固定快照。没有已分配新号、实际 G1/G2 启动或 P2 签收。
