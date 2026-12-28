# 早期在线学习对照复核

2026-12-28 根据原汇总整理。这里按各批自身记录的全程误差 `all` 从低到高比较。每个场景和对照集合单独比较。运行时间、净收益与末段误差是不同指标。未重做训练或显著性检验。

**对照集合影响结论。** V2 原比较中三个场景的最低全程误差都由 Yuan 变体取得。加入快速稀疏对照后，同名三个场景的最低值都来自 SparseOMP。Minimal v2 在四个常规场景均没有取得最低全程误差，在压力试验的多项激活和高维深层两项中取得最低值。这些结果不能外推为普遍优越性，也不检验部件周转后的学习连续性。

下表保留批内最低读数及最好的 Yuan 变体。S6 的独立单种子补测与主表分开。原文件标识采用 SHA-256。

## results

`b76ce57b479b8ff345232f84a6cec3aa41c7bbb38c84eb2b8f543452bf5e586a`

| 场景 | 比较数 | 最低者 | 最低 all | Yuan 变体 | 该变体 all |
|---|---|---|---|---|---|
| R1_lowD_d1 | 5 | Yuan-NoTransfer | 0.066305 | Yuan-NoTransfer | 0.066305 |
| R2_highD_d1 | 5 | Yuan-Recursive | 0.0669455 | Yuan-Recursive | 0.0669455 |
| R3_midD_d2_lad | 5 | Yuan-Recursive | 0.0535663 | Yuan-Recursive | 0.0535663 |
| R4_highD_d2_hrd | 5 | Yuan-Recursive | 0.108377 | Yuan-Recursive | 0.108377 |

## results_v2

`bf2a568d2524ea0c4047efc8cbd9b7bc526df208e39a3d483f1085425c52c8aa`

| 场景 | 比较数 | 最低者 | 最低 all | Yuan 变体 | 该变体 all |
|---|---|---|---|---|---|
| R2_highD_d1 | 8 | Yuan-V2-Full | 0.0626813 | Yuan-V2-Full | 0.0626813 |
| R4_highD_d2_org | 8 | Yuan-V2-Fast | 0.0920411 | Yuan-V2-Fast | 0.0920411 |
| R5_true_depth2 | 8 | Yuan-V2-Full | 0.0938482 | Yuan-V2-Full | 0.0938482 |

## results_v2_fair

`69b8f1123507f3ea912c1a5e41f02441f31cd2588c0c8e63d8ee99274a3bccf6`

| 场景 | 比较数 | 最低者 | 最低 all | Yuan 变体 | 该变体 all |
|---|---|---|---|---|---|
| R2_highD_d1 | 3 | SparseOMP-D1+Fast | 0.0615615 | Yuan-V2-Full | 0.0626813 |
| R4_highD_d2_org | 3 | SparseOMP-D2+Fast | 0.0855455 | Yuan-V2-Full | 0.0923524 |
| R5_true_depth2 | 3 | SparseOMP-D2+Fast | 0.0759858 | Yuan-V2-Full | 0.0938482 |

边界任务采用 late 与 hits 两项指标。

| Boundary_Bin3XOR | late | hits |
|---|---|---|
| SparseOMP-D1+Fast | 1.11587 | 0 |
| SparseOMP-D2+Fast | 0.000341092 | 16 |
| OnlineMLP | 1.00911 | 0 |
| Yuan-V2-Full | 1.18151 | 0 |

## results_minimal

`2f4e22938cb4e015f615757a8e8bdc2fd545e409e52dedf40c37ca6aed9998a2`

| 场景 | 比较数 | 最低者 | 最低 all | Yuan 变体 | 该变体 all |
|---|---|---|---|---|---|
| R1_lowD_d1 | 3 | Yuan-Minimal | 0.036438 | Yuan-Minimal | 0.036438 |
| R2_highD_d1 | 3 | Yuan-Minimal | 0.0447916 | Yuan-Minimal | 0.0447916 |
| R4_highD_d2_org | 3 | Yuan-Minimal | 0.0794065 | Yuan-Minimal | 0.0794065 |
| R5_true_depth2 | 3 | SparseOMP-D2+Fast | 0.0759858 | Yuan-V2-Full | 0.0938482 |

## results_minimal_v2

`3c7af5a46976b0c2f8db38f4f35ebcc7e4995d2e822650968be84f5a2420d112`

| 场景 | 比较数 | 最低者 | 最低 all | Yuan 变体 | 该变体 all |
|---|---|---|---|---|---|
| R1_lowD_d1 | 3 | Dict-D1-Online | 0.0321626 | Yuan-Minimal-v2 | 0.032296 |
| R2_highD_d1 | 3 | Dict-D1-Online | 0.0301929 | Yuan-Minimal-v2 | 0.0324648 |
| R4_highD_d2_org | 3 | Dict-D2-Online | 0.0459209 | Yuan-Minimal-v2 | 0.048387 |
| R5_true_depth2 | 3 | Dict-D2-Online | 0.05652 | Yuan-Minimal-v2 | 0.0600127 |

## results_stress

`bb5f9ab67442c64a7625048c277138f2779819f86a485d7eee8accd561d9c8e4`

| 场景 | 比较数 | 最低者 | 最低 all | Yuan 变体 | 该变体 all |
|---|---|---|---|---|---|
| S1_Misspecified_OutOfLib | 4 | Dict-D1-Online | 0.287786 | Yuan-Minimal-v2 | 0.334828 |
| S2_Correlated_Inputs | 4 | Dict-D1-Online | 0.0414714 | Yuan-Minimal-v2 | 0.0421174 |
| S3_HighNoise_0.20 | 4 | Dict-D2-Online | 0.0911682 | Yuan-Minimal-v2 | 0.115471 |
| S4_SmoothDrift_360 | 4 | Dict-D1-Online | 0.0131567 | Yuan-Minimal-v2 | 0.0196585 |
| S5_MultiTerm_3Active | 4 | Yuan-Minimal-v2 | 0.0471826 | Yuan-Minimal-v2 | 0.0471826 |
| S6_Scale_D32_Depth3 | 3 | Yuan-Minimal-v2 | 0.0584841 | Yuan-Minimal-v2 | 0.0584841 |

S6 另一次 DictD2 单种子补测的 all 为 0.0464201，仅作描述。

## 维度与复核窗口

原维度汇总 SHA-256 为 `21ab3b448bc8f3c47856f9e99ab5c4e4518ac736acb72eff7b57527e605e1ff1`。表内为 all，空缺处没有相应记录。

| D | yuan | mlp | d1 | d2 |
|---|---|---|---|---|
| 16 | 0.0610663 | 0.264166 | 0.115788 | 0.0475955 |
| 32 | 0.0821264 | 0.295857 | 0.116563 | 0.049303 |
| 64 | 0.0980483 | 0.305319 | 0.115438 | 0.0540727 |
| 128 | 0.119452 | 0.270781 | 0.116673 | — |
| 256 | 0.129383 | 0.299743 | 0.122696 | — |
| 512 | 0.157876 | 0.312409 | — | — |
| 1024 | 0.16383 | 0.432864 | — | — |

[配对维度复核](check-dim-ePkNdDIy/summary.txt)与[窗口复核](check-dim-ePkNdDIy/window-summary.txt)是另外的比较。窗口从 48 增到 96，32 对的 all 均值从 0.101474 降到 0.095731，三阶段全中仍为 11/32。平均耗时从 0.400931 秒增至 1.066424 秒。另见[长程检查](check-long-6t2W9Cpz/summary.txt)。
