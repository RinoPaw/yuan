"""Read-only replay accounting and matching. Within-subject counts exploratory."""
import sys,json,csv,gzip,math,statistics
from collections import Counter,defaultdict
from pathlib import Path
D=Path(sys.argv[1])
count=Counter()
pair=defaultdict(list)
late=defaultdict(Counter)
episodes=Counter()
cross=Counter()
modes=['hybrid','learn','thin','ground']
def check(rows,last,pre,tail,seq,arm,d,events,cuts,r0):
    e=26*64
    stock=due=0
    m={'16M'}
    joined=Counter()
    assert len(rows)==114 and len(tail)==16
    for j,(p,z,o,h,after,x,ok,mem) in enumerate(rows):
        t,a,hit,paid,eu,bins,reader,writer,v,part,retired,shared=p
        assert t==j+17
        g,risk,off,bonus,coin,jump=events[j]
        dry=off and seq[int(j>=cuts[0])+int(j>=cuts[1])]=='1'
        assert hit==int(a!=None and (a in (g,risk) or bonus) and not dry)
        assert h==int(hit and a==risk)
        assert z[0]==min(e,due)
        due=192*h
        assert x in (-1,0,1,2)
        assert not o[14] or (not hit and paid and a!=None)
        if arm in ('reflex','coin25','coin50'):
            assert mem==0
            prob={'reflex':0,'coin25':.25,'coin50':.50}[arm]
            assert o[14]==int(not hit and paid and a!=None and coin<prob)
        if arm=='hybrid':
            assert not o[14] and o[6]==int(not hit and o[5]==1)
        if arm in ('probe','once'): assert x!=1
        if arm in ('learn','thin','ground'):
            assert not o[4]
            if o[14]: assert o[13] and o[11] and (x==1 or coin<.25 or arm=='once')
            if x==1 and j>=2 and rows[j-2][5]!=1:
                count['entries']+=1
                assert rows[j-2][0][2] and not rows[j-2][3] and rows[j-1][1][1]
                if arm=='learn': assert rows[j-2][5]==2
                if arm=='thin' or rows[j-2][5]==0: assert events[j-2][4]<.25
            if arm in ('thin','ground') and o[14]: assert x==1
        nread=z[7]+o[12]+o[4]
        assert mem==o[0]+64*(o[13]+z[1])+8*nread+o[11]+z[6]
        base=64*(paid+int(bool(part))+int(bool(shared)))
        e+=192*hit-base-z[0]-z[2]-mem-o[8]*8
        stock+=hit-int(bool(part))
        assert e==after>=0 and eu==e//64 and stock==bins>=0
        if part:
            assert part[3] in m and part[8]==part[5]
            if part[0]=='M':
                m.add(part[1])
                joined['turns']+=1
        m.difference_update(retired)
        joined.update(income=hit,harm=h,dry=int(dry and a in (g,risk)),drain=z[0],reads=nread,
            checks=o[11]+z[6],edits=o[13]+z[1],rent=o[0],memory=mem,base=base,reflex=z[2],motion=8*o[8],
            hold=o[6]+o[14],trusted=int(x==1),usable=ok,unpaid=1-paid)
    assert last[0]==min(e,due)
    e-=last[0]+last[1]*64+last[2]+last[6]+8*last[7]
    joined.update(drain=last[0],edits=last[1],reflex=last[2],reads=last[7],checks=last[6],
        memory=last[1]*64+last[6]+8*last[7],ready=int(bool(m) and joined['turns']>=2),cutoff=e)
    built=0
    for j,p in enumerate(tail):
        assert p[0]==131+j and p[2]==int(p[1]==int(d['ef'][j%2]))
        e+=p[2]*192-64*(p[3]+int(bool(p[9]))+int(bool(p[11])))
        stock+=p[2]-int(bool(p[9]))
        assert e//64==p[4] and stock==p[5]
        if p[9]:
            part=p[9]
            assert part[3] in m
            if part[0]=='M': m.add(part[1])
            elif part[3] not in ('0M','16M'): built=1
        m.difference_update(p[10])
    ef=int(pre==list(map(int,d['ef'])) and tail[14][2] and tail[15][2])
    joined.update(prod=built,ef=ef,joint=built*ef*joined['ready'])
    for key,val in joined.items(): assert int(r0[key])==val,(arm,seq,key,val,r0[key])
    count.update(paths=1,steps=len(rows)+len(tail))
