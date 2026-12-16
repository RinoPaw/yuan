# 给 Leo｜A/EQ 与 CAL 原件只读核查规格

基线 `e2e4d24` · [已贴索取单与指纹](../p2_gate_interpretation_20261216/LEO.md)。**仅规格与伪代码，尚未写成可执行脚本、未运行、未另发给 Leo。** 两路各一轮；只核已有原件，不执行旧程序、不重造记录，不重传三个已核 ZIP。不读正式 32，P2 HOLD，R1/R2 及后续票留空。

## 1. 输入与只读边界

- **固定参考清单**：用该提交的下列 SHA-256，核原字节、区分包与包内成员。“已知指纹”作版本/来源线索，不能代替当时作业实际读入证据。原 CG 向量的 SHA 未知，不能用已存 LU 指纹预筛掉真正的 CG 原件；末版与早版 `run_cal.sh` 共用文件名、指纹不同。
- **Leo 本地明确点选**：仅选择他获准可读的原作业导出、版本快照或精确旧确认导出，以及各自**准确**的文件/包内相对成员名；用 EQ-1、CAL-1 等来源代号，不在报告或仓库写实际位置。未知文件名如补表实际读入日志，仅在已指定的该作业留档索引里按作业 ID / 精确件名定位，未点选就不读。私有定位附件只供本地人工定位，不当脚本自动输入。
- **零扩搜、零写入**：不开网络、不调 Reinor、不遍历用户目录/磁盘/聊天或凭据位置、不查未授权备份；不根据日志里的绝对路径自动打开文件。拒绝路径越界、符号链接/联接/reparse point、嵌套包自动递归及目录中的链接目标；同名 ZIP 成员重复、包坏或成员超预算先记问题。只以只读句柄核流式 SHA，包内仅读点选成员，不解包到磁盘，不加载可执行 NPY/Pickle，不调用求解器、CAL、Git 切换或恢复命令。事前记选择范围、件数/字节/时间上限和截止 UTC；超限未读按未查，仅就已读件回执。
- **输出**：仅在 Leo 本地预览白名单字段；不自动上传、发讯息或写 Git。对外仅由获准人工交版本摘要、状态及私有原件定位代号；不含绝对路径、原消息链接、完整号表、日志正文及真实用户名。需核旧 CAL 24 开发号与记录绑定时，只在获准的私有记录内核对，外部回执写表指纹/版本、数量和一致/不一致；不读、不对比正式 32。

## 2. 指纹对照表

**A/EQ 的既有包与件：**

```text
P2-2_L2_reference_raw.zip        f54941f7e84a7168190b9e7fbb9b4616ca3d7e9c89e5e35ee8d31ca8e75ced19
A_EQ_LU_candidate_20261216.zip   cbb84088876c6734b2e90465e1ed1b17ff725ac9e11604d61128e5958ea059ba
0.eq.npy                       e793561db5fa37560d0382d3afa494cfdeedbbc01fa5dc85f8b2cc3bce9a9c02
solve0.log                     e011df592f0568b36ce92d2c8dc8d4a4114cc62aa6f5e7c8ccb8a9eee2b4a224
solve0_retry.log               ff5c072a22d6ac50ada7e34209d607547f49df50956bb98c08f04e47ec60c416
0.result.json                  af7481438d9a51bfa67b2f39d8720089ad2c1f3d11b89f5731e8b85a37db014e
0.supplement.json              ca933cc694e60efcbe90f7af6f7d8d47f0f90d7c808c672b43112c095624ed2d
0.states                       5e627299190db6ea38185790b4e81496be9746fbea8a2cfa48c15c91dc8e0d97
0.events                       ed1ed9a1ac11843a64246e1fdca0beb5e9d2a7271773d543b6807300b015c8d9
0.macro                        e80144dfb8fb96086e923b639b8ac9503137f15c713bfcd5b942d6c6f8a755f5
0.projection                   8efe34002a61eb4fe3cd27431b32d8d7e4769441401b1de653c855ab10a7fd7a
```

**CAL 的既有包与件：**

```text
P2-CAL_v04_reference_raw.zip      92f649d522c1085c76ec3f3090df7881be8170dd3d770a1f59fecc40b504191f
calibration/SEED_SCAN.md         af9f4fcf4d241fa493f7b85acefd6362ffcf0c4719514b50ed2ea4eed7023703
calibration/RUN_MANIFEST.json    d0276a912ed9c08a1275aa33929bd489ace6f5d28198d7beb2c217b2d335df24
calibration/launch.log           721e0cb6d9763395f8efb943ff92016397b7cc6f3678ce435e0091a65530e7f9
calibration/launch_after_spectrum.sh  470142e6d0119551555f1d6083e392ddd8d3730662a6ecd0f32e966cc6d76029
calibration/run_cal.sh（末版）   057787b5b90c59285a7eced21ac733130248be6f0d92cb61be958f6cd0bd69d3
calibration/run_cal.sh（待找早版） 2963c1950248241952701c6eca4e671d498ba7804505aac19d763d0744d83509
```

