# LEO-20261225-1511｜止损裁决（STOP / NO-GO）
独立目录：/home/ubuntu/yuan-research-notes/reciprocal-polymer-sandbox-20261225-1511。只裁互生约束新底盘；依据1431规格76行 SHA256 50200626051ce956107cbad8c069533a809fe4cfe591d329a88e379f6993eb1e。Rino批准独立建模及仪器门，本轮未修改旧仓、旧物理、失败批及生存线。
先冻结顺序：00_SCOPE_AND_GATES.md 11行，SHA256 125756f0565958c995f8be3e87a247603e09b02f11e22e897e973c94cc7396b9；B_FROZEN_PREDICTIONS.md 35行，SHA256 d3a780a328bffb0a6cdc2bab94f2bc4fbcbfb00754c80de6917776a3ed676e82。仅确定性仪器夹具，无随机数、无开发/校准根。
A组首跑：core.py 381行 SHA256 6350ee557d5fa08b02af8afc29fa50596363dc7ad840cf773664c5dec1959b2d；test_conservation.py 139行 SHA256 f12b6c93614106b4ea4d67e9d28e9a8d7b7bdf88d287967570980bcf1c823474；执行前 A_PRE_RUN.txt 9行已存。命令 python3 -B test_conservation.py 首次exit=0，48事件，40接受8拒绝，材料账/总能量106→106、记录开关同状态，删/倒序记录和删除桥归因被拒；仅该夹具的总账及覆盖阳性，不是独立准确转移全部通过。
A_RAW_FIRST.txt 54行 SHA256 78123b34a9aba2e42516b74d43834ddd78ed66fbfb296ec8cc980dbdd6bf017b；A_CONSERVATION.md 15行 SHA256 e34fdd3becfdcead6b0f151e23c535ae43efc1a00c6553b9df3f18a58e525078。B静态审查 B_STATIC_AUDIT.md 18行 SHA256 826c567afc526728bce7ca9102694a5ae200dcf848dff38c0173ee10fa39663f，指出core.py 325–381的审计未核每项实际角度转移。
B组一次独立确定性反例：真实rotB(u,v,+1)使θ0→1，保留before/after快照、仅改event.angle为−1（该事件应θ0→3）；audit仍返回 {'events':1,'material':True,'energy':True,'coverage':True}。原始exit=20，stdout、命令及task ID全部保留。B_AUDIT_COUNTEREXAMPLE.log 42行 SHA256 2d66b4cfdf37272562f39b1b51d6ed23e53264de847aacd267be1173ee89da2a。主控只读核对了原始输出及冻结core哈希，未重跑。
裁决：门1整体不通过。数学总账没有被推翻，但是1431§2要求独立读者按真实事件状态差分重建，而现审计器无法区分等能、不同实际状态/方向的事件，不能证明完整事件覆盖或因果来源；该缺陷属于仪器失败，不能以A的账目通过代替。双向功能、机制成立与否都未测，不宣称机制失败。
门2查表：未执行；门3失活：未执行（拟冻结旧卡扣角绕过反例只是预测，并无实跑值）；门4溯源：未执行；门5三类零模型统计：未执行。B test_instruments.py 255行 SHA256 a1e46240115d13bbeae2a0086e2a6877451f2236744217178b4aec81ff901a7f 留原样未执行。
正式容量、SESOI、等效界、校准功效与根数均未锁定/无数据；独立权威零交集凭证亦未获得。没有评价、没有误放行率实测、没有任何随机根或正式种子操作。禁止补审、补跑、更改源码/阈值、换题或续命；未建成可判别仪器，不宣布L2/P2/G1/A1。P2 HOLD。
A/B已奉停令，首次失败原样留档。本轮止损，交Leo转报Rino；不派下一轮、不自行修复。
LEO-20261225-1511-END
