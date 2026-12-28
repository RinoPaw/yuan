# 0447 锁源（只读）

以下逐字节段来自指定 Git 对象；左栏为原文件行号。0139 仅在其分支。引文只用于说明既有记录接口；未执行源中命令，未读取旧种子或逐票归档。

### e8d931eec6c1684e447eaebaaca8a2583f4df8d1 `ROUTE_LEDGER.md` L11–14
```
11	**下一项工作 · [#19](https://github.com/RinoPaw/yuan/issues/19) 联动 [#20](https://github.com/RinoPaw/yuan/issues/20)。** 阿梭先做独立于动力学的实例记录与检验，Leo 复核。以 [0 mutual 第 513、634 票](https://github.com/RinoPaw/yuan/blob/72e3309d84b60fd2f03727ea6ac5dd2cba4b2cdf/experiments/sandbox/s2-handoff/README.md)为固定反例，构造两条明确标为合成的历史。一次让初始 Y 先离场，一次让后生 Y 先离场并让初始 Y 留到窗尾。记录激活来源、实际参与者、产物及退出，分清材料身份和连续活性。
12
13	- 验收时两条有身份记录须分别判定接手成立、窗内未成立。去掉身份，两条应还原同一份原始计数与事件顺序，判为未知。不得给旧记录补猜身份。
14	- 若需改变转移、主随机流或提议顺序，停在接口缺口。通过后只评估前瞻记录成本与可观察机会。新批另立协议，原批不扩窗、不换种、不按通过率排名。
```

### 7038c00cc9f9a80f348cad35d4f9b92d56c46232 `experiments/sandbox/identity-record-0139/README.md` L11–11
```
11	Each attachment carries the affected `material` identity, a separate `active_spell` identity, and `origin` (initially active or activated in this window). On an accepted activation it also names the actual opposite-family `reader_material` and its still-live `reader_spell`. That relation records participation in activation, not material descent, and activation itself does not make a new carrier. Exports remove that concrete material and end that spell. State checks cover all original rows; tags are supplied only for the ten actual accepted family events. The fixture rejects return/reverse, censoring, missing labels, discontinuous use and invalid origin outside this preselected scope.
```

### 7038c00cc9f9a80f348cad35d4f9b92d56c46232 `experiments/sandbox/identity-record-0139/README.md` L23–23
```
23	The rule reports the first accepted production using an in-window, continuously active opposite-family instance after both founder materials have exported. The positive overlay reaches it at 634. The second overlay has no such event by 1,024. When identity is absent, both assignments are admissible for precisely the same bytes, so the observed old window remains UNKNOWN. A match requires exact wire order and every archived summary field, including aggregate ledgers, both directions of fuel exchange and terminal inventory. The test says nothing about identity recoverability when reverse reactions, returns, or censoring occur.
```

### 7038c00cc9f9a80f348cad35d4f9b92d56c46232 `experiments/sandbox/identity-record-0139/README.md` L30–30
```
30	Both commands only read archives and write stdout/stderr. The successive protocol question, should Rino later authorize it, is whether a forward logger can carry legitimate identity without changing native behavior; this offline fixture is not that integration.
```

### 7038c00cc9f9a80f348cad35d4f9b92d56c46232 `experiments/sandbox/identity-record-0139/identity_interface_0139.py` L83–101
```
83	@dataclass(frozen=True)
84	class Identity:
85	    action: str
86	    material: str
87	    active_spell: str
88	    origin: str
89	    reader_material: str = ""
90	    reader_spell: str = ""
91
92
93	@dataclass(frozen=True)
94	class LabelledTicket:
95	    original_wire: bytes
96	    synthetic_observer_identity: Identity | None = None
97
98
99	def activation(family, material_number, tick, reader_material, reader_spell):
100	    return Identity("activate", f"{family}{material_number:02}", f"{family}@{tick}", "window_activation",
101	                    reader_material, reader_spell)
```

### 7038c00cc9f9a80f348cad35d4f9b92d56c46232 `experiments/sandbox/identity-record-0139/identity_interface_0139.py` L109–118
```
109	def overlays(founder_y_exports):
110	    """Two stipulated lifts; no labels are asserted for the real archived history."""
111	    return {
112	        244: activation("Y", 1, 244, "X00", "X@0"),
113	        343: export("X", 0, 0),
114	        392: activation("X", 1, 392, "Y00", "Y@0"),
115	        513: export("Y", 0, 0) if founder_y_exports else export("Y", 1, 244),
116	        548: export("X", 1, 392),
117	        634: activation("X", 2, 634, "Y01", "Y@244") if founder_y_exports
118	             else activation("X", 2, 634, "Y00", "Y@0"),
```