holds=defaultdict(Counter)
def analyze_holds(rows,arm,events):
    for j,(p,z,o,h,after,x,ok,mem) in enumerate(rows):
        if not (o[6] or o[14]): continue
        assert not p[2] and p[1]!=None
        a=p[1]
        safe,bad=events[j][:2]
        key=arm
        for label in ([key,key+('trust' if x==1 else 'probe')] if arm=='learn' else [key]):
            n=holds[label]
            n.update(held=1,good=int(a==safe),risk=int(a==bad),wrong=int(a not in (safe,bad)))
            if j+2<len(rows):
                row=rows[j+2]
                n.update(follow=1,recovered=int(row[0][1]==a and row[0][2] and not row[3]))
def analyze(ref,cuts,i):
    ends=cuts+[114]
    for b,end in enumerate(ends):
        wet='101' if b!=1 else '010'
        dry='010' if b!=1 else '101'
        a=ref[wet][-1]
        c=ref[dry][-1]
        diff=0
        for j in range(end-12,end):
            p,q=a[j],c[j]
            diff+=int(p[5]==1)-int(q[5]==1)
            for r,name in [(p,'scarce'),(q,'stable')]:
                ob=r[2]
                late[str(b)+name].update(n=1,x=int(r[5]==1),able=r[6],mem=r[7],
                    reads=ob[4]+ob[12]+r[1][7],rental=ob[0],hold=ob[14])
            if p[6] and q[6]: late[str(b)+'common'].update(n=1,scarce=int(p[5]==1),stable=int(q[5]==1))
        pair[b].append(diff/12)
    a=ref['101'][-1]
    active=[any(r[5]==1 for r in a[e-12:e]) for e in ends]
    live=all(r[6] for e in ends for r in a[e-12:e])
    rise=any(a[j][5]==1 and a[j-2][5]==2 for j in range(cuts[1]+2,114))
    drop=any(a[j][5]==1 and a[j+2][5]==0 for j in range(cuts[0],cuts[1]-2))
    episodes.update(armed_first=int(active[0]),quiet_mid=int(not active[1]),armed_end=int(active[2]),
        clear_return=int(active==[True,False,True]),intact=int(live),both=int(live and active==[True,False,True]),
        new_after=int(rise),strict=int(live and active==[True,False,True] and rise and drop))
with gzip.open(D/'events.jsonl.gz','rt') as f,(D/'cases.csv').open() as g:
    csvrows=csv.DictReader(g)
    for i in range(384):
        k,d,events,cuts,head=json.loads(next(f))
        assert k=='unit' and d['id']==340000+i and head[-1][5:7]==[26,0]
        ref=defaultdict(list)
        for seq in ('010','101','000','111'):
            for arm in modes:
                typ,sch,mode,rows,last,pre,tail=json.loads(next(f))
                r0=next(csvrows)
                assert (typ,seq,arm)==('case',sch,mode)
                assert (r0['i'],r0['schedule'],r0['arm'])==(str(i),seq,arm)
                check(rows,last,pre,tail,seq,arm,d,events,cuts,r0)
                if seq in ('010','101'): analyze_holds(rows,arm,events)
                ref[seq].append(rows)
                if seq in ('000','111'):
                    # An identical sensor prefix must give an identical body prefix.
                    other=ref['010' if seq=='000' else '101'][modes.index(arm)]
                    assert rows[:cuts[0]]==other[:cuts[0]]
                    count['prefixes']+=1
        analyze(ref,cuts,i)
    assert next(csvrows,None)==None and not f.readline()
print(json.dumps(dict(holds=holds,checked=count,windows=late,paired={k:[statistics.mean(a),statistics.stdev(a)/math.sqrt(384)] for k,a in pair.items()},returns=episodes),indent=2))
