"""Independent post-run checks of accounting, signals and the intervention."""
import csv,gzip,json,sys,math,statistics
from collections import Counter,defaultdict
from pathlib import Path
D=Path(sys.argv[1])
arms=['hybrid','high','gain','net','skip','legacy','grant','block','forgive']
summary=Counter()
economics=defaultdict(Counter)
effects=defaultdict(Counter)
def check(d,es,bounds,seq,arm,rows,last,pre,tail,row):
    assert len(rows)==114 and len(tail)==16
    e=26*64
    stock=due=0
    m={'16M'}
    s=Counter()
    econ=economics[arm]
    report=seq in ('010','101')
    forced=False
    for j,(p,z,o,h,after,x,ok,mem) in enumerate(rows):
        if arm!='legacy':
            assert not z[10] or (j and rows[j-1][0][2] and not z[1])
            assert not o[18] or (not p[2] and not o[14] and not o[13])
        econ['expired_copies']+=z[10]+o[18]
        t,a,hit,paid,eu,bins,reader,writer,v,part,retired,shared=p
        assert t==j+17
        g,risk,off,bonus,coin,jump=es[j]
        dry=off and seq[int(j>=bounds[0])+int(j>=bounds[1])]=='1'
        assert hit==int(a!=None and (a in (g,risk) or bonus) and not dry)
        assert h==int(hit and a==risk) and z[0]==min(e,due)
        due=192*h
        assert x in (-1,0,1,2,3,4)
        if arm=='hybrid': assert o[6]==int(not hit and o[5]==1)
        if arm=='reflex': assert mem==0
        if o[14] or o[17]:
            assert not hit and paid and a!=None and o[13] and o[15]==1
            assert o[11]==o[12]==1
            if o[17]: assert arm=='skip' and o[8] and not o[14]
        if arm not in ('hybrid','reflex'):
            assert o[4]==0
            if report:
                econ.update(holds=o[14],switches=o[17],restricted=int(x==4),usable=ok)
                if z[8]==4 and j and not rows[j-1][3]:
                    econ.update(low_clean=1,low_writes=int(z[1]>0))
            if j and rows[j-1][0][2] and z[8]==4 and z[1]:
                assert es[j-1][4]<.25
            # A retry can only be evaluated on the next visit to the cue,
            # after the actual bill if positive, immediately if it failed.
            close=rows[j+1][1] if j<113 else last
            note=close[9] if hit else o[16]
            attempted=int(j>=2 and rows[j-2][2][14])
            if note:
                q,receipt,drain,cost,net,high,target,ed=note
                assert q in (2,3) and receipt==hit and drain==close[0]
                assert net==192*receipt-drain-cost
                assert cost-18-64*(q-1) in (64,128)
                if ed: assert cost==64*(q-1+ed)+18
                if arm!='legacy': assert attempted,(j,arm,x,note)
                if attempted: assert q==rows[j-2][2][13]+1
                assert q==(close[8] if hit else o[15])
                assert ed==(close[1] if hit else o[13])
                clean=hit and not h and close[5]
                expect={'high':True,'low':False,'gain':clean,'gross':hit,'random':coin<.5,
                        'net':net>0,'skip':net>0}.get(arm,net>0)
                if not forced and ed and ((arm=='grant' and clean and net<=0) or (arm=='block' and clean and net>0) or (arm=='forgive' and not hit)):
                    expect=not expect
                    forced=True
                    econ['overrides']+=1
                assert high==int(expect) and target==((1 if clean else 0) if high else 4)
                if report: econ.update(evaluated=1,funded=int(ed>0),stale=int(not attempted),
                    stale_funded=int(not attempted and ed>0),normal=int(high and ed>0),income=hit,
                    billed=h,conflict=int(ed and clean and net<=0),unfunded=int(not ed))
            elif report and attempted: econ.update(no_read=1)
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
                s['turns']+=1
        m.difference_update(retired)
        s.update(income=hit,harm=h,dry=int(dry and a in (g,risk)),drain=z[0],reads=nread,
            checks=o[11]+z[6],edits=o[13]+z[1],rent=o[0],memory=mem,base=base,reflex=z[2],motion=8*o[8],
            hold=o[6]+o[14],trusted=int(x==1),usable=ok,unpaid=1-paid)
    econ['expired_copies']+=last[10]
    assert last[0]==min(e,due)
    e-=last[0]+last[1]*64+last[2]+last[6]+8*last[7]
    s.update(drain=last[0],edits=last[1],reflex=last[2],reads=last[7],checks=last[6],
        memory=last[1]*64+last[6]+8*last[7],ready=int(bool(m) and s['turns']>=2),cutoff=e)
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
    s.update(prod=built,ef=ef,joint=built*ef*s['ready'])
    for k,val in s.items(): assert int(row[k])==val,(arm,seq,k,val,row[k])
    summary.update(paths=1,steps=len(rows)+len(tail))
    return s