### 7038c00cc9f9a80f348cad35d4f9b92d56c46232 `experiments/sandbox/identity-record-0139/identity_interface_0139.py` L182–195
```
182	def run():
183	    raw, expected = windows()
184	    trials = (attach(raw, overlays(True)), attach(raw, overlays(False)))
185	    observations = tuple(map(observe, trials))
186	    views = tuple(map(strip, trials))
187	    need(views[0] == views[1] == raw, "identity changes legacy wire projection")
188	    # Legacy measurement may read the unchanged projection of tagged documents or
189	    # the identically stripped wire. The independent historical row remains frozen.
190	    legacy_tagged = [legacy_stats(tuple(r.original_wire for r in trial)) for trial in trials]
191	    legacy_stripped = [legacy_stats(view) for view in views]
192	    need(all(r == expected for r in legacy_tagged + legacy_stripped), "identity changes legacy summary")
193	    need(observations[0]["first"] == [634, "Y01", "Y@244", "X02", "X@634"]
194	         and observations[1]["verdict"] == "NOT_OBSERVED_IN_WINDOW",
195	         "two admissible lifts fail to separate")
```

### e8d931eec6c1684e447eaebaaca8a2583f4df8d1 `experiments/sandbox/s2-finite-bath/kernel.py` L20–36
```
20	def sign_and_decision(s,k,a,b,c,selector,arm):
21	    if k<0: return 0,"clock-null"
22	    if k<2:
23	        # Random exchangeable carrier, local fuel and opposite spectator slot.
24	        active=a<s[k]; fuel=b<s[2]; spectator=c<s[1-k]
25	        sign=(int(fuel)-int(active)) if spectator else 0
26	        if not sign: return 0,"illegal"
27	        return sign,("accepted" if selector<arm[k] else "legal-rejected")
28	    if k<4:
29	        i=k-2; sign=int(a<s[i])-int(b<s[i+3])
30	    else:
31	        sign=int(b<s[5])-int(a<s[2])
32	    return sign,("accepted" if sign else "illegal")
33
34	def transition(s,k,a,b,c,selector,arm):
35	    sign,decision=sign_and_decision(s,k,a,b,c,selector,arm)
36	    return (plus(s,k,sign) if decision=="accepted" else s),sign,decision
```

### e8d931eec6c1684e447eaebaaca8a2583f4df8d1 `experiments/sandbox/s2-finite-bath/kernel.py` L123–126
```
123	    if decision=="accepted":
124	        if k<2: ledger[k][int(sign<0)]+=1
125	        elif k<4: ledger[k-2][3 if sign==1 else 2]+=1
126	        else: fuel[int(sign<0)]+=1
```

### e8d931eec6c1684e447eaebaaca8a2583f4df8d1 `experiments/sandbox/s2-finite-bath/kernel.py` L145–173
```
145	def pilot(i,name,trace):
146	    seed="S2-dev-1445:"+str(i)
147	    rng=random.Random(int.from_bytes(hashlib.sha256(seed.encode()).digest(),"big"))
148	    n,b,g=32,86016,6800; arm=ARMS[name]; s=start=(1,1,24,1,1,5100)
149	    ledger=[[0]*4 for _ in (0,1)]; fuel=[0,0]; proposals=Counter(); opp=Counter(); verdicts=Counter()
150	    before_proposals=Counter(); before_opp=Counter(); crossing_ticket=None
151	    digest=hashlib.sha256(); end=None
152	    for tick in range(1,1025):
153	        k=key(rng.randrange(30*CLOCK),n); a=rng.randrange(n)
154	        idx=rng.randrange(n if k<2 else b if k<4 else g)
155	        c=rng.randrange(n); sel=rng.randrange(80)
156	        t,d,v=transition(s,k,a,idx,c,sel,arm);label=NAMES[k] if k>=0 else "null"
157	        verdicts[v]+=1
158	        hit=cut(t)
159	        crossing_ticket=record_ticket(k,d,v,hit,proposals,before_proposals,opp,before_opp,ledger,fuel)
160	        if crossing_ticket is not None: crossing_ticket["tick"]=tick
161	        for j,z in enumerate(ledger):
162	            J=z[0]-z[1]
163	            claim(t[j]-start[j]==J+z[2]-z[3] and t[j+3]-start[j+3]==z[3]-z[2],"four ledgers")
164	        J=sum(z[0]-z[1] for z in ledger); vfuel=fuel[0]-fuel[1]
165	        claim(t[2]-start[2]==vfuel-J and t[5]-start[5]==-vfuel and sum(t)==sum(start),"fuel/total")
166	        if hit: end="capacity-censor"
167	        elif tick==1024:end="full-window"
168	        ticket=[i,name,tick,k,a,idx,c,sel,label,d,v,s,t,ledger,fuel,end]
169	        raw=json.dumps(ticket,separators=(",",":")).encode()
170	        digest.update(raw+b"\n")
171	        if trace: print(raw.decode())
172	        s=t
173	        if end: break
```