只有两路已有包的本地副本确需辨版时才核整包，无副本就记“已知云端件、本地未查”，不要求获取或重传。已知旧包的同字节成员可沿用既有核对，不扩读该包所有内容。

## 3. 要拼的两条证据链

| 对象 | 可送独核的最小绑定 | 无法据此通过的例子 |
|---|---|---|
| **A/EQ 补表来源** | 旧 A/L2/EQ 作业 ID、LU/CG 分支、求解器/构建/参数；已核 `0.states / 0.events / 0.macro / 0.projection` 四表 SHA；分支向量、摘要与实际补表同作业的输出身份。旧作业事发时的日志、不可变任务快照或读写审计须把**补表实读向量 SHA** 连到该向量的原字节和该补表；若生成/补表各有子任务标识，须有原作业明确绑定。 | 同目录同名 `0.eq.npy`、LU 27/27、CG 摘要数值相符、补表时间或已知 ZIP SHA 都不证明读入。旧记录指向与候选不符的 SHA 留为冲突，不择相近值；有读入 SHA 无该向量可验字节或反过来，均只记部分。 |
| **CAL 首提议前凭证** | 查重原件（当时具体规则/清单/raw/refs 覆盖、排除项及适用的旧 24 开发号表身份）；Leo 当时的本地确认和适用前置的原始回执；同批冻结清单、实际二进制/库/RNG 和输入 SHA 与首提议记录。须按可信原始 UTC **或**可核的因果顺序证明确在首提议前，且为同批；实际脚本版本按执行记录核，不按文件名挑。 | 包内 `01:02:58.663014Z` 是清单自记冻结，`launch.log` 无可独立核实的首票 UTC；命令启动、包内顺序、同秒 mtime 或今天查重/补签不补父门前置。早版单缺只列历史缺件，除非它影响实际版本身份；不要把末版替早版。 |

解析器只摘固定字段：作业/门/版本、前置与来源标识、受核输入摘要、原记录时间与时间锚。来源角色、真实首票、作业绑定和授权仍由独立复核者验；日志自写的 `PASS`、SHA 文本或同作者不自动签收。只上传“哈希相符”的候选不叫提交合格原件。

## 4. 伪代码（描述流程，不可直接执行）

```text
references := 已固定的包指纹、(对象,成员,版本) 指纹和两路证据条件
scope := Leo事前批准的精确来源、候选件清单、预算和截止
receipts := 只在本地归集，不打印原始内容

for case in [A/EQ, CAL]:
    for wanted in case缺件:
        for approved_source in scope[case,wanted]:
            if 持有人明确不提供: 记 DECLINED; continue
            if 没实际检查、拒绝越界或预算停止: 记 NOT_CHECKED; continue
            candidates := 仅枚举明确点选的普通文件/成员
            if 权限拒绝: 记 INACCESSIBLE; continue
            if 源不稳定、包坏或同名无法唯一: 记 UNKNOWN/冲突; continue
            if 已完整核本点选范围且找不到目标: 记 ABSENT_IN_SCOPE; continue
            for c in candidates:
                用经限制的只读句柄对原字节流做 SHA-256
                记 fingerprint = EXACT(reference版本) / DIFFERENT / UNKNOWN_REFERENCE
                从同一版本仅提取允许的作业、实读、首票、构建/规则与来源字段
                不执行日志、脚本、二进制；不由文件名或哈希回填缺失字段
        if 已有完整候选绑定: FOUND_PENDING_REVIEW
        elif 有候选但链不全或不同记录打架: PARTIAL / CONFLICT
        else: 逐范围保留 ABSENT_IN_SCOPE、NOT_CHECKED、INACCESSIBLE、
              DECLINED 或 UNKNOWN；不能把部分范围查无抹平为整路查无
    emit 仅供人工复核的脱敏回执及余缺，不签门、不产生运行票
```

**回执最低字段**：对象/批次及所追缺件、核查者角色、范围代号与实际所查（排除和未查另列）、开始/截止及回执 UTC、上表状态、原件/来源证据 SHA、原作业/冻结/首提议时间及时间来源（如有）、有无冲突与待独核项。文件匹配状态和科学证据状态分开。**查无**只限已穷尽的指定范围；**未查**包括未点选/没做完，**无权限**须有访问阻挡，**不提供**须有明确拒绝，**未知**包括没回复、来源不明或记录不可判。到约定截止只封余缺，不扩大范围，不再循环查找。

## 5. R1/R2 不动

A/EQ 合格同支原件仍缺、且**确实卡父门**，A、B 和适用静态前置另获批准后才提一次**确定性 R1**，不领种。严格父序仍需 CAL，且确实缺不可补的事前链时，先另获 A、C、核谱资格、冻构建/输入、间隔/停止规则与全域查重的 **24 个新开发号**，才提 **R2**。查找结果不签任何票，不默认 125k、不复用旧样本、不追认旧混用/事前验收；旧 FAIL/PASS-COND 和阴性保留。
