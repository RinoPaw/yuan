# 冻结 L2 逐键对照如何复跑

从固定提交干净检出后，在本目录运行（GCC C++17、Python 3、NumPy、Python zstandard、CLI zstd，不禁用断言）。

    bash export_l2.sh ../lhidden /tmp/yuan-l2-native-clean
    (cd /tmp/yuan-l2-native-clean && sha256sum -c "$OLDPWD/NATIVE_L2_SHA256SUMS")
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B l2_oracle.py --native /tmp/yuan-l2-native-clean --out /tmp/yuan-l2-oracle-clean --emit --models A2 A A3
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B l2_roundoff.py --native /tmp/yuan-l2-native-clean --out /tmp/yuan-l2-oracle-clean
    python3 -B test_l2_oracle.py

输出原生/独立 Python 三模型压缩流，各含 56 字节原始记录；整个解压流约3.15GB，采用流式比较，不在 Git 存重复原始大二进制。不同压缩器版本的压缩哈希可能变化，原始解压哈希在各 oracle.json 与 L2_ROOT_STREAM_REPLAY.log 中。不同平台 exp 的原始末位可变，按协议原始门限判，同时保留差异逐键审核。不要跳过整数和合法性逐项比对，不能用统计样本替代。未使用任何随机种子。
