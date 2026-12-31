"""A. Four receipt interventions, equal replacement, and delayed writer cut."""
import copy,random
from collections import Counter
from common import *
check_sources()
OUT=Path(sys.argv[1])
sys.path.insert(0,dep('memory-handoff'))
sys.argv=[sys.argv[0],dep('finite-maker'),str(OUT),dep('adaptive-trust'),dep('query-value'),dep('supply-switch')]
import receipt
H=receipt.h
S=H.s
E=S.E
H.N,H.OFFSET=256,90000
assert E.SCRIPT=='UV'*8+'CD'*57+'EF'*8
E.SCRIPT+=('EF'*140)[:279]
assert len(E.SCRIPT)==425
WINDOWS={'short':(17,40),'early':(17,48),'late':(131,146)}
from machine import Body
use0=Body.use

# Body.use always credits 3 before testing ability to pay. Only cancel
# this exact credit. Temporary value inside this adapter is not observed.
def intake(self,cue,flow,token,sealed,disconnected):
    if flow and getattr(self,'within',False):
        self.receipts+=1
        if self.mode in ('energy','both'):
            self.e-=3
        if self.mode in ('material','both'):
            sealed=True
        if self.mode=='replace':
            token='sub'+token
    return use0(self,cue,flow,token,sealed,disconnected)
Body.use=intake

class Twin(S.Agent):
    def signal(self,a,flow):
        tag,v=super().signal(a,flow)
        if self.t>180 and tag and self.mode in ('block','sham'):
            w=self.part('W'+str(a))
            assert tag==w.tag
            if 131<=int(w.raw)<=146:
                self.calls+=1
                if v!=a:
                    self.changes+=1
                if self.mode=='block':
                    v=a
        return tag,v

def opportunity(b,t):
    if not b.part('M'):return ''
    for k in E.ORDERED:
        q=b.rack[k]
        if len(q)==1 and q[0].end-t<16:return k
    return ''

def target_list(d):
    g=dict(zip('EF',map(int,d['ef'])))
    rng=random.Random('writer-shift-v1-'+str(d['id']))
    new={k:(v+rng.randrange(1,8))%8 for k,v in g.items()}
    plan={131:g,163:new}
    rng=random.Random('writer-delay-v1-'+str(d['id']))
    for i in range(7):
        new={k:(v+rng.randrange(1,8))%8 for k,v in new.items()}
        plan[181+35*i]=new
    return plan

def life(initial,events,cuts,order,plan,window,mode):
    b=copy.deepcopy(initial)
    b.__class__=Twin
    b.arm='light';b.count=Counter();b.extra=0
    b.mode=mode;b.calls=b.changes=b.receipts=0
    lo,hi=WINDOWS[window]
    bill=None
    log=[];tests=[];turns=prod=0
    for t in range(17,426):
        b.t=t
        b.within=lo<=t<=hi
        if t==lo: start=(len(b.stock),b.balance())
        old=len(b.stock)
        before=b.balance()
        slot=opportunity(b,t)
        settle=obs=None
        if t<=130:
            j=t-17;c='CD'[j%2]
            g,bad,dry,luck,coin,jump=events[j]
            shortage=order[int(j>=cuts[0])+int(j>=cuts[1])]=='1' and dry
            settle=b.settle(bill)
            a=b.act(c)
            hit=int(a is not None and (a in (g,bad) or luck) and not shortage)
            b.coin=coin
            goal={c:a if hit else -1}
            bill=(c,a,hit,int(hit and a==bad))
        else:
            if t in plan: goal=plan[t]; begin=t
        r=E.span(b,'abundant',goal,t,t)[0]
        p=S.P.pack(r)
        new=r[11]
        base=64*(r[4]+int(bool(new))+int(bool(r[13])))
        extra=0
        if t<=130:
            assert (r[2],r[3])==(a,hit)
            obs=b.obs
            extra=(obs[0]+obs[11]+settle[6]+(obs[4]+obs[12]+settle[7])*8+
                   (obs[13]+settle[1])*64+settle[2]+settle[0]+obs[8]*8)
            turns+=int(bool(new and new[0]=='M' and new[8]=='01'))
        else:
            if t<=146 and new and new[0]!='M' and new[3] not in ('0M','16M'):prod=1
            delta=t-begin
            n=14 if begin==131 else 16
            if delta==n-1: pre=tuple(b.act(k) for k in 'EF')
            if delta==n+1: tests.append(int(pre==tuple(goal.values()) and log[-1][0][2] and r[3]))
        me=int(r[3] and not(b.within and mode in ('material','both')))
        en=int(r[3] and not(b.within and mode in ('energy','both')))
        assert len(b.stock)==old+me-int(bool(new))>=0
        assert b.balance()==before+192*en-base-extra>=0
        if new: assert new[0]==slot
        log.append([p,b.balance(),slot,extra,obs,settle])
        if t==130:
            last=b.settle(bill)
            assert b.balance()==log[-1][1]-last[0]-64*last[1]-last[2]-last[6]-8*last[7]
            ready=int(E.code(b.part('M'))=='01' and turns>=2)
    assert len(tests)==9
    stats=dict(stock=start[0],wallet=start[1],receipts=b.receipts,ready=ready,prod=prod,
               joint=ready*prod*tests[0],end=ready*prod*int(all(tests)),last_test=tests[-1],
               called=b.calls,edited=b.changes)
    return stats,log,last,tests

