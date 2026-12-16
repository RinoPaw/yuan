# 8ec2b6a 干净检出复现｜2026-12-16

**算术与归档一致。P2 HOLD，S1 负筛未决。** 未调用种子、未启动链或 G1/G2；旧 50k FAIL、125k PASS-COND、结构性阴性原样保留。以下只复核证据，未签收。

## 结果与差异

- **检出。** 空目录 detached `8ec2b6a2728443fd768f0566b97c5e742047b38e`，全仓树 `c952f41c9a0e27edeb3835b24cbdd7916b03a2fa`，P2 树 `616c2947f41086c91bc850be0fef56e6e884fb31`，只展开 P2 的 190 件，前后工作区均空。与直系父 `af934f3a024dc82df29a00397508509234c777cd` 比较全仓，只有新增 8 份 Markdown 和 1 份 SHA256SUMS。五组清单依次 8/8、8/8、8/8、7/7、11/11；首组清单自身 SHA-256 `05ac5ea4ecde1a9dce9e2012f7882d5114026aeb801eaa9d7801630de49cb765`。旧 11 件清单从 P2 根执行，另两份旧决策文档独立核 SHA-256，前缀 d0626ebd、ca6802c2 与父版复核一致。
- **独立性。** [两两独立反例](../p2_bias_independence_20261216/MOTHER_INDEPENDENCE.md)的 X=0、4、5 组概率为 (27,90,8)/125，组内等概率放置。边际 1/10，任意两位同中 1/100。整数二次上包络在这三点取等，全零最大值 **21.6%**；联合独立时为 3.433684%。共享随机浴史反例为 50.039614%。三者都只描述假想联合律，不能据此判现用流是否独立。
- **直接生成。** [纸面负控](../p2_bias_independence_20261216/DIRECT_GENERATION_DESIGN.md)没有待跑引擎。独立按两条互斥路径枚举：首票生、或等待一票再生，各自仅下一票可用，第三票补随访。基线、只减退出、只加速的两票内生且用为 (20,27,27)/128，后两者均 **+7/128**；首票生且次票用分别 1/8、1/8、3/16。两者原有生产支持均为正，不能据累计增益认定新开通。
- **条件算术。** [原候选](../G1_SLOT5_PREREG_CANDIDATE_V02.md#L41-L43) blob `40396df69474c1b0c0106b6fb24e1d920a705e0e` 的 .01/.04 为预算提案。一次查看、完整 IID 母史且全零时，N=32 单侧 95% 与 96% 实现上界分别 8.936819899%、9.569616060%；后者另加**未证**的 1/300 才是理想目标 **9.902949393%**。两浴每浴严格低于 10% 的样本门槛依次 36、38、39，最后一栏 N=38/39 为 10.115942442% / 9.877481757%。[Abate 乘积界](../p2_bias_independence_20261216/NEXT_READING_1152.md)同起点、百万票的统一逐票充分线上限 3.33890125994×10⁻⁹，未证明实际核满足。没有新样本，校准预算不证明误差，39 仅条件门槛，不判 G1。
- **授权。** [8ec2b6a 决策单](../p2_bias_independence_20261216/RULES_APPROVAL_ONE_PAGE.md#L11-L14)逐项为 R1–R4 空，与父单第 14 行及更早两版一致。所审增量无新批准人、版本 SHA、范围和 UTC 回执；“仅准”限未来另批范围。未见候选规则已生效、已签收或追认旧混用链及事后前置的依据。
- **外库差异。** [8ec2b6a 记录](../p2_bias_independence_20261216/BEREND_CATALOGUE_325.md)是 325 条；SQLite 和全文原件不在 Git。按[本轮独立回读及 SQL](READING_CATALOGUE_326.md)，新增 #326 后为 326 条、303 可搜，旧行逐字节一致。#325 正文 `linear programming` 仍命中 5 段；#298/#323/#324 依次 0/8/10，#298 仍 PENDING；#326 正文 `conditional probabilities` 9 段。旧脚本写死总数 325 和 ID 范围，直接对新库执行会在总量断言处停。对照须锁相应快照，不能把外库变动算作 Git 复现失败。

## 复现命令

Bash，Git 2.56.1，Python 3.12.16。取回后只读；仅执行下列已核过的固定版本静态算术块。

```bash
set -eu
W=$(mktemp -d "$PWD/clean-8ec.XXXXXXXX")
echo "$W"
git init -q "$W/src"
cd "$W/src"
git remote add origin https://github.com/RinoPaw/yuan.git
git -c protocol.version=2 fetch --filter=blob:none --depth=2 --no-tags origin 8ec2b6a2728443fd768f0566b97c5e742047b38e
git sparse-checkout init --no-cone
P=experiments/r0/p1_capacity_p2
git sparse-checkout set --no-cone "/$P/"
git checkout --detach FETCH_HEAD
cd "$P"
set -euo pipefail
export GIT_NO_LAZY_FETCH=1 GIT_OPTIONAL_LOCKS=0
git --version; python3 --version
test -z "$(git status --porcelain)"; test -z "$(git branch --show-current)"
git rev-parse HEAD HEAD^ 'HEAD^{tree}' HEAD:experiments/r0/p1_capacity_p2
git diff --no-renames --name-status HEAD^ HEAD 
git ls-files | wc -l
D=p2_bias_independence_20261216
for d in "$D" p2_decision_audit_20261216 p2_review_20261216 p2_followup_20261216; do
    (cd "$d"; sha256sum -c SHA256SUMS | wc -l; sha256sum SHA256SUMS)
done
sha256sum -c p2_decision_20261216/SHA256SUMS | wc -l
sha256sum p2_decision_20261216/{RINO_ONE_PAGE_DECISION,DECISION_MEMO_INDEPENDENT_AUDIT}.md
grep -nE '^\| R[1-4] / 空 ' "$D"/RULES_APPROVAL_ONE_PAGE.md
grep -nF 'R1 LU＝空；R2 CAL＝空；R3 E3＝空；R4 E4＝空' p2_decision_audit_20261216/RULES_ONE_PAGE.md
for f in "$D"/{MOTHER_INDEPENDENCE,NEXT_READING_1152}.md p2_decision_audit_20261216/NEGATIVE_NUMBERS.md; do
    awk '/^```python$/{f=1;next} /^```$/{f=0} f' "$f" | python3 -B
done
python3 -B - <<'PY'
from fractions import Fraction as Q
from decimal import Decimal as D,getcontext
getcontext().prec=50
X={0:Q(27,125),4:Q(90,125),5:Q(8,125)}
assert sum(X.values())==1 and sum(x*p for x,p in X.items())/32==Q(1,10)
assert sum(x*(x-1)*p for x,p in X.items())/(32*31)==Q(1,100)
assert all((x-4)*(x-5)>=20*(x==0) for x in range(33))
print('P0', X[0],float(Q(9,10)**32),float((1+Q(4,5)**32)/2))
use=[]
for b,d in [(Q(1,4),Q(1,2)),(Q(1,4),Q(1,16)),(Q(3,8),Q(1,2))]:
    f=b+(1-b-d)*b
    use.append(f/2)
    print('birth,early-use,all-use',f,b/2,f/2)
assert use[1]-use[0]==use[2]-use[0]==Q(7,128)
for a,n in [(20,32),(25,32),(50,38),(50,39)]:
    u=1-(1/D(a))**(1/D(n))
    print(a,n,round(100*u,9),round(100*(u+1/D(300)),9) if a!=20 else '-')
PY
test -z "$(git status --porcelain)"
```
