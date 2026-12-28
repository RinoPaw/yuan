"""共享字典内存实测：独立 N 份 vs 共享 1 份。"""
import os
import sys

import numpy as np


def rss():
    try:
        import psutil
        return psutil.Process(os.getpid()).memory_info().rss / 1048576.0, \
               psutil.Process(os.getpid()).memory_info().peak_wset / 1048576.0 \
               if hasattr(psutil.Process(os.getpid()).memory_info(), 'peak_wset') \
               else psutil.Process(os.getpid()).memory_info().rss / 1048576.0
    except Exception:
        import resource
        v = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0
        return v, v


def main():
    mode = sys.argv[1]
    D = int(sys.argv[2]); N = int(sys.argv[3])
    from yuan_minimal_v2 import DictOnlineBaseline, d2_expr_library

    r0, _ = rss()
    if mode == 'indep':
        agents = [DictOnlineBaseline(D, depth=2) for _ in range(N)]
    elif mode == 'shared':
        # 共享同一份只读字典
        shared_lib = d2_expr_library(D)
        agents = []
        for _ in range(N):
            a = DictOnlineBaseline(D, depth=2)
            a.lib = shared_lib          # 替换为共享引用（原私有列表随即被 GC）
            agents.append(a)
    else:
        raise SystemExit('mode?')
    r1, _ = rss()
    print(f"{mode} D={D} N={N} delta={r1-r0:.2f}MB  lib_len={len(agents[0].lib)} "
          f"  lib_is_shared={len({id(a.lib) for a in agents})==1}", flush=True)


if __name__ == '__main__':
    main()
