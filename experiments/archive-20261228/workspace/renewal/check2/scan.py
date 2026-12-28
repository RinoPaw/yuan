from pathlib import Path
import json,struct,hashlib,itertools,csv
from collections import Counter,defaultdict
assert __debug__
def js(f):return json.loads(Path(f+'.json').read_text())
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def save(name,data):Path(name+'.json').write_text(json.dumps(data,indent=1)+'\n')
raw=Path('raw');inputs=js('inputs');cohort=js('cohort')
assert sha(raw/'context.cpp')=='c839a8116bbbac432b0a38ff9166d892243c1a2bb02f20cd7dce6858dd80344c'
def load(k,f,n):
 p=raw/'runs'/k/(f+'.bin')
 assert sha(p)==inputs[k][f+'.bin']
 return struct.iter_unpack('<'+str(n)+'Q',p.read_bytes())
def scan(k):
 L=int(k[:2]);lo=1024*L*L;end=lo*2
 born={};dead={};maker={};site={};rule={};opp={};line={};typ={};by=defaultdict(list)
 for n,(t,op,i,x,a,p,g,r) in enumerate(load(k,'lineage',8),1):
    if op==2:dead[i]=t;continue
    born[i]=t;maker[i]=a;site[i]=x;rule[i]=r;opp[i]=p;line[i]=n;typ[i]=g
    if t>=lo:by[a].append(i)
 stack=defaultdict(list);possible=defaultdict(set);links={};fl=iter(enumerate(load(k,'flux',10),1));M={};R={};may={};old=[];acts={};counter=Counter()
 for n,r in enumerate(load(k,'events',8),1):
    t,op,x,y,c,i,g,s=r
    if op==0:
        stack[y,c].append((t,i,g,s,x));possible[y,c].add(i)
        if t>=lo:acts[t]=(n,x,y,c,i)
        continue
    u=(y,c) if op==3 else (x,c)
    size=len(stack[u]);src=possible[u];v=stack[u].pop()
    assert v[1] in src
    if not stack[u]:possible[u]=set()
    if op==1:
        stack[y,c].append(v);possible[y,c].update(src);continue
    if op==2:continue
    fn,fr=next(fl);assert op==3 and fr==(t,*v,i,g,s,y) and c==g//4
    if t<lo:continue
    a=maker[i];b=v[1];p=opp[i]
    assert site[a]==x and site[i]==y and born[i]==t and typ[i]==g
    counter['assemblies']+=1
    if p and maker[p]==a and born[p]>=lo and k[-1]!='C':R[i]=p
    may[i]={j for j in src if maker[j]==a and born[j]>=lo}
    if b not in may[i]:continue
    M[i]=b
    assert born[b]<v[0]<t and rule[b]%4==c
    live=dead.get(b,end)>t;comp=rule[a]%4!=c;only=len(src)==size==1
    links[i]=dict(A=a,src=b,output=i,activation=v[0],t=t,k=c,live=live,different=comp,amount=size,possible=len(src),sure=only,
      actline=acts[v[0]][0],useline=n,fluxline=fn,actsite=acts[v[0]][2],target=y)
    if live and comp and only:old.append([a,b,i,t])
 assert old==cohort[k][1] and next(fl,None) is None
 if k[-1]=='C':assert not any(e['different'] for e in links.values())
 counter.update(dict(actors=len(by),three=sum(len(xs)>=3 for xs in by.values()),returns=len(M),old=len(old),
     returning_A=len(set(maker[i] for i in M)),both_sure_single=sum(l['sure'] for l in links.values()),
     later=sum(by[maker[i]][-1]!=i for i in M),self_read=len(R)))
 def chain(i):
    out=[i]
    while out[-1] in M:out.append(M[out[-1]])
    return out[::-1]
 longest=max((chain(i) for i in M),key=len,default=[]);counter['longest_edges']=max(0,len(longest)-1)
 counter['possible_ends']=sum(any(j in may and may[j] for j in may[i]) for i in may)
 def info(i):return [i,born[i],dead.get(i),site[i],maker[i],opp[i],typ[i],rule[i],line[i]]
 def ctrl(i,excluded):
    b=M[i];c=links[i]['k'];t=links[i]['activation'];q=links[i]['actsite']
    candidates=[v for v,r in acts.items() if born[b]<v<born[i] and r[3]==c and v not in excluded]
    def best(cand):return min(cand,key=lambda v:(abs(t-v),v),default=None)
    return [best([v for v in candidates if acts[v][4]==b]),best([v for v in candidates if acts[v][2]==q])]
 samples=[];via=[]
 for z,y in M.items():
    mid=[y]
    while mid[-1] in R:
        mid.append(R[mid[-1]])
        if mid[-1] in M:via.append([maker[z],M[mid[-1]],*mid[::-1],z])
    if y not in M:continue
    a=maker[z];x=M[y];e1,e2=links[y],links[z]
    assert maker[x]==maker[y]==a and born[x]<born[y]<born[z]
    excl={e1['activation'],e2['activation']}
    controls=ctrl(y,excl)+ctrl(z,excl)
    samples.append(dict(key=k,A=a,X=x,Y=y,Z=z,identity=[info(i) for i in (a,x,y,z)],links=[e1,e2],
        end=dead.get(a,end),censored=a not in dead,controls=controls,control_data=[acts.get(j) for j in controls],
        later=[info(i) for i in by[a] if born[i]>born[x]],longest=chain(z)))
 counter.update(dict(mm=len(samples),mm_A=len({d['A'] for d in samples}),extra=len(via)))
 return dict(counts=dict(counter),longest=longest,via=via,cases=samples),links
if __name__=='__main__':
 ret={};outs=[]
 for k in inputs:
    r,m=scan(k);ret[k]=r
    print(k,r['counts'],r['longest'])
    for x in r['cases']:print(' M',x['A'],x['X'],x['Y'],x['Z'],[(i['live'],i['different'],i['amount'],i['possible']) for i in x['links']],x['controls'])
    outs.extend(dict(key=k,**e) for e in m.values())
 save('scan',ret)
 with open('single.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=outs[0]);w.writeheader();w.writerows(outs)
