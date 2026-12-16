# 3d0af4b 干净检出复核：静态逐键、模板与整数证书

**范围**：固定提交 `3d0af4bc0c000ade4dd15ece3fd08c386b363ac2`；P2 子树 Git 对象 `f47076b8d13952d2975d06d812e7f51fda18333e`。全新空目录按对象 ID 浅取、稀疏检出、分离 HEAD，未复用工作树、二进制或既有输出。检出后、运行前和所有复核后的 `git status --porcelain`，均为空。软件环境：Linux x86_64，Git 2.56.1，GCC 14.2.0，glibc 2.41，Python 3.12.16，NumPy 2.3.5，SciPy 1.17.0，Python zstandard 0.25.0，CLI zstd 1.5.7；断言开启。

## 实测

|复核对象|新检出结果|断言或比对|
|---|---|---|
|原生 L2|A 679,127；A2 217,457；A3 1,801,825 个微观态，每态 276 个键；每模型 43,553 个宏观纤维|编译前 3 个头文件 SHA-256；输出清单 12/12 OK|
|L2 独立 Python|抽核扩展至静态逐键全量，合计 744,760,884 键：56,339,728 个合法有向键，688,421,156 个非法或关闭键|三模型状态表、键表、解压记录流逐字节相同。每条 56 字节；状态×键全集及合法子集相同确定非法补集。19 个字段破坏与漏/增键测试都能判出；端口夹具通过|
|模板|L3/L8 三模型，48 个槽行、6 个星行，624/624 整数字段一致；33,974,641 次原生询问，5,499,752 个合法事件逐个逆向恢复，1,891,200 个外点能量基项|C++ 实测和 Python 组合核算各自逐字节匹配归档；最大 LDB 残差 4.441e−16 以下|
|整数谱证书|18 个非平凡端口纤维检测；每模型 5 个约化块（其中一块计两份，维数和依次 A2 10,000、A3 10,000、A 23,072）；最小整数余量分子 34,686,300,941,730，分母 2^60|三种理想 L2 EQ 核均严格 γ > 41/96768，证书日志逐字节匹配|
|谱映射|43,072 项质量界，260,096 项电导界|全数通过，映射日志逐字节匹配|

双浴的功、接受率、转移概率同在每条记录中。标量对照三份差异清单均为空，向量指数函数的 30,756 个键×浴浮点尾差保留为舍入诊断。此处复核的是既有静态证据的可重复性，不构成新样本、原生抽样器混合证明或对工程执行先后顺序的追认。未运行 CAL、P2-E、G1/G2 或任何种子，未改动物理或历史判级，不签总门。

## 命令

以下将实际并行的独立作业顺排，`W` 为本轮全新的绝对目录。需 Bash；输入固定在工作树，输出全部在工作树外。

```bash
set -euo pipefail
W=$(mktemp -d)
cd "$W"
git init -q src
cd src
git remote add origin https://github.com/RinoPaw/yuan.git
sha=3d0af4bc0c000ade4dd15ece3fd08c386b363ac2
git -c protocol.version=2 fetch --filter=blob:none --depth=1 --no-tags origin "$sha"
git sparse-checkout init --no-cone
git sparse-checkout set --no-cone /experiments/r0/p1_capacity_p2/
git checkout --detach FETCH_HEAD
test "$(git rev-parse HEAD)" = "$sha"
test -z "$(git status --porcelain)"
cd experiments/r0/p1_capacity_p2
(
  cd l2_crosscheck_20261216
  bash export_l2.sh ../lhidden "$W/native" >"$W/native.log"
  (cd "$W/native" && sha256sum -c "$OLDPWD/NATIVE_L2_SHA256SUMS") | tee "$W/native-sha.log"
  export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
  python3 -B test_l2_oracle.py | tee "$W/selftest.log"
  python3 -Bu l2_oracle.py --native "$W/native" --out "$W/oracle" --emit --models A2 A A3 >"$W/audit.log"
  for m in A A2 A3; do
    cmp "$W/native/$m.states" "$W/oracle/$m.python.states"
    cmp "$W/native/$m.keys" "$W/oracle/$m.python.keys"
    cmp <(zstd -qdc "$W/native/$m.records.zst") <(zstd -qdc "$W/oracle/$m.python.records.zst")
    cmp "$m.oracle.json" "$W/oracle/$m.oracle.json"
    test ! -s "$W/oracle/$m.diff.jsonl"
  done
  cmp selftest.log "$W/selftest.log"
  cmp audit.log "$W/audit.log"
  python3 -B l2_roundoff.py --native "$W/native" --out "$W/oracle" >"$W/roundoff.log"
  cmp roundoff.log "$W/roundoff.log"
  for m in A A2 A3; do
    cmp "$m.roundoff.json" "$W/oracle/$m.roundoff.json"
    cmp "$m.roundoff_classes.csv" "$W/oracle/$m.roundoff_classes.csv"
  done
)
D=l3_l8_template_20261216
g++ -std=c++17 -Wall -Wextra -Werror -O3 -I lhidden "$D/template_read_domain.cpp" -o "$W/templates"
"$W/templates" >"$W/templates.txt"
python3 -B "$D/check_template_counts.py" "$W/templates.txt" >"$W/census.txt"
cmp "$D/template_read_domain.txt" "$W/templates.txt"
cmp "$D/template_census_check.txt" "$W/census.txt"
sha256sum -c EQ_FULL_CERT_SHA256SUMS
OPENBLAS_NUM_THREADS=4 OMP_NUM_THREADS=4 python3 -Bu finite_gap.py >"$W/gap.log"
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -Bu crosscheck_gap_edges.py >"$W/map.log"
cmp EQ_FULL_CERT_REPRO.log "$W/gap.log"
cmp EQ_FULL_MAPPING_REPRO.log "$W/map.log"
test -z "$(git status --porcelain)"
(cd "$W" && sha256sum audit.log roundoff.log templates.txt census.txt gap.log map.log)
```

## 复算输出 SHA-256

跨平台时先核状态、键、整数与浮点误差，再核压缩器、数学库和报告中的环境字符串。字节对照仅陈述本机结果。详细原始日志见上述固定提交中逐一比对的同名或对应文件。

```text
086be5cf0971f892887a0f52aeb625e95621dc7e57c594f39ebd42dc7caf11b5  audit.log
3d266c6b6a35b8cc2e81cc718f541803cf3340c6fda28930c24fd6a34326e600  roundoff.log
c7851013956a59cd0bf84f78035d1e3f51819cdd74cec932a185ecd03edaabd8  templates.txt
43cad7c3e6eab88a69d1f92bffbd3ed30f89d8a4f9e92aaa124f9c96bc10927d  census.txt
68b2396a243e3f55c9dfabdaa22e87f9a5721536c0f620eda06d5ee6bbc06343  gap.log
1a14a6e4ae45bdfacb2117c49721d09d49b73c87f1eedad345da0b2b99a239b4  map.log
```
