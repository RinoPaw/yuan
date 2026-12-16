# e70c926 干净检出：四份输出相同，签收资格不变

**复核对象**：`e70c926375f97d0bd9dcc041df1f3eadba247875`，根树 `c96229d892807a299ac589a791af2e940330cb57`，P2 子树 `504e6a45f00fd188f1ec33527dd08129378b5908`。新建 Git 库、浅取指定提交、detached HEAD、完整检出 P2 子树。基线另用已核的 `e42f0f9` 检出。两份工作树复核前后均干净。Git 2.56.1，Python 3.12.16，NumPy 2.3.5，SciPy 1.17.0，默认断言开启。只复算既有数据，未运行求解器、采样器或新动力学，未调用正式种子。

## 结果与差异

- **A/EQ**：[配对结果](eq_lu_candidate_20261216/pair.json)逐字节复现。原数值包 37/37；已存向量与初次 LU 日志 27/27 个顶层字段相同，与 CG 重试相差 15 个。补表三项中仅 `grid_L1` 不同（重算 3.9959147184894347e−13，原表 4.6231016121250587e−14）；不能据此断定原表使用了 CG 向量。实际保存解额外对数诊断 2.8368418725222e−12 仍为 FLAG。结果只验证候选与错配均可复现。
- **E4**：[48 份物理文件](e4_interval_20261216/CHECK.log)与 v2 指纹一致；9,648 个检查点形成 9,600 段，所有段通过整数**必要条件**检查。从计数差分得 5,617,209 次接受，9,449 段有端点差分抵消；2,575 个含槽 5 的区间中，2,574 个在区域投影下仍有多种符号拆分。无一段有逐接受键流可供重放。另核[旧档重放](engineering_order_20261216/SAVED_ORDER.log)：78/78 项输出对齐，E3 ON 61,158 次接受、126 行哈希与 6 对物理/接受日志一致；E4 只核检查点和汇总。
- **登记勘误**：[复查日志](acceptance_20261216/REGISTER_RECHECK.log)与本轮输出相同。原 39 项、签收目录 9 项、补引 11 项、外层 1 项分组核对；本轮所验 `P2_HOLD_1044_SHA256SUMS` 17/17（与前述清单有重叠，不相加）。三模型接受率/转移率尾差分别 ≤5.552e−17、≤4.337e−19；另九组日志上界成立。基线 124 件加四 ZIP 和一 tar 共 943 件中，早期 `run_cal.sh` 原件 0 命中，末版 1 命中，末版源 13/13、清单输入 5/5；结论只限该范围。
- **跨版本差异**：按 Git blob 逐个核对 e42 的 124 件与 e70 的 141 件，新增 17、仅改签收表、无删除。旧 `F36_SIGNOFF_AUDIT.md` 的七锚在 e42 全符，套在 e70 会有且仅有表自身一处变化（`30ba751728b0…` → `9d02dc4f1f21…`）。这是已登记的修订，勿用过期锚验新版。新表内 24 个 SHA-256 前缀各指向唯一**内容**，九个相对链接均存在。特别注意 `d75fdf846d25…` 在 v1、v2 两个 `audit.log` 同值，仅凭它无法确定版本，应绑定路径、源码、批次和输出清单。

## 判级措辞复审

逐行对照[签收表](acceptance_20261216/P2_SIGNOFF_MATRIX.md)、[父文本](PROTOCOL.md) §§8、10、12、13 与 [E v0.1](engineering_v01/PROTOCOL.md) §§1、3–5。**未见将候选或回归写为正式签收。** 需要连同右栏读取：

1. 父清单未判定；P2-1、1B、5 的“技术核对符合”分别限于指定核、合法起态局部读域、正支持图。未证明历史事前顺序或有限时间混合。
2. P2-2 “原口径数值在阈内”限于理论 Gibbs 的通道检验和所列数值量，不能据此认可 LU/CG 混用链或抹掉额外 FLAG。旧 FAIL、参考批 PASS-COND 保留；理想核谱证书不签随机实现。
3. “E3 全过 → P2-4/E4”是前置条件，不能当作历史事实。v2 两行均明列回归与未签收。已有日志里的 `REFERENCE_PASS` 也不替代外部前置。E4 正逆逐事件在线检查与保存快照的独立复算须分开；不从 §5 的总档名目自行添加旧 FAIL 或豁免。

因此四份输出 `cmp` 均为 0，新增重放差异 0，保留已知问题。**P2 HOLD**。复现脚本一致性不等同独立证明脚本无误，不补授权、冻结和原始时间证据。

## 复核命令

Bash。外部变量用绝对路径：`BASE_P2` 指 [e42 的干净检出](E42F0F9_CLEAN_REPRO_20261216.md) 中 P2 子目录；`EQZIP/OLDZIP/CALZIP/EZIP/RAW` 对应[签收表末尾五件原包](acceptance_20261216/P2_SIGNOFF_MATRIX.md)按表序，脚本校验全包指纹。只读取私有包，不执行包内程序。输出留在树外。

