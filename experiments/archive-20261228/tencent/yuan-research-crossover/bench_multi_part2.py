import time
from bench_multi_agent_v2 import bench_pop, bench_mem

if __name__ == '__main__':
    bench_pop(32, 50, steps=240, seed=6082)
    for N in [10, 30, 50]:
        bench_pop(64, N, steps=240, seed=6064 + N)
    bench_mem(D=64, n_agents=20, steps=1000)
    print("DONE_PART2", flush=True)
