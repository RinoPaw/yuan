# WATCH-0541｜S1 沙盒接入一个原生可逆反应

冻结源码 `f4d55bc429a96fc594dcaa0be78eef775bc9134e`（`native_pair.cpp`），只接 L-hidden 原生槽 3 的 `P+F ⇄ A+W`。原生三份头文件内容逐字核与 `55a97a2` 一致。规则与无种子判据见源码头；编译 `g++ -std=c++17 -O2 -Wall -Wextra experiments/sandbox/s1-rate-fixture/native_pair.cpp -o s1-pair`，g++ 14.2.0，执行 `./s1-pair` 退出 0。

```text
8x8 EQ changed=2 spectators=6 dE=-4 dK=0 roundtrip=PASS
8x8 DRIVE changed=2 spectators=6 dE=-4 dK=0 roundtrip=PASS
32x32 EQ changed=2 spectators=6 dE=-4 dK=0 roundtrip=PASS
32x32 DRIVE changed=2 spectators=6 dE=-4 dK=0 roundtrip=PASS
```

每个格点尺度与浴标号，直接调用原核正向/逆向提议，把其目标实际赋给沙盒状态；两格材料写回，含非空哨兵在内 6 格邻域旁观位及其他所有格、所有边不变，库存守恒，逆向恢复完整初态。原核成对权重、ΔE/ΔK 反号和 log(p+/p−)=−z 断言通过；该槽两浴直接功为 0，不是 DRIVE 与 EQ 通量对比。本轮走的是确定性具名写入，不随机受理或采样、不触发候选催化律，也不宣称空间动力学跑通。

反应接线已跑；目前没有事件时钟、实收入料/出料或随机时序，S2 尚未接空间。下一步按现行审批边界，接公共时钟及单条既有外浴进出，核每步物料账；候选催化与新外浴物理须已授权才启。未动底层/正式种子，搜索未跑、P2/G1/A1 未升级。
