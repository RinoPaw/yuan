# 02e0925 独立干净检出｜15:42 批次

**P2 HOLD，R1–R4 空，A 无新输入停审。** 仅 Git、静态和纯合成夹具；不动或读正式 32，不执行实际计划、隔离、封存、G1/G2/G3 或正式索引，不改变旧安排、物理、旧 FAIL/PASS-COND 或阴性。

- **检出。** 新 Git 目录取当时 main，钉 `02e0925d923f8e2a0912c01428bc48fa831b1003` detached 稀疏检出 P2；父 `3200fca7820d3b2689b5159377a22c9a08af7949`、全仓树 `a002d89507446b836bef927ba74c0016901864c4`、P2 树 `0c1a6356e1fefda6abd0f1d36be30daec5ed4caf`，P2 403 跟踪文件，前后干净。旧 **223/223** ＋ [新组](../g2_sufficiency_g3_factorial_20261216/SHA256SUMS) **10/10** ＝ **233/233 清单项**，新清单 SHA-256 `af864ea1463e9833375e754f52f731f647f5f1ff4460a3a150a248179439bcaa`。仅新增 8 Markdown、2 Python、1 清单，冻结父/CAL/工程协议、G2 候选与旧 Leo 源件未变。不是全部 403 文件的科学证据核签。
- **[G2](../g2_sufficiency_g3_factorial_20261216/G2.md) 与[观察器](../g2_sufficiency_g3_factorial_20261216/OBSERVER.md)。** 字面夹具独立复算：同轨迹却换活化段、同入口却换已循环资源分别得 [1,0]，同票序的先验首次与后选成功段得 [0,1]；后一个是两个估计对象，不是两份物理史。标记三臂总体均值皆 1，仍可使机制差由 0 变 +2，不能用净量不变宣称标记无扰。观察器仍复现原生 `1/1/1` 对错接 `3/2/2`，15 对帧律；同 m=.20、q=.55 的合成端点签偏差为 [−.55,+.20]。它要求真实错判被审计的 Z 覆盖，不能拿“每帧总数正确”当证书，不能转成阿原偏差率或跨门判级。
- **[G3 析因](../g2_sufficiency_g3_factorial_20261216/G3.md) 9/9，零跳过。** 六种真值表的 I 逐项对上 −1、+1、0、0、0、−2；两种母型混合给同四臂均值 (0,1/2,1/2,1)、I=0，个体必要性仍不同。共同合法支持为空与范围未证不同，停于 NA_STRUCTURAL 或 BLOCKED；后续源票缺档留 UNKNOWN。读文档末句“五个模式”时按实际表/脚本六种理解：仅 Y、仅 S 分开，另有非单调 0110。只记文案差，不改旧字节。文献原静态抢占表也复现：Y/S 顺序交换不改四臂布尔终点，却改变实际源，撤备选后的产物不能补原史。没有测机制、原生末环或 G3 闭合。
- **[索引读取](../g2_sufficiency_g3_factorial_20261216/INDEX_QA.md) 6/6、Leo 旧补测 4/4，均零跳过。** 新索引测试脚本 SHA `e5ec1a9d3a378d2a3d6d2028ca96eda1248e67e8a5851f817c2bbdce85d463db`；析因脚本 SHA `ed5e7f4822d3fcd8cb06eb65ee830385ca8131964ff975716dcbdef3ddb08586`。索引在新建临时玩具文件上核旧句柄同代可读、请求最新或混代拒绝、回退字节同一不能更新请求代、读取权变化重验，以及质检完整与发布许可分立。不能推出实际服务权限或跨机可靠性。Leo 仅固定旧的四项合成补测，未重跑旧 14、未传实际计划、未查本机/Windows 或发送，不是真证物绑定。
- **OCR、A 与旧安排。** [上一批目录](../g2_sufficiency_g3_factorial_20261216/CATALOGUE.md)只核归档字节和“页 6 两项、页 9 一项、release=false”口径；不重跑 OCR、核或披露源页值，局部更正不提升整页。权威现场、旧安排的运行授权和变更另由原线程确认；本任务未操作安排、权限、真实索引或 A。无新增裁定、实际隔离原件、入口变化或可推翻旧判的具体反例。静态输出及哈希未见差异，唯上列文案差。

