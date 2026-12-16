# 零交集回执｜可执行规格草案与合成测试向量

2026-12-16 · [397b523 删项审计](../p2_entry_signoff_20261216/ISOLATION.md)的字段化版本。**只交规格、伪代码和预期向量；没有运行验证器、读取正式号、真实比对、封存、联系或启链。** P2 HOLD，R1–R4 无执行票。

## 1. 类型与签署范围

K 为 `(project, parent_batch, target_gate, purpose)`，是唯一 E4 计划的作用域；持有 R3 时实际执行阶段仍为 E3。用唯一的、拒绝重复键和语义未知字段的规范编码。每条签名覆盖 `domain / schema / record_type / K / phase / body / grant_ref / signer_key`；引用须含预期类型与内容摘要。不能用配置路径、显示名、日志中自报的角色或“通过”字样代替握有实物的可信绑定。以下为类型接口，不指定生产密钥或密码实现。

|类型|必须携带的字段（已验不可变引用可继承，不重复拷贝）|
|---|---|
|`FormalRef`（受控）|权威来源和适用版本引用、私有内容锚、所属冻结记录、正式集合规范化口径。外发只用不能反查成员的见证 ID；名单、逐号摘要、盲值不出域。|
|`CandidateRef`|唯一登记条目、载荷字节摘要、规范槽序/有效号摘要、生成器及完整输入引用（如使用生成）、适用 K。|
|`EntryRef`|启动器、实际构建/运行库和实际取值字段，规范化的数值宽度、截断与别名口径；统一绑定输入与后续运行消费方式。|
|`Isolation I`|K、Formal/Candidate/Entry 三引用；受控核查原件及方法引用；正式 32 与候选 48 的完整、有效表示唯一、零交集三项证据；明确枚举结论 `PASS_ISOLATION_ONLY / HOLD / REJECT`；比对人授予的权限、冲突声明、证据与时序锚。能验成员的是授权受控侧，外部阅读方只验确有可信证明而不复造其集合。|
|`Registration T`|K、同一 F/S/N 三引用；父框架与 E3 判据 G 的引用；唯一生效登记和历史证明、独立接受登记时序。存在时戳可为其中一件；不得用它倒推出唯一登记。|
|`Use L`|I/T 引用、实际 phase/入口、该阶段清单、相应执行票与上游回执引用；E4 另带后置裁号，实际载荷字节与解析后槽序及独立消费身份。区分 `PRECHECK` 与事后 `OBSERVED`，后者另交实际首票/最早结果可见的可信边界。R3 可引用 E4 的 S 作预先选择，不让 E3 入口消费它。|

权限与时序从**独立的信任配置与原件**读取，不能由请求自行填好。权限检查以身份、真实控制主体、授权用途、有效期、撤回状态为准；执行者、S 可单方换载荷者、F 可单方换权威版本者、能控制惟一证据前筛者均不算独立比对人。仅换登录身份、用同一操作者的子代理或共用未验证的前筛不能改变结论。实物 / 解析 / 授权分别验证；签名真也不自动使其中主张真。

## 2. 验证器伪代码（仅设计）

`HOLD` 表示缺件、来源或先后未证；`REJECT` 表示已证错配/越权，均不放行，也不倒改原实验判级。下列 `verify_*` 是应由受控实现和审者提供的证明接口，不是调用生产系统的指令。

~~~text
validate(bundle, trusted, mode):
  verify_typed_signatures_and_references(I, T, L, expected_K, trusted)
  require_trusted_grant_and_no_conflicting_control(I.signer, comparison_scope)
  require_explicit_PASS_and_controlled_check_evidence(I, counts=32/48, unique=true)
  require_equal(I.F, T.F, authority_version_for_K)                 # 权威引用+字节锚
  require_equal(I.S, T.S, unique_registered_S_for_K)
  require_equal(I.N, T.N, L.applied_entry_N)
  require_unreplaced_registry_history(T, K, bound_G_and_parent_frame)
  require_independent_before_first_new_proposal_and_new_results(T.registration)
  # 预检阶段，最后一项核的是与独立早锚绑定的防提前启动机制；
  # 尚未发生的首票/结果不填写成事实，见下方分支。

  if L.phase == E3:
      require_matching_E3_manifest_and_R3(L)
      reject_if_launcher_consumes_E4_candidate(L)
      return E3_BINDING_ONLY                 # 不是 E3 签收，不批准 E4

  require(L.phase == E4)
  require_valid_this_parent_E3_receipt_then_late_E4_eligibility_then_R4(L)
  require_e4_manifest_and_input_handles_match(T.S, T.N, L)
  if mode == PRECHECK:
      require_approved_fence_checks_actual_consumer_before_first_proposal(L)
      return E4_BINDING_PRECHECK_ONLY        # 只报告前置证据；不启动
  require_independent_actual_consumer_evidence(L)
  require_equal(actual_loaded_bytes_and_slot_order, T.S)
  require_equal(actual_entry_semantics, T.N)
  require_verified_first_proposal_and_result_bounds_earlier_anchor_relation(L)
  return OBSERVED_ISOLATION_BINDING_ONLY    # 不代账本验收或总门签收
