"""Exploratory readout of recorded native accepted events. No RNG or dynamics."""
import hashlib, json, sys, zipfile
from pathlib import Path
import replay as r

raw=Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(raw).hexdigest()=="d08c1a0fcdf38376e465a771f19807c041ae61e49d67526c4ad3e3a649cca251"
with zipfile.ZipFile(Path(sys.argv[1])) as z:
    data=z.read("traced.trace"); snapshots=z.read("traced.physical")
assert hashlib.sha256(data).hexdigest()=="2d02a5b0e8e7f54150a8ddf9ef25d2d30b62dd792f2194bba104af59847b7340"
assert hashlib.sha256(snapshots).hexdigest()=="557ddec712782d99d15b112c11b9d5d3a70d3a6312089b27d1b473d7d7697fee"
rows=[line.split() for line in snapshots.decode().splitlines()]
assert len(rows)==201
s=[0]*r.N; b=[0]*len(r.edge); tokens=[None]*r.N
birth={}; exits={}; waiting={}; active={}; candidates=[]
forms=breaks=same_key=uses=pos=last=seq=0
trace=[tuple(map(int,l.split())) for l in data.decode().splitlines()]
for row in rows:
    t=int(row[0])
    while pos<len(trace) and trace[pos][0]<=t:
        tick,a,i,o,u=trace[pos]
        assert last<tick
        last=tick;pos+=1
        y,c,car=r.transition(s,b,(a,i,o,u),0)
        if a==3 and r.mat(s[i]) and not r.act(s[i]):
            # The accepted +F→W step really reads the live-active-pair term.
            for direction in range(4):
                j=r.nb.get((i,direction))
                if j is None or not r.act(s[j]) or not r.contact(s[i],s[j],direction):continue
                for port_dir in range(4):
                    eid=r.eid.get((j,port_dir))
                    if eid is None or not b[eid]:continue
                    item=active.get(eid)
                    if not item or "previous_exit" not in item or "first_fuel_event" in item:continue
                    e0,e1,_=r.edge[eid]
                    port=(item["ports"][0] if j==e0 else item["ports"][1])
                    if port!=2 or i in (e0,e1):continue
                    assert tokens[j] in item["token_ids"]
                    item["first_fuel_event"]={"tick":tick,"carrier":tokens[i],"cell":i,
                        "neighbor":tokens[j],"neighbor_cell":j,"slot":a,"fuel_cell":r.nb[i,o]}
                    uses+=1
        if a in (0,5):
            before=tokens[:]
            for src,dst in car:
                if before[src] is not None:tokens[src]=None
            for src,dst in car:
                if before[src] is not None:
                    assert tokens[dst] is None
                    tokens[dst]=before[src]
        if a==4 and r.mat(s[i]) and not r.mat(y[i]):
            assert tokens[i] is not None
            exits[tokens[i]]=tick
            tokens[i]=None
        if a==4 and not r.mat(s[i]) and r.mat(y[i]):
            seq+=1; tokens[i]=seq; birth[seq]=tick
        if a==6:
            eid=r.eid[i,o]; e0,e1,_=r.edge[eid]
            if c[eid]:
                forms+=1
                ports=divmod(c[eid]-1,3)
                if 2 in ports:
                    key=(eid,c[eid]); ids=[tokens[e0],tokens[e1]]
                    assert all(z is not None for z in ids) and len(set(ids))==2 and eid not in active
                    item={"tick":tick,"edge":eid,"cells":[e0,e1],"ports":list(ports),
                          "token_ids":ids,"entry_ticks":[birth[z] for z in ids]}
                    old=waiting.get(key)
                    if old:
                        same_key+=1
                        if all(z in exits and exits[z]<tick for z in old["token_ids"]):
                            assert not set(ids)&set(old["token_ids"])
                            item.update(previous_form=old["tick"],previous_break=old["break_tick"],
                                        previous_tokens=old["token_ids"],
                                        previous_exit=[exits[z] for z in old["token_ids"]])
                            candidates.append(item)
                    active[eid]=item
            else:
                breaks+=1
                item=active.pop(eid,None)
                if item:
                    item["break_tick"]=tick
                    waiting[eid,b[eid]]=item
        assert all((z is not None)==r.mat(q) for z,q in zip(tokens,y))
        assert len({z for z in tokens if z is not None})==sum(r.mat(q) for q in y)
        s,b=y,c
    assert "".join(format(z,"x") for z in s+b)==row[1]
assert pos==len(trace)==98557
result={"clock":"accepted input ticks, one A/DRIVE development chain","events":pos,"checkpoint_states":len(rows),
        "material_entries":len(birth),"material_exits":len(exits),"all_edge_formations":forms,"all_edge_breaks":breaks,
        "same_third_port_key_reformation_with_prior_lifetime":same_key,"both_prior_carriers_exited_before_reformation":len(candidates),
        "reformed_instances_with_later_adjacent_fuel_activation_while_intact":uses,
        "earliest_success":[z for z in candidates if "first_fuel_event" in z][:1],
        "diagnostic":"Energy term present in actually accepted transition. Does not establish necessity, endogenous production, or formal G1/G2."}
print(json.dumps(result,indent=2,sort_keys=True))
