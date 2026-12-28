"""Independent entry checks and trajectory-level paired contrasts.
python3 -B check.py out 1  OR  python3 -B check.py second 2
Reuses only the previous block's independent per-step accounting function.
"""
import sys,json,csv,gzip,math,statistics
from collections import Counter,defaultdict
from pathlib import Path
D=Path(sys.argv[1])
second=sys.argv[2]=='2'
count=Counter()
source=Path('../supply-switch-20261227/audit2.py').read_text()
fn='def check('+source.split('def check(',1)[1].split('def analyze(',1)[0]
assert fn.count('x in (-1,0,1,2)')==1
exec(compile(fn.replace('x in (-1,0,1,2)','x in (-1,0,1,2,5)'),'<previous-check>','exec'))
if second:
    n,start=480,390000
    arms=('hybrid','none','birth','both','each','sample','quarter','clean','light')
    schedules=('010','101')
    contrasts=[('clean','sample'),('clean','birth'),('clean','hybrid'),('clean','both'),('clean','each'),('light','quarter'),('light','hybrid'),('quarter','birth'),('both','none'),('both','hybrid')]
else:
    n,start=384,370000
    arms=('hybrid','none','both','random','current','other')
    schedules=('010','101','000','111')
    contrasts=[('other','hybrid'),('none','hybrid'),('other','random'),('other','none'),('both','none')]
tally=defaultdict(Counter)
cal=defaultdict(Counter)
data={}
def examine(rows,last,seq,arm,events):
    total=Counter()
    for j,(r,z,o,h,e,x,ok,mem) in enumerate(rows):
        k=j%2
        total.update(links=int(bool(r[11]))+z[4])
        assert not o[14] and o[6]==int(not r[2] and o[5]==1)
        if second and arm not in ('hybrid','none'): assert not r[11] and not z[4]
        assert not o[11]
        reads=edits=0
        for ix,event in enumerate(o[15:]):
            if not event: continue
            slot='R1' if ix else 'R3'
            old,new,cur,spare,ids,rd,wr,after=event[:8]
            assert old in r[10] and old.endswith(slot) and new.endswith(slot)
            assert len(set(ids))==len(ids) and wr<=len(ids)
            diff=[a for a in (0,1) if cur[a]!=spare[a]]
            out=list(spare)
            if not ix:
                if second: assert not ids and not rd and not wr
                else:
                    assert ids=={'hybrid':[],'none':[],'other':[1-k],'current':[k],'both':[1-k,k],'random':[int(events[j][4]<.5)]}[arm]
                    assert rd in (0,2,4) and rd<=2*len(ids)
                    changed=[a for a in ids[:rd//2] if a in diff]
                    assert wr<=len(changed)
                    for a in changed[:wr]: out[a]=cur[a]
            else:
                scores=event[8]
                if arm in ('hybrid','none','birth'): assert not ids and not rd and not wr
                assert rd in (0,4,6) and (rd==6)==(scores!=None)
                picks=list(diff) if rd else []
                if events[j][4]<.5: picks.reverse()
                if scores!=None:
                    assert diff and set(scores)<=set([0,1,2])
                    if arm in ('local','rank','value','weak'):
                        picks.sort(key=lambda a:scores[a],reverse=arm!='weak')
                    if arm=='value': picks=[a for a in picks if scores[a]>0]
                    if len(diff)==2 and scores[0]!=scores[1]: total['rankable']+=1
                    if arm=='blind':
                        # Observer-only, not used by the controller. Assess both
                        # prospective actions on their next exogenous opportunity.
                        for a in diff:
                            f=j+(2 if a==k else 1)
                            if f>=114: continue
                            g,bad,dry,bonus,_,_=events[f]
                            blocked=dry and seq[int(f>=cuts[0])+int(f>=cuts[1])]=='1'
                            def clean(v): return int(v!=None and not blocked and v!=bad and (v==g or bonus))
                            cal[scores[a]].update(n=1,old=clean(cur[a]),spare=clean(spare[a]))
                assert ids==(picks if arm=='both' else picks[:1])
                for a in ids[:wr]: out[a]=cur[a]
            assert after==out
            reads+=rd
            edits+=wr
            total.update({slot+'events':1,slot+'mismatch':len(diff),slot+'double':int(len(diff)==2),
                   slot+'writes':wr,slot+'reads':rd,slot+'left':sum(cur[k]!=after[k] for k in (0,1))})
        assert reads==o[12] and edits==o[13]
    if arm in ('each','sample','quarter','clean','light'):
        assert not rows[0][1][8]
        for j,(r,z,o,h,e,x,ok,mem) in enumerate(rows):
            assert not o[16]
            close=rows[j+1][1] if j<113 else last
            note=close[8]
            if note==None:
                assert close[7]==0
                continue
            k,ask,active,spare,read,wrote,after=note
            assert j%2==k and read==close[7] and read in (0,2)
            clean=bool(r[2] and not h and close[5])
            u=events[j][4]
            assert ask==int({'each':True,'clean':clean,'light':clean and u<.25,'sample':u<.50,'quarter':u<.25}[arm])
            assert not read or ask
            corrected=list(spare)
            if wrote:
                assert read and close[1]>=wrote and spare[k]!=active[k]
                corrected[k]=active[k]
            assert corrected==after
            total.update(opportunities=1,requests=ask,reads=read,writes=wrote,unpaid=int(ask and not read))
    return total
with gzip.open(D/'events.jsonl.gz','rt') as f,(D/'cases.csv').open() as g:
    csvrows=csv.DictReader(g)
    for i in range(n):
        typ,d,events,cuts,head=json.loads(next(f))
        assert typ=='unit' and d['id']==start+i and head[-1][5:7]==[26,0]
        prefix={}
        for seq in schedules:
            for arm in arms:
                kind,name,mode,rows,last,pre,tail=json.loads(next(f))
                entry=next(csvrows)
                assert (kind,seq,arm)==('case',name,mode)
                assert (entry['i'],entry['schedule'],entry['arm'])==(str(i),seq,arm)
                check(rows,last,pre,tail,seq,'hybrid',d,events,cuts,entry)
                extra=examine(rows,last,seq,arm,events)
                extra['links']+=last[4]
                if seq in schedules[:2]:
                    tally[arm].update(extra)
                    data[i,seq,arm]=dict(passrate=int(entry['joint']),expense=int(entry['memory'])/64+extra['links'],
                                income=int(entry['income']),finish=int(entry['cutoff'])/64)
                    prefix[seq[0],arm]=rows[:cuts[0]]
                else:
                    assert prefix[seq[0],arm]==rows[:cuts[0]]
                    count['prefixes']+=1
    assert next(csvrows,None)==None and not f.readline()
def paired(v):
    return [statistics.mean(v),statistics.stdev(v)/math.sqrt(len(v)),sum(x>0 for x in v),sum(x<0 for x in v)]
def av(i,a,m): return sum(data[i,q,a][m] for q in schedules[:2])/2
metrics=('passrate','expense','income','finish')
stats={a:{m:statistics.mean(av(i,a,m) for i in range(n)) for m in metrics} for a in arms}
pairs={a+'_'+b:{m:paired([av(i,a,m)-av(i,b,m) for i in range(n)]) for m in metrics} for a,b in contrasts}
print(json.dumps(dict(checked=count,summary=stats,totals=tally,pairs=pairs,calibration=cal),indent=2))
