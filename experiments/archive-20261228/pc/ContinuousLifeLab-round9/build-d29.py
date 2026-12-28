from pathlib import Path
p=Path('primitives/development_d28.py')
s=p.read_text(encoding='utf-8-sig')
s=s.replace('D28: reconstruct executable functions from finite-lived activity traces.','D29: demand-sensitive distributed reconstruction.')
s=s.replace('range(622,634)','range(634,646)').replace('ARMS=("whole","trace","redundant")','ARMS=("random","indexed","balanced","repair")').replace('"/108"','"/144"')
s=s.replace('if arm=="redundant" and','if arm in ("random","indexed","balanced","repair") and')
s=s.replace('i=ids[int(r.integers(len(ids)))];tag,*c=U[i];x=int(g.integers(8));y=value(c,x);pl[t,k]=[i,x,y,tag];probes+=1', '''if arm in ("balanced","repair"):
                    uc=np.bincount([v[0] for v in U.values()],minlength=3);dc=[len({v[1] for v in D.values() if v[0]==j}) for j in range(3)]
                    avail=[j for j in range(3) if uc[j]>0];score=min((dc[j],uc[j]) for j in avail);tags=[j for j in avail if (dc[j],uc[j])==score];tag=tags[int(r.integers(len(tags)))];cand=[i for i in ids if U[i][0]==tag];i=cand[int(r.integers(len(cand)))]
                else:i=ids[int(r.integers(len(ids)))]
                tag,*c=U[i];x=int(g.integers(8));y=value(c,x);pl[t,k]=[i,x,y,tag];probes+=1''')
a=s.index('            ids=list(D)\n            for _ in range(6):')
b=s.index('        if len(U)<N',a)
s=s[:a]+'''            ids=list(D)
            if arm=="repair":
                groups={}
                for i,(tag,x,y) in D.items():groups.setdefault((tag,x),[]).append(i)
                uc=np.bincount([v[0] for v in U.values()],minlength=3);dc=[sum((j,x) in groups for x in range(8)) for j in range(3)]
                cand=[]
                for tag in range(3):
                    a,b=[j for j in range(3) if j!=tag]
                    for x in range(8):
                        if (tag,x) not in groups and (a,x) in groups and (b,x) in groups:cand.append((tag,x,a,b))
                if cand:
                    score=min((uc[j],dc[j]) for j,x,a,b in cand);cand=[v for v in cand if (uc[v[0]],dc[v[0]])==score];tag,x,a,b=cand[int(r.integers(len(cand)))];ii=groups[a,x];jj=groups[b,x];i=ii[int(r.integers(len(ii)))];j=jj[int(r.integers(len(jj)))];y=D[i][2];q=D[j][2];out=(y+q)%P if tag==2 else ((y-q) if a==2 else (q-y))%P
                    new("d",(tag,x,out),t,[i,j],"derive");tokens-=.2;rc+=.2;derived+=1
            else:
                for _ in range(6):
                    i,j=map(int,r.choice(ids,2,replace=False));a,x,y=D[i];b,z,q=D[j]
                    if a==b or x!=z:continue
                    d=3-a-b;out=(y+q)%P if d==2 else ((y-q) if a==2 else (q-y))%P
                    new("d",(d,x,out),t,[i,j],"derive");tokens-=.2;rc+=.2;derived+=1;break
'''+s[b:]
a=s.index('            ids=list(D)\n            for _ in range(16):')
b=s.index('        live=set(U)|set(D)',a)
s=s[:a]+'''            ids=list(D);groups={}
            if arm!="random":
                for i,(tag,x,y) in D.items():groups.setdefault(tag,{}).setdefault(x,[]).append(i)
                eligible=[j for j,g in groups.items() if len(g)>=3]
                if arm in ("balanced","repair") and eligible:
                    uc=np.bincount([v[0] for v in U.values()],minlength=3);least=min(uc[j] for j in eligible);eligible=[j for j in eligible if uc[j]==least]
            for _ in range(16 if arm=="random" else 1):
                if arm=="random":chosen=list(map(int,r.choice(ids,3,replace=False)))
                elif eligible:
                    tag=eligible[int(r.integers(len(eligible)))];g=groups[tag];xs=r.choice(list(g),3,replace=False);chosen=[g[x][int(r.integers(len(g[x])))] for x in xs]
                else:break
                records=[D[i] for i in chosen];tag=records[0][0]
                if any(v[0]!=tag for v in records) or len({v[1] for v in records})!=3:continue
                record=(tag,*interpolate([v[1:] for v in records]))
                new("u",record,t,chosen,"assemble")
                for i in chosen:remove("d",i,t,"consume")
                used+=len(chosen);tokens-=1.;bc+=1.;born+=1;break
'''+s[b:]
# No stale whole arms are reachable; remove conditional branches for clarity.
s=s.replace('cap=32 if arm=="whole" else 96','cap=96').replace('cost=.6 if arm=="whole" else .2','cost=.2').replace('(arm!="whole" or k==0) and ','').replace('tuple(U[i]) if arm=="whole" else (tag,x,y)','(tag,x,y)').replace('len(D)>=(1 if arm=="whole" else 3)','len(D)>=3')
Path('primitives/development_d29.py').write_text(s,encoding='utf-8')