~~~

可信时钟区间须分离：登记最迟界早于本批首票及新结果最早可见界；或有独立可验的因果顺序。预检不能拿未来首票证明过去，事后也不能拿回填时间当启动门。实际消费证据应锚定同一不可变对象及解析后顺序，不能先查一个可能变化的路径再凭路径名保真。R4 的资格与实际许可必在适用父范围 E3 签收后；N、S 或权威 F 的有效版本错配即停，不以更换其中一项“修成”当前批通过。

## 3. 具体合成向量（只列输入与预期，不试跑）

所有 `toy:` 标识都是字面占位且**不接受生产种号解析**。夹具先在合成命名域展开三条向量：`F0=toy:f[00..31]`，`S0=toy:d[00..47]`，`S1=toy:x[00..47]`；每个槽保留其有序标签；`F1` 是另一个占位版本，把末条替为 `toy:other`，四组命名空间互异。N0 保持标签，N1 是不同入口契约占位。无需碰真实名单、真实密钥或随机源。为防“签名坏了所以拒”的空测，除专门验签异常外，每个改变后的合成对象都假设**对其新字节有有效夹具签名**；对照独立来源并非随请求改写。

基准在虚构域中：K=`toy:batch-A/parent/E4-plan`，I/T 均绑 F0/S0/N0，权威对照 F0、唯一登记 S0/G0；`toy:review` 独立且有比对授权，`toy:run` 是执行主体，`toy:alt` 与其同主体。独立登记区间 [3,4]，E3 首票 [10,10]、首次可见 [20,20]，E3 签收 21、后置 E4 资格 22、R4 24，E4 实读 S0/N0 后首票 25，均为**合成顺序**而非 UTC。各案相对这一基准单独改值，未列者不变；正式实现报告第一个阻断理由或带序的理由集，但不产生启动副作用。

|案|实际合成变更|应拒原因与分类|
|---|---|---|
|换候选|`L.observed.loaded=S1`；T 仍只选 S0|**REJECT / LOADED_S_MISMATCH**：比较正确但实际消费者对象不符。|
|换保护名单版本|`authority.effective_F=F1`；I/T 仍 F0，即使两版恰都和 S0 不交|**REJECT / FORMAL_VERSION_MISMATCH**：旧版结论不能给真实适用版本作证。|
|换入口|`L.applied_entry_N=N1`，原载荷字节仍 S0|**REJECT / ENTRY_SEMANTICS_MISMATCH**：字节同一不能代解析/构建一致。|
|换时序|`T.exists_by=2` 仍早，但 `T.registry_accepted=[11,11]`（E3 首票 [10,10]）|**REJECT / REGISTRATION_AFTER_FIRST_PROPOSAL**：早存在不等于事前唯一生效。若改成 [9,11]，应 **HOLD / ORDER_UNPROVEN** 而不是声称已证晚登记。|
|执行者自核|`I.signer=toy:alt`，夹具给它一份有效比对授权，可信主体表仍将其与 toy:run 归为同主体|**REJECT / REVIEWER_CONTROLS_EXECUTION**：不是测“缺授权”，而是授权和真实签名仍不产生独立性。|
|早戳菜单|`registry.history` 同一 K 在票前接受过 S0 和 S1；L 的 S0 真为其中之一|**REJECT / MULTIPLE_PRIOR_CANDIDATES**：不能等结果再择早已盖戳的菜单。|
|后置票缺失|`L.R4=null`，其他对象全有效|**HOLD / R4_REQUIRED**：资格、E3 签收和隔离都不是执行票。|
|R3 偷代消费|改为 E3 模式并换成合格合成 E3 清单/R3；`L.consume_E4_S=true`|**REJECT / E4_PAYLOAD_IN_E3**：R3 对 S 只能引用，不能在 E3 用其号。|
|缺受控证明|`I.result=PASS_ISOLATION_ONLY` 仍签得真，`I.controlled_proof_ref=null`|**HOLD / COMPARISON_EVIDENCE_MISSING**：签过状态不等于能核比较。|

正对照：虚构基准给 `OBSERVED_ISOLATION_BINDING_ONLY`；把运行观察字段去掉并改走预检、保留独立控制机制的证据，则最多 `E4_BINDING_PRECHECK_ONLY`，不能报告实际消费。夹具没做时间服务、真实密钥、正式号、实际入口或账本验收。S1/G2 仍另线；此件未授权任何执行。