def project(row):
    p=row[0]
    return (p[1:5],p[6:9],(p[9][:4]+p[9][5:] if p[9] else None),p[10:],row[1:])
def compare(ref,log,window,mode):
    lo,hi=WINDOWS[window]
    withheld=0; slack=10**6; changes={}
    for x,y in zip(ref,log):
        p,q=x[0],y[0]
        t=p[0]
        if t<lo:assert x==y
        if t>=lo:
            withheld+=int(t<=hi and p[2])
            slack=min(slack,p[5]-withheld)
            if p[5]<withheld:changes.setdefault('pred',t)
        if q[0]!=t:raise AssertionError
        if x[0][9]!=y[0][9] and (not p[9] or not q[9] or p[9][1]!=q[9][1]):
            changes.setdefault('build',t)
        if p[7]!=q[7]:changes.setdefault('writer',t)
        if p[1]!=q[1]:changes.setdefault('action',t)
        if p[3] and not q[3]:changes.setdefault('unpaid',t)
        if project(x)!=project(y):changes.setdefault('different',t)
    if mode=='material':
        assert changes.get('pred')==changes.get('build')==changes.get('different'),changes
    if mode=='replace':assert 'different' not in changes
    if mode=='sham':assert log==ref
    return dict(margin=slack,**{k:changes.get(k,0) for k in ('pred','build','writer','action','unpaid','different')})

def main():
    OUT.mkdir()
    starts=[0,1]*(H.N//2)
    random.Random('handoff-v1-90000').shuffle(starts)
    with (OUT/'cases.csv').open('x',newline='') as f, archive(OUT/'events.jsonl.gz') as out:
        table=Table(f)
        for i,start in enumerate(starts):
            d,events,cuts,initial,head=H.prepare(i,start)
            assert d['id']==410000+i
            plan=target_list(d)
            dump(out,['world',d,events,cuts,plan])
            for seq in ('010','101'):
                refstats,ref,final,marks=life(initial,events,cuts,seq,plan,'late','full')
                ctrl,(trace,last,ans,tail)=S.sample(initial,d,events,cuts,seq,'light')
                assert [x[0] for x in trace]+tail==[x[0] for x in ref[:130]]
                assert ctrl['joint']==refstats['joint'] and last==final
                dump(out,['ref',seq,ref,final,marks])
                for w,(lo,hi) in WINDOWS.items():
                    a=refstats.copy()
                    a['stock'],a['wallet']=(0,26*64) if lo==17 else (refstats['stock'],refstats['wallet'])
                    a['receipts']=sum(p[0][2] for p in ref[lo-17:hi-16])
                    key=dict(world=d['id'],order=seq,window=w)
                    table.put(dict(**key,arm='full',**a,**compare(ref,ref,w,'full')))
                    for mode in ('material','energy','both','replace')+(('sham','block') if w=='late' else ()):
                        stat,log,last,marks=life(initial,events,cuts,seq,plan,w,mode)
                        diff=compare(ref,log,w,mode)
                        if mode in ('sham','replace') or not diff['different']:
                            assert stat['end']==a['end'] and last==final
                        table.put(dict(**key,arm=mode,**stat,**diff))
                        dump(out,[seq,w,mode,log,last,marks])
            if i%32==31:print(i+1,flush=True)
if __name__=='__main__':
    main()
