# 1251｜Stringmol 导出闸与替代 3→2 结果

## 2017 参照停于种类级证据

固定作者 tag 0.2.3.3。只读源码；未加载试次、未改导出、未推断作者环境或矩阵字节。

- [Trial 1 入口与循环](https://github.com/uoy-research/stringmol/blob/ed5dffcc59a655142e35c8d4684ee3d4a5b227d4/src/stringmol.cpp#L2745-L2750)：进入 SmPm_AlifeXII；[主循环](https://github.com/uoy-research/stringmol/blob/ed5dffcc59a655142e35c8d4684ee3d4a5b227d4/src/stringmol.cpp#L673-L710) 初始化 popdy 文件并按 1,000 步输出计数，日志含步数、能量和突变率等。可作定窗的种类计数与轨迹摘要。
- [可选祖先输出](https://github.com/uoy-research/stringmol/blob/ed5dffcc59a655142e35c8d4684ee3d4a5b227d4/src/stringmol.cpp#L713-L754) 经 DO_ANCESTRY 编译条件与采点/epoch 控制。[种类 CSV](https://github.com/uoy-research/stringmol/blob/ed5dffcc59a655142e35c8d4684ee3d4a5b227d4/src/SMspp.cpp#L198-L223) 有产物种类、主动/被动父种类、该亲缘组合计数 n、种类时间戳、序列等；可核种类级父子关系。[update_lineage](https://github.com/uoy-research/stringmol/blob/ed5dffcc59a655142e35c8d4684ee3d4a5b227d4/src/stringPM.cpp#L3805-L3876) 按序列匹配归入种类，重复序列不自动获得单独出生事件。可见父种类，不能把主动父种类当成具体表达器 ID。
- 缺连续的实例出生/绑定/释放/退出、逐次实际执行及源对象 ID，不能把某个新 E 产 C、该 C 复制 G'、后续实际读 G' 串为同一条已证路径。[合成验收](SYNTHETIC-HANDOFF-CHECK.md)在此判未知。缺原运行环境与矩阵出处，也不凭猜测重启旧二进制。仅在可核运行原件和可信事件接口到位时重开。

## 替代线：证实固定代谢参照存在无种的吸引域

基于仓内 [Piedrafita 参照的原方程](../../r0/mr_reference_2010/replicate.py#L5-L18)，不重跑旧实验。以前无种原点已知不动；这里再判定任意方向的小扰动，而非仅某一种播种阈值。对全零状态线性化，按 (e,f) → (a,b,c,h) → (g,z) 分块，块下三角：

- (e,f) 块为 [[−2,1],[1,−1.1]]，迹 −3.1、行列式 1.2，稳定。
- (a,b,c,h) 块为内部正向转移网络，列和为 (−d,0,0,0)；b、c、h 都有正速率路径到受损耗的 a。在 d>0 时，该有限连续时间漏失网络从任一态最终以概率一被吸收，因此各特征值实部严格为负。
- (g,z) 块为 −dI，因 z·g、a·g、a·z 在零点没有线性项。

故对冻结外供与反应律任意 d>0，零状态是局部指数稳定的，不只是“从严格零出不来”。不能以此给出吸引域半径、排除较大扰动恢复、外推有限粒子或其他物理。3→2 判断：既有工程活态可讨论稳定性与恢复，不能借外供加无穷小扰动宣称起源。无需再刷近零播种；后续只有比较能改变零态附近反馈结构的候选才值得做起源试验，任何新物理另审。未运行，未用正式种子，S2 与双通道继续等批准。
