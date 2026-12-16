# ec8a566 独立干净检出｜13:43 批次

**P2 HOLD。** 只读核验固定版本及既有获准原包；父入口、实际封存和签收授权仍待裁，R1–R4 在档空。未发种、未编译、未跑旧或新动力学；正式 32、物理、旧 FAIL/PASS-COND 和阴性不动。

- **检出与散列。** 云端从新建 Git 目录抓完整提交 `ec8a5665dc6d50075a1e7146dbfa0c1585472056`，detached 稀疏取 P2。父 `e19abc7a71ffc97d9fec7e7378ab10af11d3479b`，全仓树 `d515b11cf69e44c836fb73b8782f1e4d8ce0ee31`、P2 树 `743b0405aec0c1337709244ca3cce1b20a7978c8`。P2 295 个跟踪文件，工作区前后干净。旧十五组 **127/127**＋[新组](../p2_custody_and_runtime_20261216/SHA256SUMS) **9/9**＝**136/136 清单条目**，新清单自身 SHA-256 `1a5984432cb128dca9e1b3fcaf421d0d08681de3c5d3b92a62904534b011026c`。只增 9 份 Markdown 和 1 份清单，父/CAL/工程协议无变。
- **[历史 48 槽](../p2_custody_and_runtime_20261216/FREEZE.md)。** 静态断言复跑：六格各八位置，已有号表与 48 条旧物理路径吻合，与所查旧 L2、观察器、CAL 及明确排除的开发号无交集。限所核档案；未核受保护 32 的成员集合，也未找到该集合的零交集独立回执。不把旧 48 槽、符号 payload 或哈希冒充新实际载荷/先验封存/全域查重或复用授权。晚撞号仍停而不递补；本轮无执行票。
- **[RNG 四锁与原包](../p2_custody_and_runtime_20261216/E4.md)。** 独立在既有工程原 tar 只读核 SHA、227 普通件；48 份 E4 `.physical` 共 64,720,710 B 对应 v2 指纹 48/48，无 E4 `.trace`。9,648 行的 t 阶梯及 43+313 字段形状均符；48 个 t=0 初始空态、312 个 MT 状态字和游标 312 核对成功。只核初始化整数递推，不 twist、抽样或重演轨迹。原档没有历史可执行构建绑定、实际 C++ 映射与数值语义的闭合证据、逐票/逐角色耗字或完整接受流；入口态证据不替其他三锁、独立正序授权或拒绝史原件。
- **[ZIP 与时间](../p2_custody_and_runtime_20261216/CLOUD_CUSTODY.md)。** 同批另用云端获准副本比对三 ZIP 整包、A/EQ 5 个目标成员和 CAL 的清单/启动日志字节。另以项目库按精确文件名查元数据，A/EQ 原包、CAL 原包、派生 LU 包登记时间分别为 **2026-12-15 23:39:32.384967 UTC、2026-12-16 01:04:09.390132 UTC、02:47:48.091899 UTC**，均标模型生成。当次 CAL 清单写冻结 `01:02:58.663014+00:00`；ZIP 的 `launch.log` 条目显示 `01:03:20`，无独立 UTC 时间锚，日志正文未见可验 ISO UTC 启动戳。入库时点、包内时间与实际首提议/原作业身份和事前确认是不同证据。[持有人线索](../p2_custody_and_runtime_20261216/SOURCES.md) 不指认原操作者，本轮未联系持有人或补签。
- **[Provenance](../p2_custody_and_runtime_20261216/READING.md)。** 多项式的小例复算出共同派生 `b²m²`；撤掉共同映射 m 只剩 `b²ar`。两份记录若都靠 m，不能凭一致认作独立接受证据。完全共模的玩具概率仍为 1/10，1/100 需另有独立性；均非阿原误差估计。正向无见证还缺覆盖/连续性原件，不签真零或 G2。
- **外库另证。** 检出的[既有目录记录](../p2_custody_and_runtime_20261216/CATALOGUE.md)只证保存的记录字节。另按[本轮权威库抽核](CATALOGUE.md)实查 `quick_check=ok`，#328 v3 PDF SHA-256 `ae96057582c0543b12e1bbe2034424c07c0c0bb012dd74e59f20c6da399cdf86`，正文 `text:"trace equivalence"` 命中 20；#298 PENDING，#323–328 VERIFIED。命中数不作论文结论或试验通过。

## 复现命令

Git 2.56.1、Python 3.12.16，Bash 依次运行。前两段只查固定 Git 与已存历史开发清单/纸面例，不读取正式号或任何私库。

