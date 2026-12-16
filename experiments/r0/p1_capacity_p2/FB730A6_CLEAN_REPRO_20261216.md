# fb730a6 复现核对及脚手架修复

独立执行器实测 Git 稀疏干净检出，目标 fb730a6e998ae12fda1aa458745bfe0a1c019e70，前后 git status --porcelain 均空。原归档上级说明用于 v1；直接在 v2 目录运行缺 lhidden 和三个上级脚本，直接 SHA 清单缺6/8项；Git 三个头文件与原测试快照只差一个末尾 LF。保留原冻结清单，新脚手架只在一次性副本按哈希核对并补该 LF，不改仓内头文件。

独立第一遍固定检出：
    git init -q yuan
    cd yuan
    git remote add origin https://github.com/RinoPaw/yuan.git
    git -c protocol.version=2 fetch --filter=blob:none --depth=1 --no-tags origin fb730a6e998ae12fda1aa458745bfe0a1c019e70
    git sparse-checkout init --no-cone
    git sparse-checkout set --no-cone /experiments/r0/p1_capacity_p2/
    git checkout --detach FETCH_HEAD

复制原生头、上级脚本、v2适配器和参考头及两份哈希清单到空目录。GCC 14.2、Python 3.12，断言保持开启。实际关键命令：
    g++ -std=c++17 -O3 -I . native_l8_run.cpp -o l8_run
    g++ -std=c++17 -O3 -I . test_bound_neighbor.cpp -o test_bound_neighbor
    ./test_bound_neighbor
    bash run_native_engineering.sh >run.log
    python3 audit_snapshots.py >audit.log
    sha256sum -c RAW_OUTPUT_SHA256SUMS

带边邻居368项/212合法全过；E3六对、252快照及六次独立回放通过；E4 48×1M，9648点重算通过。接受5617209，出生161158，消失159476。78个原始输出文件集合与 SHA 均一致，E4 汇总、审计日志逐字节相同，68个 stderr 为空。旧归档 v2 工程日志最后一行来自额外的 v1 对照，本轮没再跑 v1，不要求脚本自行生成此行。

新增脚手架从当前归档目录运行：
    bash experiments/r0/p1_capacity_p2/native_engineering_20261216/reproduce_native_engineering.sh --engineering

主线程也从同一固定提交的 Git 对象解包到另一个空目录，带脚手架跑 --engineering；78项、审计日志和汇总再一致。复跑只用工程预留种子，无 G1/G2 或正式32种子。跨标准库 RNG 映射可能令字节比较不同；遇此需先报工具链与首差，不取消原对照。
