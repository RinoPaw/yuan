from pathlib import Path
p=Path('primitives/development_d30.py');s=p.read_text(encoding='utf-8-sig')
s=s.replace('D30: learned cross-function reconstruction relationships.','D31: finite-lived executable repair relationships.')
s=s.replace('range(646,658)','range(658,670)').replace('WORLDS=("stable","erase1","erase_rule","independent");ARMS=("none","learned","supplied")','WORLDS=("stable","erase1","erase_rule","erase_all");ARMS=("fit_only","copy","fragments")')
s=s.replace(' probes".split()',' probes rules fragments rule_births fragment_births rule_deaths fragment_deaths fragment_consumed forced_rules forced_fragments relation_cost cutoff_left valid_rules".split()')
a=s.index('    if w=="independent":');b=s.index('    U={}',a)
s=s[:a]+'''    truth=(a,b,c)
    direct=set();rules=[];fit_count=0;first_fit=T;rt=np.full((T,3),-1,int);R={};F={};cutoff=None;rel_turn=None
'''+s[b:]
s=s.replace('(U if kind=="u" else D)[i]=record','{"u":U,"d":D,"r":R,"f":F}[kind][i]=record').replace('(U if kind=="u" else D).pop(i)','{"u":U,"d":D,"r":R,"f":F}[kind].pop(i)')
s=s.replace('        erase=(1,) if w!="stable" else ()\n        if (w=="erase_rule" and t==PH) or (rule is not None and t>=expiry):rule=None;expiry=-1;rules.append([t,"clear"])','''        rb=fb=rd=fdx=fc=fr=ff=0;relcost=0.
        erase=(1,) if w!="stable" and (t==PH or (w=="erase1" and t==2700)) else ()
        wipeR=t==PH and w in ("erase_rule","erase_all");wipeF=t==PH and w=="erase_all"
        for kind,store,rate in (("r",R,.012),("f",F,.02)):
            for i in list(store):
                kill=wipeR if kind=="r" else wipeF
                if kill or r.random()<rate:
                    remove(kind,i,t,"erase" if kill else "decay")
                    if kind=="r":rd+=1;fr+=int(kill)
                    else:fdx+=1;ff+=int(kill)''')
s=s.replace('kill=t==PH and store[i][0] in erase','kill=store[i][0] in erase')
s=s.replace('if arm=="learned" and t%16==0:','if t<1200 and t%16==0 and tokens>=.6-1e-10 and (len(R)<4 if arm=="fit_only" else not R):')
s=s.replace('rule=found;expiry=t+256;fit_count+=1;first_fit=min(first_fit,t);rules.append([t,"fit",list(rule),expiry,[[ds[tag,x] for tag in range(3)] for x in xs]])','''src=[ds[tag,x] for x in xs for tag in range(3)];new("r",found,t,src,"fit");fit_count+=1;first_fit=min(first_fit,t);rules.append([t,"fit",list(found),src]);tokens-=.6;relcost+=.6;rb+=1''')
s=s.replace('        if rule is not None and len(D)>=2','''        if t%4==0:
            if arm=="copy" and R and len(R)<4 and tokens>=.6-1e-10:
                ids=list(R);i=ids[int(r.integers(len(ids)))];new("r",R[i],t,[i],"copy");tokens-=.6;relcost+=.6;rb+=1
            if arm=="fragments":
                for j in range(2):
                    if R and sum(x[0]==j for x in F.values())<4 and tokens>=.1-1e-10:
                        ids=list(R);i=ids[int(r.integers(len(ids)))];new("f",(j,R[i][j]),t,[i],"encode");tokens-=.1;relcost+=.1;fb+=1
                if len(R)<4 and tokens>=.4-1e-10:
                    groups=[[i for i,x in F.items() if x[0]==j] for j in range(2)]
                    if all(groups):
                        src=[grp[int(r.integers(len(grp)))] for grp in groups];new("r",tuple(F[i][1] for i in src),t,src,"assemble_rule")
                        for i in src:remove("f",i,t,"consume")
                        tokens-=.4;relcost+=.4;rb+=1;fc+=2
        if R and len(D)>=2''')
s=s.replace('y=D[i][2];q=D[j][2];u,v=rule','y=D[i][2];q=D[j][2];ids=list(R);ri=ids[int(r.integers(len(ids)))];u,v=R[ri]')
s=s.replace('new("d",(tag,x,out),t,[i,j],"derive")','new("d",(tag,x,out),t,[i,j,ri],"derive")')
s=s.replace('        if rule is not None:rt[t]=[*rule,expiry]','        if R:\n            ri=next(iter(R));rt[t]=[*R[ri],ri]')
s=s.replace('live=set(U)|set(D);left=len(live&initial)','''live=set(U)|set(D)|set(R)|set(F);left=len(live&initial)
        if t==1199:cutoff=set(R)|set(F)
        cutleft=-1 if cutoff is None else len(cutoff&live)
        if t>=1200 and cutoff and cutleft==0 and rel_turn is None:rel_turn=t''')
s=s.replace('ec,rc,bc,probes]','ec,rc,bc,probes,len(R),len(F),rb,fb,rd,fdx,fc,fr,ff,relcost,cutleft,sum(x==(alpha,beta) for x in R.values())]')
s=s.replace('rule_fraction=float((rt[:,0]>=0).mean()))','''rule_fraction=float((rt[:,0]>=0).mean()),rule_births=int(tr[:,27].sum()),fragment_births=int(tr[:,28].sum()),relation_turn=T if rel_turn is None else rel_turn,final_rules=int(tr[-1,25]),final_fragments=int(tr[-1,26]),rule_post=float((tr[2400:,25]>0).mean()),final_valid_rules=int(tr[-1,36]),second_recovery=int(np.flatnonzero(tr[2700:,17]>0)[0]) if np.any(tr[2700:,17]>0) else 900,forced_rules=int(tr[:,32].sum()),forced_fragments=int(tr[:,33].sum()),relation_cost=float(tr[:,34].sum()))''')
s=s.replace('relation=np.array([alpha,beta]) if w!="independent" else np.array([-1,-1])','relation=np.array([alpha,beta])')
Path('primitives/development_d31.py').write_text(s,encoding='utf-8')