```bash
set -euo pipefail
export LC_ALL=C
SHA=e70c926375f97d0bd9dcc041df1f3eadba247875
P=experiments/r0/p1_capacity_p2
W=$(mktemp -d "$PWD/clean-e70.XXXXXXXX")
git init -q "$W/src"
cd "$W/src"
git remote add origin https://github.com/RinoPaw/yuan.git
git -c protocol.version=2 fetch --filter=blob:none --depth=1 --no-tags origin "$SHA"
git sparse-checkout init --no-cone
git sparse-checkout set --no-cone "/$P/"
git checkout --detach FETCH_HEAD
test "$(git rev-parse HEAD)" = "$SHA"
test -z "$(git branch --show-current)"
test "$(git -C "$BASE_P2" rev-parse HEAD)" = e42f0f9ca21e86438b16a5bd6256f94d63fc6d44
test "$(git -C "$BASE_P2" rev-parse HEAD:"$P")" = a5125e1338cfad19a81998126d3cb56c9a6af993
cd "$W/src/$P"
test -z "$(git status --porcelain)"
test -z "$(git -C "$BASE_P2" status --porcelain)"
git rev-parse HEAD HEAD^{tree} HEAD:"$P"
git -C "$BASE_P2" rev-parse HEAD HEAD:"$P"
sha256sum -c P2_HOLD_1044_SHA256SUMS > "$W/hold.log"
sha256sum -c acceptance_20261216/EVIDENCE_SHA256SUMS > "$W/baseline.log"
test "$(grep -c ': OK$' "$W/hold.log")" -eq 17
test "$(grep -c ': OK$' "$W/baseline.log")" -eq 39
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B eq_lu_candidate_20261216/pair_lu.py "$EQZIP" > "$W/pair.json"
cmp "$W/pair.json" eq_lu_candidate_20261216/pair.json
python3 -B e4_interval_20261216/check_intervals.py "$PWD" "$RAW" > "$W/interval.log"
cmp "$W/interval.log" e4_interval_20261216/CHECK.log
python3 -B acceptance_20261216/verify_signoff_register.py "$BASE_P2" "$EQZIP" "$OLDZIP" "$CALZIP" "$EZIP" "$RAW" > "$W/register.log"
cmp "$W/register.log" acceptance_20261216/REGISTER_RECHECK.log
sha256sum "$W/"{pair.json,interval.log,register.log,hold.log,baseline.log}
python3 -B engineering_order_20261216/verify_saved_order.py "$PWD" "$RAW" | tee >(sha256sum >&2) | cmp - engineering_order_20261216/SAVED_ORDER.log
test -z "$(git status --porcelain)"
test -z "$(git -C "$BASE_P2" status --porcelain)"
```

输出 SHA-256：

```text
40799e103b4ea85310f63f99c1e0bbb8a8b92d755c509a03ec422a00d3815a24  pair.json
93953b8d9ddf42b5a39c7d8cc97df315cbcac7a52d42f3cd5de7ee9556d1f50e  interval.log
90eca69e1a68bece7b64bef2e9529d8972db0745879023994f348a696c456fd4  register.log
9fe01e1871a4cebb92aadf39d3670ef2185fd310e4e88292404e96c29c1d749f  旧档重放 stdout
7c84a3006fd1d972d955f1f2c1fe286275aafd341814caefab479eef90911a07  hold.log
d8b875e68eb450fd054aebd433f9585002856c3f62301b3c3b5cbc54ae3b6357  baseline.log
```

附：从上述工作目录独立比对两棵子树、签收表引用及旧锚。此检查限定这两个提交。

```bash
python3 -B - "$BASE_P2" <<'PY'
from pathlib import Path
from hashlib import sha1,sha256
from subprocess import check_output
import re,sys
def tree(d):
    out={}
    for line in check_output(['git','-C',str(d),'ls-tree','-rz','HEAD','.']).split(b'\0'):
        if not line: continue
        meta,key=line.split(b'\t',1)
        fn=key.decode()
        b=(d/fn).read_bytes()
        assert sha1(b'blob %d\0'%len(b)+b).hexdigest()==meta.split()[2].decode()
        out[fn]=sha256(b).hexdigest()
    return out
a,b=tree(Path(sys.argv[1])),tree(Path('.'))
m='P2_HOLD_1044_SHA256SUMS'
r='acceptance_20261216/P2_SIGNOFF_MATRIX.md'
assert (len(a),len(b))==(124,141) and a.keys()<=b.keys()
assert {p for p in a if a[p]!=b[p]}=={r}
assert {p for p in b if a.get(p)!=b[p]}=={m}|{x.split('  ',1)[1] for x in Path(m).read_text().splitlines()}
s=Path(r).read_text()
refs=re.findall(r'\(([a-f0-9]{12})\)',s.split('## 登记勘误')[0])
links=re.findall(r'\]\(([^)]*)\)',s)
assert len(refs)==24 and all(len({z for z in b.values() if z.startswith(h)})==1 for h in refs)
assert len(links)==9 and all((Path(r).parent/k).is_file() for k in links)
old=re.findall(r'^([a-f0-9]{64})  (acceptance_20261216/\S+)$',Path('F36_SIGNOFF_AUDIT.md').read_text(),re.M)
assert len(old)==7 and all(a[k]==h for h,k in old) and {k for h,k in old if b[k]!=h}=={r}
print('blobs 124/141; added 17 edited 1; table digest prefixes 24; links 9; f36 old anchors differ only at matrix')
PY
```