## 复现命令

Git 2.56.1、Python 3.12.16、Bash 5.2.37。实际取当时 main，再钉提交；下例直接取该完整号。第二、第三段从 P2 目录执行；临时写入只存在于纯合成测试。

```bash
set -euo pipefail
W=$(mktemp -d "$PWD/clean-02e0925.XXXXXXXX")
SHA=02e0925d923f8e2a0912c01428bc48fa831b1003
P=experiments/r0/p1_capacity_p2
git init -q "$W/src"; cd "$W/src"
git remote add origin https://github.com/RinoPaw/yuan.git
git -c protocol.version=2 fetch --filter=blob:none --depth=2 --no-tags origin "$SHA"
git sparse-checkout init --no-cone
git sparse-checkout set --no-cone "/$P/"
git checkout --detach FETCH_HEAD
git rev-parse HEAD HEAD^ 'HEAD^{tree}' HEAD:"$P"
git ls-tree -r HEAD "$P" | wc -l
git diff --name-status HEAD^ HEAD
cd "$P"
```

```bash
set -euo pipefail
export GIT_OPTIONAL_LOCKS=0 GIT_NO_LAZY_FETCH=1
D=g2_sufficiency_g3_factorial_20261216
test "$(git rev-parse HEAD)" = 02e0925d923f8e2a0912c01428bc48fa831b1003
test -z "$(git branch --show-current)"
test -z "$(git status --porcelain --untracked-files=all)"
test -z "$(git diff --name-only HEAD^ HEAD -- PROTOCOL.md calibration_v04/PROTOCOL.md engineering_v01/PROTOCOL.md G2_CANDIDATE_V01_FROZEN.md p2_closeout_review_20261216/leo_readonly.py g2_observer_classification_20261216/test_leo_extra.py)"
for d in p2_evidence_route_20261216 p2_bias_independence_20261216 p2_decision_audit_20261216 p2_review_20261216 p2_followup_20261216; do
    (cd "$d"; printf '%s ' "$d"; sha256sum -c --strict SHA256SUMS | wc -l)
done
sha256sum -c --strict p2_decision_20261216/SHA256SUMS | wc -l
for d in p2_first_hit_usage_20261216 p2_exact_review_20261216 p2_scope_and_sharpness_20261216 p2_evidence_boundaries_20261216 p2_evidence_owners_20261216 p2_receipt_and_tail_20261216 p2_minimal_close_20261216 p2_parent_intake_20261216 p2_precommit_and_receipt_20261216 p2_custody_and_runtime_20261216 p2_entry_decision_20261216 p2_gate_interpretation_20261216 p2_entry_signoff_20261216 p2_closeout_review_20261216 g2_observer_classification_20261216 g2_adversarial_g3_spec_20261216 g2_material_and_observer_20261216 g2_identification_g3_rehearsal_20261216 g2_midsegment_g3_scaffold_20261216 g2_threeproof_g3_ablation_20261216 "$D"; do
    (cd "$d"; printf '%s ' "$d"; sha256sum -c --strict SHA256SUMS | wc -l; sha256sum SHA256SUMS)
done
awk '/^```python$/{f=1;next} /^```$/{f=0} f' "$D/OBSERVER.md" | python3 -I -B
test -z "$(git status --porcelain --untracked-files=all)"
awk '/^~~~python$/{f=1;next} /^~~~$/{f=0} f' "$D/READING.md" | python3 -I -B
python3 -I -B - <<'PY'
from fractions import Fraction as F
from pathlib import Path
from itertools import product
import hashlib,re
D=Path("g2_sufficiency_g3_factorial_20261216")
# Compare endpoint meanings on explicitly stated hypothetical tickets, no physical kernel.
def start_for_x(cycle):
    opens=[(1,"x","fuel"),(2,"y","spont")]
    opens.append((4,cycle,"spont"))
    return max(row for row in opens if row[1]=="x")
assert [int(start_for_x(cycle)[2]=="fuel") for cycle in ("y","x")]==[1,0]
assert [int(feed!="f") for feed in ("g","f")]==[1,0] # which resource tag took the earlier recycle
H,h,s=10,5,6
assert [int(t<=H-h and 0<s-t<=h and t==5) for t in (1,5)]==[0,1]
untagged=(1,1); sham=(1,1); marked=(2,0)
assert set(F(sum(pair),2) for pair in (untagged,sham,marked))=={1}
assert (marked[0]-marked[1])-(untagged[0]-untagged[1])==2
patterns=((0,1,1,1),(0,0,0,1),(0,0,1,1),(0,1,0,1),(1,1,1,1),(0,1,1,0))
assert [d-c-b+a for a,b,c,d in patterns]==[-1,1,0,0,0,-2]
assert [[F(x+y,2) for x,y in zip(patterns[i],patterns[j])] for i,j in ((0,1),(2,3))]==[[0,F(1,2),F(1,2),1]]*2
m,u=F(1,5),F(11,20)
assert (-min(1-m,u),min(m,u))==(-F(11,20),F(1,5))
assert [F(2,5)-2*x for x in (F(1,5),0,F(1,25))]==[0,F(2,5),F(8,25)]
# Same Boolean results with different actual first eligible event.
for y,s in product((0,1),repeat=2):
    a={k for k,v in (("Y",y),("S",s)) if v}
    pair=[next((k for k in order if k in a),None) for order in ("YS","SY")]
    assert bool(pair[0])==bool(pair[1])==bool(y or s)
    if y and s: assert pair==["Y","S"]
for file,tokens in {
    "README.md":("R1–R4 空","A 无新输入停审","不占号"),
    "G2.md":("NA_STRUCTURAL","BLOCKED","STATIC_NEGATIVE","execute=false","全量真实"),
    "G3.md":("NA_STRUCTURAL","BLOCKED","UNKNOWN","A 无新输入停审","五个模式","0110"),
    "OBSERVER.md":("Ŵ≠W","NA_STRUCTURAL","停判"),
    "CATALOGUE.md":("2 项人工覆盖","1 项人工覆盖","release=false","16,616→16,616")
}.items():
    assert all(t in (D/file).read_text() for t in tokens),file
for file,want in [
    ("test_factorial.py","ed5e7f4822d3fcd8cb06eb65ee830385ca8131964ff975716dcbdef3ddb08586"),
    ("test_index_read_epoch.py","e5ec1a9d3a378d2a3d6d2028ca96eda1248e67e8a5851f817c2bbdce85d463db"),
]:
    assert hashlib.sha256((D/file).read_bytes()).hexdigest()==want,file
for file in D.glob("*.md"):
    for url in re.findall(r'\]\(([^)]+)\)',file.read_text()):
        assert url.startswith(("http","#")) or (file.parent/url.partition("#")[0]).exists(),(file,url)
print("segment, material and born-first toys; six factorial outcomes; signed bounds and ordered-source reading; archival correction roles: OK")
PY
test -z "$(git status --porcelain --untracked-files=all)"
```

```bash
set -euo pipefail
D=g2_sufficiency_g3_factorial_20261216
python3 -I -B "$D/test_factorial.py"
TMPDIR=/tmp python3 -I -B "$D/test_index_read_epoch.py"
TMPDIR=/tmp python3 -I -B g2_observer_classification_20261216/test_leo_extra.py p2_closeout_review_20261216/leo_readonly.py
test -z "$(git status --porcelain --untracked-files=all)"
```

本轮 [五个图注编号与三项覆盖原件](CATALOGUE.md) 另核，保持整页 HOLD；不能算作 233 条 Git 散列。文献原稿等级不升级正式判级，临时脚本通过不执行 native。继续停对 A、已验旧数值、无新增实物的旧回执同输入复算；只因真实新证件、裁定或新反例局部重开。