```bash
set -euo pipefail
W=$(mktemp -d "$PWD/clean-ec8a5.XXXXXXXX")
SHA=ec8a5665dc6d50075a1e7146dbfa0c1585472056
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
D=p2_custody_and_runtime_20261216
test "$(git rev-parse HEAD)" = ec8a5665dc6d50075a1e7146dbfa0c1585472056
test -z "$(git branch --show-current)"
test -z "$(git status --porcelain --untracked-files=all)"
test -z "$(git diff --name-only HEAD^ HEAD -- PROTOCOL.md calibration_v04/PROTOCOL.md engineering_v01/PROTOCOL.md)"
for d in p2_evidence_route_20261216 p2_bias_independence_20261216 p2_decision_audit_20261216 p2_review_20261216 p2_followup_20261216; do
    (cd "$d"; printf '%s ' "$d"; sha256sum -c --strict SHA256SUMS | wc -l)
done
sha256sum -c --strict p2_decision_20261216/SHA256SUMS | wc -l
for d in p2_first_hit_usage_20261216 p2_exact_review_20261216 p2_scope_and_sharpness_20261216 p2_evidence_boundaries_20261216 p2_evidence_owners_20261216 p2_receipt_and_tail_20261216 p2_minimal_close_20261216 p2_parent_intake_20261216 p2_precommit_and_receipt_20261216 "$D"; do
    (cd "$d"; printf '%s ' "$d"; sha256sum -c --strict SHA256SUMS | wc -l; sha256sum SHA256SUMS)
done
awk '/^```python$/{f=1;next} /^```$/{f=0} f' "$D/FREEZE.md" | python3 -I -B
awk '/^~~~python$/{f=1;next} /^~~~$/{f=0} f' "$D/READING.md" | python3 -I -B
test -z "$(git status --porcelain --untracked-files=all)"
```

可选原包核查仅供已有读权的审计方：分别将 EQ_ZIP、CAL_ZIP、LU_ZIP、E4_TAR 指向已授权原包，仍在同一 P2 目录。只读取字节和元数据，不解包写盘、不还原 RNG 运行态、不读取工程日志中的私有内容；启动/库入库时间的证据来源另行判断。

```bash
exec 3<"$EQ_ZIP" 4<"$CAL_ZIP" 5<"$LU_ZIP" 6<"$E4_TAR"
python3 -I -B - <<'PY'
from hashlib import file_digest,sha256
from pathlib import Path
from tarfile import open as open_tar
from zipfile import ZipFile
import json,re

hashes=(
    "f54941f7e84a7168190b9e7fbb9b4616ca3d7e9c89e5e35ee8d31ca8e75ced19",
    "92f649d522c1085c76ec3f3090df7881be8170dd3d770a1f59fecc40b504191f",
    "cbb84088876c6734b2e90465e1ed1b17ff725ac9e11604d61128e5958ea059ba",
    "74299a3cf18c4323f6edbf75f42a7202114639be3322f4bc83b6b4f14eede55b",
)
for fd,want in enumerate(hashes,3):
    with open(fd,"rb",closefd=False) as f:
        assert file_digest(f,"sha256").hexdigest()==want
        f.seek(0)
with open(4,"rb",closefd=False) as f, ZipFile(f) as z:
    raw=z.read("calibration/RUN_MANIFEST.json")
    log=z.read("calibration/launch.log")
    assert sha256(raw).hexdigest()=="d0276a912ed9c08a1275aa33929bd489ace6f5d28198d7beb2c217b2d335df24"
    assert sha256(log).hexdigest()=="721e0cb6d9763395f8efb943ff92016397b7cc6f3678ce435e0091a65530e7f9"
    assert not re.search(rb"20[0-9]{2}-[0-9]{2}-[0-9]{2}T[0-9:.]+(?:Z|[+-][0-9]{2}:[0-9]{2})",log)
    print(json.loads(raw)["utc_frozen_before_random"],z.getinfo("calibration/launch.log").date_time)
raw=Path("native_engineering_20261216/v2/RAW_OUTPUT_SHA256SUMS").read_text().splitlines()
want={m[2]:m[1] for x in raw if (m:=re.fullmatch(r"([0-9a-f]{64})  (e4/a[0-5]_[0-7]\.physical)",x))}
old=json.loads(Path("RUN_MANIFEST.json").read_text())["seeds"]["L8"]
seen=set(); files=rows=total=0
with open(6,"rb",closefd=False) as file, open_tar(fileobj=file,mode="r|gz") as archive:
    for f in archive:
        if not f.isfile(): continue
        files+=1
        assert not re.search(r"(?:^|/)e4/.*\.trace$",f.name)
        m=re.search(r"(?:^|/)(e4/a([0-5])_([0-7])\.physical)$",f.name)
        if not m: continue
        assert m[1] not in seen
        seen.add(m[1])
        h=sha256()
        for j,line in enumerate(archive.extractfile(f)):
            h.update(line); rows+=1; total+=len(line)
            fields=line.split()
            assert int(fields[0])==j*5000 and len(fields)==43+313
            if j==0:
                assert set(fields[2:42])=={b"0"} and fields[42]==b"1469598103934665603"
                word=old[8*int(m[2])+int(m[3])]
                for i,v in enumerate(fields[43:355]):
                    assert int(v)==word
                    word=(6364136223846793005*(word^(word>>62))+i+1)%(1<<64)
                assert fields[-1]==b"312"
        assert j==200 and h.hexdigest()==want[m[1]]
assert files==227 and rows==9648 and len(seen)==48 and total==64_720_710 and seen==set(want)
print(files,rows,len(seen),total,"E4 traces absent; starting RNG only")
PY
exec 3<&- 4<&- 5<&- 6<&-
test -z "$(git status --porcelain --untracked-files=all)"
```
