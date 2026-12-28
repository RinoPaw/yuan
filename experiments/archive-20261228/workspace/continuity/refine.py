"""Separate reverse-time test, then exploratory checks on the short list."""
from array import array
from collections import defaultdict, Counter
from bisect import bisect_left, bisect_right
from heapq import heappop,heappush
from pathlib import Path
import json,sys,csv
assert __debug__ and sys.byteorder=='little'
def read(n):return json.loads(Path(n+'.json').read_text())
data=read('audit');old=read('path');tools=read('toolchain')
def step(site,d):
    a,b=divmod(site,L)
    return ((a+(d==0)-(d==1))%L)*L+((b+(d==2)-(d==3))%L)
def next_exit(site,t):
    v=ex[site];i=bisect_right(v,t)
    return v[i] if i<len(v) else H
def decode(n):return [int(v) for v in format(n,'08o')[::-1]]
def build(A,P,c):
    if mode=='S':return [A[P[i]] if c else P[A[i]] for i in range(8)]
    return [A[P[A.index(i)]] for i in range(8)]
def latest(dest,deadline,k,lo):
    # Latest exclusive deadline to be at each location and still reach dest.
    times={dest:deadline};heap=[(-deadline,dest)]
    while heap:
        neg,y=heappop(heap);end=-neg
        if times[y]!=end:continue
        for direction in range(4):
            pre=step(y,direction)
            vv=edges.get((pre,y,k),[])
            ix=bisect_left(vv,end)-1
            if ix>=0 and vv[ix]>times.get(pre,lo):
                times[pre]=vv[ix];heappush(heap,(-vv[ix],pre))
    return times
def assess(h,v):
    x,y,z,w=h['sites'];a,b,m,p=map(decode,h['rules']);tb,tv,tu=h['ticks']
    actor=h['actor'];k=h['required_active'];loss=next_exit(y,tb);end=next_exit(x,tb)
    assert (h['exit_B'] or H)==loss and (h['exit_A'] or H)==end
    assert v['actor']==actor and (v['first']=='B')==(loss<end)
    assert tv<latest(z,tu,k,tv-1).get(activ[y][tv],0)
    if loss>=end:return {}
    fixed={}
    def add(site,r,t):
        e=next_exit(site,t)
        if e>loss:fixed[site]=(e,r)
    add(z,m,tu);add(w,p,tb)
    _,opp,c=ops[x][tu]
    if h['current_partner']:
        if mode=='J':r=[a.index(m[a[i]]) for i in range(8)]
        elif c:r=[a.index(m[i]) for i in range(8)]
        else:r=[m[a.index(i)] for i in range(8)]
        assert build(a,r,c)==m
        if opp==y:assert b==r
        add(opp,r,tu)
    assert len(v['matching_known'])==sum(r[0]%4==k for e,r in fixed.values())
    times={t:(dst,other,c) for t,(dst,other,c) in ops[x].items() if loss<t<end and (dst not in fixed or fixed[dst][0]<t)}
    reverse={}
    for u,(target,_,c2) in times.items():
        if a[1 if c2 else 3]%4!=k:continue
        back=latest(target,u,k,loss)
        for t,(dst,other,c) in times.items():
            if t>=u or dst==target or next_exit(dst,t)<=u:continue
            if other in fixed and fixed[other][0]>t and build(a,fixed[other][1],c)[0]%4!=k:continue
            if any(t<s<u and s<back.get(where,0) for s,where in activ[dst].items()):
                reverse.setdefault(t,[]).append(u)
    assert set(reverse)=={r[0] for r in v['paths']}
    assert all(r[2] in reverse[r[0]] for r in v['paths'])
    good=[];empty=[];direct=[];detail=[]
    for t in sorted(reverse):
        dst,other,c=times[t];f=a[1 if c else 3]%4
        # An empty opposite cell cannot provide a complement. Last reset clears it,
        # regardless of whether any actual occupant was removed.
        i=bisect_left(ex[other],t)
        reset=ex[other][i-1] if i else T-1
        if not h['current_partner'] and other==opp:reset=max(reset,tu)
        offers=incoming[other];j=bisect_left(offers,t)
        if reset>=T and (not j or offers[j-1]<=reset):
            empty.append([t,other,reset,offers[j-1] if j else None]);continue
        good.append(t)
        if f==k:continue
        direct.append(t)
        if v['matching_known']:continue
        # Additional question. Could A's own pre-loss partner be read to make B'?
        # In these cases the opposite is B's site, P's site, or the site of M.
        assert h['birth_A']>=T and not v['selfP']
        reason='';may=[];feed=[];tested=[]
        if other==y or reset>=loss:reason='cleared'
        else:
            assert other in (w,z)
            if other==w:
                # Initial P was not made by A. Every replacement before loss faces B.
                start=next_exit(w,tb);known=True
            else:
                assert next_exit(z,tu)<loss
                start=next_exit(z,tu);known=False
            for r,(at,across,cr) in ops[x].items():
                if not (start<r<loss and at==other and next_exit(at,r)>t):continue
                assert across==dst
                if known:
                    assert tb<r<loss and across==y
                    P=build(a,b,cr);out=build(a,P,c)[0]%4
                    tested.append([r,cr,P[0]%4,out])
                    if P[0]%4==k or out!=k:continue
                # For an unknown prior rule, grant any desired outputs. Keep this an upper bound.
                may.append(r)
            reason='possible' if may else ('wrong_kind' if tested else 'no_earlier_build')
            if may:
                # Stronger test. Can the same retained partner also send the input f?
                back=latest(dst,t,f,min(may))
                feed=[s for s,loc in activ[other].items() if min(may)<s<t and s<back.get(loc,0)]
        detail.append(dict(t=t,dst=dst,partner_site=other,input=f,reason=reason,
            tried=tested,earlier=may,feed=feed,possible_use=reverse[t]))
    return dict(before=len(reverse),empty=empty,good=good,direct=direct,detail=detail)