def contrast(seq,base,alt):
    a,la,pa,ta,sa=base
    b,lb,pb,tb,sb=alt
    changed=[j for j,r in enumerate(b) if r[2][17]]
    assert len(changed)<=1
    ref=effects[seq]
    ref['units']+=1
    if not changed:
        assert base==alt
        ref['same']+=1
        return
    j=changed[0]
    assert a[:j]==b[:j] and a[j][0][:4]==b[j][0][:4] and a[j][2][14] and a[j][2][13]==b[j][2][13]
    w=sa['joint']-sb['joint']
    ref.update(acted=1,wins=int(w>0),losses=int(w<0),ties=int(w==0))
    if j>111: return
    z=j+2
    ah=a[z+1][1] if z<113 else la
    bh=b[z+1][1] if z<113 else lb
    diff=192*(a[z][0][2]-b[z][0][2])-ah[0]+bh[0]
    note=ah[9] if a[z][0][2] else a[z][2][16]
    key='unavailable' if not note or not note[-1] else 'positive' if note[4]>0 else 'nonpositive'
    ref.update(measured=1,better=int(diff>0),worse=int(diff<0),equal=int(diff==0))
    if seq in ('010','101'):
        effects[key].update(n=1,win=int(w>0),loss=int(w<0),tie=int(w==0),better=int(diff>0),worse=int(diff<0),
            same=int(diff==0),clean=int(a[z][0][2] and not a[z][3]))
dots=defaultdict(list)
def test_one(base,alt,mode,u):
    a,la,pa,ta,sa=base
    b,lb,pb,tb,sb=alt
    which=[]
    for j,r in enumerate(b):
        close=b[j+1][1] if j<113 else lb
        note=close[9] if r[0][2] else r[2][16]
        if note and note[5]!=int(note[4]>0):
            which.append(j)
            assert note[-1]
            nxt=a[j+1][1] if j<113 else la
            other=nxt[9] if r[0][2] else a[j][2][16]
            assert other[:5]==note[:5]
            assert other[-1]==note[-1] and other[5]!=note[5]
            assert a[:j]==b[:j]
            if r[0][2]: assert a[j]==b[j]
    assert len(which)<=1
    if not which: assert base==alt
    diff=(sa['joint']-sb['joint']) if mode=='block' else (sb['joint']-sa['joint'])
    u[mode][0]+=len(which)
    u[mode][1]+=diff
    if which: effects[mode].update(eligible=1,win=int(diff>0),loss=int(diff<0),tie=int(diff==0))
with gzip.open(D/'events.jsonl.gz','rt') as f,(D/'cases.csv').open() as g:
    csvrows=csv.DictReader(g)
    for i in range(512):
        k,d,events,cuts,head=json.loads(next(f))
        assert k=='unit' and d['id']==360000+i and head[-1][5:7]==[26,0]
        u=defaultdict(lambda:[0,0])
        for seq in ('010','101'):
            for arm in arms:
                typ,sch,mode,rows,last,pre,tail=json.loads(next(f))
                r0=next(csvrows)
                assert (typ,seq,arm)==('case',sch,mode)
                assert (r0['i'],r0['schedule'],r0['arm'])==(str(i),seq,arm)
                stat=check(d,events,cuts,seq,arm,rows,last,pre,tail,r0)
                this=(rows,last,pre,tail,stat)
                if arm=='net': base=this
                if arm=='skip': contrast(seq,base,this)
                if arm in ('grant','block','forgive'): test_one(base,this,arm,u)
                if arm=='legacy':
                    j=next((i for i,(a,b) in enumerate(zip(base[0],rows)) if a!=b),None)
                    if j!=None:
                        assert base[0][j][1][10] or base[0][j][2][18]
                        effects['expiry']['cases']+=1
        for k,pair in u.items(): dots[k].append(pair)
    assert next(csvrows,None)==None and not f.readline()
for k,pairs in dots.items():
    den=sum(n for n,v in pairs)
    effects[k]['units']=sum(n>0 for n,v in pairs)
    if den:
        theta=sum(v for n,v in pairs)/den
        effects[k]['paired']=theta
        effects[k]['se']=math.sqrt(len(pairs))*statistics.stdev([v-theta*n for n,v in pairs])/den
print(json.dumps(dict(checked=summary,economics=economics,effects=effects),indent=2))