### e8d931eec6c1684e447eaebaaca8a2583f4df8d1 `experiments/sandbox/s2-finite-bath/PROTOCOL.md` L6–6
```
6	**Kernel.** Closed explicit counts: 32 slots each for X, Y, local F/W; X=Y=1, F=24. Each precursor/template bath has 86,016 slots, initially 1 template; F/W bath has 6,800 slots, initially 5,100 F. No refreshing. All microstate standard energies equal; initial enrichment supplies a finite transient gradient. X or Y production swaps one inactive local carrier and local F to active and W; its spectator is the other active family, never consumed. Full microscopic proposal is symmetric; use reverse under identical spectator. For each i the local template and bath precursor may swap (out), or vice versa (return); local W/bath F may swap (fuel supply and waste removal), or vice versa. Macrostates compress random slot choices; forward/reverse rate ratio is the ratio of binomial multiplicities. Validate all positive edges in complete reduced state space (N=2, template and F bath=3) independently of pilot trajectories.
```

### e8d931eec6c1684e447eaebaaca8a2583f4df8d1 `experiments/sandbox/s2-finite-bath/PROTOCOL.md` L10–10
```
10	**Batch.** Python 3 standard library only: `python3 kernel.py`; optional `python3 kernel.py --trace` emits all pilot ticket rows as JSONL with pair, arm, tick, key, selected count-slot ranks (exchangeable, not persistent IDs), decision, before/after, ledgers, and exit; never uses new trajectories. Run only the committed code; if an invariant fails save FAIL and stop. Deterministic exact tests first: inverse, stochastic mass, material and invariant totals, live reference, equilibrium combinatorial LDB, both fuel and all four exchanges, accounting + censor ordering. Then exactly eight paired opportunity pilots, keys `S2-dev-1445:0` through `:7`, SHA-256 namespace seeding Python Random, same raw random words per arm. Horizon 8 units = 1,024 ticks per arm; stop each arm at the first out-of-band poststate, preserving that event. No replacement, no drop of censored arms. These are engineering pilots only (spatial persistence and competitive-risk efficacy not tested).
```

### 0417 原回执 · 2026-12-19 04:21（UTC+8），已由 0431 独立回读

| 字段 | 现有依据／缺项 | 前瞻新增内容 |
|---|---|---|
| 票键、动作 | L156、168 已有 `i,name,tick,k,d,v` | 旁账引用同票；空票、非法及拒绝票不产生身份变化。 |
| `material` | L9、24、29 只有计数和秩 | 初态登记材料，并维护本地／浴中秩到材料的映射；交换须处理两端，回流不能凭空发一个新材料 ID。 |
| `active_spell`、`origin` | L24–27 有正逆方向；L148 无个体初态来源 | 区分初始活性与窗内激活。同一材料重新激活须开新活性段；逆转、外送、外部回流的连续性语义须预先定。 |
| `reader_material`、`reader_spell` | L24 的 `c<s[1-k]` 只确认对族有活性旁观者 | 在受理前用本票 `c` 绑定当时的具体参与材料与活性段，不能在写回后任选一员。 |
| 产物、退出 | L34–36、123–126 只留族别增减 | 同票记录被激活材料及新活性段；逆转、外送记录具体终止段与去向。激活不等于新造材料。触界票仍进物料账，原截尾点不移。 |

**改动面与成本。** 静态估算：`pilot` L148–151 初始化身份状态，L153–160 绑定本票实际对象，L166–173 输出旁账；主循环接线约 5–15 行。秩映射、生命周期与输出约数十至百行，测试另计，未实作计时。
