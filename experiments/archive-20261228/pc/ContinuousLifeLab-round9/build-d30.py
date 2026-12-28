from pathlib import Path
p=Path('primitives/development_d29.py');s=p.read_text(encoding='utf-8-sig')
s=s.replace('D29: demand-sensitive distributed reconstruction.','D30: learned cross-function reconstruction relationships.')
s=s.replace('range(634,646)','range(646,658)').replace('WORLDS=("stable","erase1","erase2");ARMS=("random","indexed","balanced","repair")','WORLDS=("stable","erase1","erase_rule","independent");ARMS=("none","learned","supplied")').replace('"/144"','"/144"')
a=s.index('    g=np.random.default_rng')
b=s.index('    U={}',a)
s=s[:a]+'''    g=np.random.default_rng(np.random.SeedSequence([s,1]));r=np.random.default_rng(np.random.SeedSequence([s,2]));a=tuple(map(int,g.integers(P,size=3)))
    def independent(a,b):return any((a[i]*b[j]-a[j]*b[i])%P for i in range(3) for j in range(i+1,3))
    if not any(a):a=(1,0,0)
    b=tuple(map(int,g.integers(P,size=3)))
    while not independent(a,b):b=tuple(map(int,g.integers(P,size=3)))
    alpha,beta=map(int,g.integers(1,P,size=2));c=tuple((alpha*x+beta*y)%P for x,y in zip(a,b))
    if w=="independent":
        c=tuple(map(int,g.integers(P,size=3)))
        def det(c):return (a[0]*(b[1]*c[2]-b[2]*c[1])-a[1]*(b[0]*c[2]-b[2]*c[0])+a[2]*(b[0]*c[1]-b[1]*c[0]))%P
        while not det(c):c=tuple(map(int,g.integers(P,size=3)))
    truth=(a,b,c)
    rule=(alpha,beta) if arm=="supplied" and w!="independent" else None;expiry=T+1 if rule is not None else -1;direct=set();rules=[];fit_count=0;first_fit=T;rt=np.full((T,3),-1,int)
'''+s[b:]
s=s.replace('ev.append([t,"new",kind,i,list(record),list(src),why]);return i','ev.append([t,"new",kind,i,list(record),list(src),why]);\n        if kind=="d" and why=="emit":direct.add(i)\n        return i')
s=s.replace('(U if kind=="u" else D).pop(i);ev.append([t,"remove",kind,i,why])','(U if kind=="u" else D).pop(i);direct.discard(i);ev.append([t,"remove",kind,i,why])')
s=s.replace('erase=(1,) if w=="erase1" else (1,2) if w=="erase2" else ()','erase=(1,) if w!="stable" else ()\n        if (w=="erase_rule" and t==PH) or (rule is not None and t>=expiry):rule=None;expiry=-1;rules.append([t,"clear"])')
s=s.replace('if arm in ("balanced","repair"):','if True:')
a=s.index('        if arm in ("random","indexed","balanced","repair")')
b=s.index('        if len(U)<N',a)
s=s[:a]+'''        if arm=="learned" and t%16==0:
            ds={}
            for i in sorted(direct):
                tag,x,y=D[i];ds.setdefault((tag,x),i)
            xs=[x for x in range(8) if all((tag,x) in ds for tag in range(3))]
            if len(xs)>=4:
                vals=[tuple(D[ds[tag,x]][2] for tag in range(3)) for x in xs]
                found=None
                for i,j in itertools.combinations(range(len(xs)),2):
                    a,b,c=vals[i];d,e,f=vals[j];det=(a*e-b*d)%P
                    if det:
                        inv=pow(det,-1,P);u=(c*e-b*f)*inv%P;v=(a*f-c*d)*inv%P
                        if u and v and all((u*a+v*b-c)%P==0 for a,b,c in vals):found=(u,v)
                        break
                if found is not None:
                    rule=found;expiry=t+256;fit_count+=1;first_fit=min(first_fit,t);rules.append([t,"fit",list(rule),expiry,[[ds[tag,x] for tag in range(3)] for x in xs]])
        if rule is not None and len(D)>=2 and len(D)<cap and tokens>=.2-1e-10:
            groups={}
            for i,(tag,x,y) in D.items():groups.setdefault((tag,x),[]).append(i)
            uc=np.bincount([v[0] for v in U.values()],minlength=3);dc=[sum((j,x) in groups for x in range(8)) for j in range(3)]
            cand=[]
            for tag in range(3):
                a,b=[j for j in range(3) if j!=tag]
                for x in range(8):
                    if (tag,x) not in groups and (a,x) in groups and (b,x) in groups:cand.append((tag,x,a,b))
            if cand:
                score=min((uc[j],dc[j]) for j,x,a,b in cand);cand=[v for v in cand if (uc[v[0]],dc[v[0]])==score];tag,x,a,b=cand[int(r.integers(len(cand)))];ii=groups[a,x];jj=groups[b,x];i=ii[int(r.integers(len(ii)))];j=jj[int(r.integers(len(jj)))];y=D[i][2];q=D[j][2];u,v=rule
                out=(u*y+v*q)%P if tag==2 else ((q-v*y)*pow(u,-1,P))%P if tag==0 else ((q-u*y)*pow(v,-1,P))%P
                new("d",(tag,x,out),t,[i,j],"derive");tokens-=.2;rc+=.2;derived+=1
        if rule is not None:rt[t]=[*rule,expiry]
'''+s[b:]
s=s.replace('if arm!="random":','if True:').replace('if arm in ("balanced","repair") and eligible:','if eligible:')
s=s.replace('range(16 if arm=="random" else 1)','range(1)').replace('if arm=="random":chosen=list(map(int,r.choice(ids,3,replace=False)))\n                elif eligible:','if eligible:')
s=s.replace('invalid_units=int((tr[:,13:16]-tr[:,16:19]).sum()))','invalid_units=int((tr[:,13:16]-tr[:,16:19]).sum()),fits=fit_count,first_fit=first_fit,rule_at_erase=bool(rt[PH-1,0]>=0),rule_fraction=float((rt[:,0]>=0).mean()))')
s=s.replace('truth=np.array(truth)),m','truth=np.array(truth),rules=np.array(json.dumps(rules)),rule_trace=rt,relation=np.array([alpha,beta]) if w!="independent" else np.array([-1,-1])),m')
Path('primitives/development_d30.py').write_text(s,encoding='utf-8')