summary={};table=[]
with open('draws.bin','rb') as fp:
 for L in (32,64):
    T=L*L*1024;H=T*2
    ex,edges,incoming=[defaultdict(list) for j in range(3)]
    ops,activ=defaultdict(dict),defaultdict(dict)
    seq=array('I');seq.fromfile(fp,T)
    for t,code in enumerate(seq,T):
        i,rest=divmod(code,4096);d,rest=divmod(rest,1024);k,rest=divmod(rest,256);op,rest=divmod(rest,4)
        if rest%2:ex[i].append(t)
        if 16<=op<24:edges[i,step(i,d),k].append(t)
        if rest%2:continue
        if op>=40:
            j=step(i,d);ops[i][t]=(j,step(i,d^1),rest//2);incoming[j].append(t)
        elif op>=24:activ[i][t]=step(i,d)
    for mode in 'SJC':
        key=str(L)+'_'+mode
        summary[key]={}
        for h,v in zip(data[key]['hits'],old[key],strict=True):
            q=assess(h,v);aid=h['actor']
            summary[key][aid]=q
            label={'A':'原成员先退出','both_live':'截止均在场'}.get(v['first'])
            if q:
                if v['matching_known']:label='另有同类供料者'
                elif not q['before']:label='时序或规则排除'
                elif not q['good']:label='对侧必空'
                elif not q['direct']:label='组装先要同种料'
                elif not any(r['earlier'] for r in q['detail']):label='可用异种料，排除留存自制搭档'
                else:label='留存自制搭档待核'
            assert label
            table.append([key,aid,h['part'],h['required_active'],h['ticks'][2],v['exitA'],v['exitB'],label,
                ' '.join(map(str,v.get('matching_known',[]))),q.get('before'),len(q['good']) if q else None,
                len(q['direct']) if q else None,sum(bool(r['earlier']) for r in q['detail']) if q and not v['matching_known'] else None])
print(Counter(r[7] for r in table))
assert len(table)==49
with open('cases.csv','w',encoding='utf-8-sig',newline='') as fp:
    writer=csv.writer(fp);writer.writerow('分支 A B 所需种类 首次入选时刻 A退出 B退出 分类 其他已知同类供料者ID 初筛组装时刻数 排除对侧必空后 异种投入时刻数 可能留存自制搭档时刻数'.split());writer.writerows(table)
Path('refined.json').write_text(json.dumps(summary,indent=1)+'\n')
