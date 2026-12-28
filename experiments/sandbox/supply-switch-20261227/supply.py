"""Supply switching in one life, development only, fixed before inspection.
python3 -B supply.py ../finite-maker-20261227 out ../adaptive-trust-20261227 ../query-value-20261227

384 paired dev worlds 320000..320383. No reset within a life. Replay
two complementary schedules 010 and 101 plus 000 and 111 on each
world. 1 enables q<0.15 stockouts. Wrong actions still sometimes
pay and the second port still bills the body the next step. Switch
times jitter independently of target changes. Never pass the supply
mask, shortage cause, target, phase boundaries or task time to policy.
The controls and outcome reuse the old hardware, energy and timing.
One 1/64-unit rent per nonempty physical tag per CD use. Each edit
changes every physical copy for one unit each. Check presence for 1/64
and decode nonempty for 1/8. No persistent software shadow of a tag.
Immediate bill processing is shared. The old hybrid has its original
prices. All rules, probes and leak probability are designer-supplied.

0 idle, 2 waiting to evaluate a held action, 1 trusted after clean retry.
Cold miss probes with probability .25. Probe stores only a pending flag.
Learn switches on trust after the next good unbilled receipt, defaults
to one retry when trusted and leaks on .125 of subsequent clean visits.
Next miss during pending consumes trust and takes the usual miss action.
If a write is denied the old value may persist, measured, never rescued.
A coin is drawn by the common world before the action. The previous
coin is used for leak only on clean success. No access to the next bill.
Baselines include identical probe without promotion, always try once,
free random holds at .25 or .50, pure reflex and the old hybrid.

Primary endpoint is joint continuity, manufacture and actual new learning.
Primary statistic is mean of the two switched outcomes WITHIN each
world, paired vs hybrid, reflex, probe and fixed cheap controls. Require
>2 paired SE versus each for a general advantage. Keep all deaths.
Secondary tracking measures the fraction with a trusted current cue
at the last 12 steps of each block. Use the matched 101 minus 010
contrast with sign reversed in middle, all worlds, not survivor-only.
Report also the intersection with intact usable hardware in both
paired runs, separate entries into trust after renewed shortage and
cost of memory. A response is not sufficient evidence of a benefit.
"""
import sys,random,json,gzip,csv,statistics,math
from pathlib import Path
from collections import Counter
from copy import deepcopy
sys.path.insert(0,str(Path(sys.argv[4]).resolve()))
import value_v2 as v
E=v.engine
P=v.prev
ROOT=Path(sys.argv[2])
N=384
ARMS=('reflex','hybrid','coin25','coin50','once','probe','learn')
DYNAMIC=('once','probe','learn')
SCHEDULES=('010','101','000','111')
v.TAGS+=('hybrid',)
class Agent(v.Paid):
    checking=False
    # Temporary per-transaction ledger. No earlier record is read by the policy.
    def access(self,k):
        if not self.rack['R3'] or not self.charge(1): return -1
        self.checks+=1
        x=self.rack['R3'][0].data[k]
        if x==0: return 0
        if not self.charge(8): return -1
        self.decodes+=1
        return x
    def settle(self,bill):
        self.checks=self.decodes=0
        if bill==None: return [0]*8
        mode=self.arm
        self.arm='reflex'
        z=super().settle(bill)
        self.arm=mode
        c,a,hit,harm=bill
        k='CD'.index(c)
        if mode=='hybrid':
            z[1]=self.edit(k,3,int(hit and not harm and self.act(c)==a and a!=None))
        elif mode in DYNAMIC and hit:
            x=self.access(k)
            if x>0:
                clean=not harm and self.act(c)==a and a!=None
                trusted=clean and mode=='learn' and (x==2 or (x==1 and self.coin>=.125))
                z[1]=self.edit(k,3,int(trusted))
        z.extend([self.checks,self.decodes])
        return z
    def use(self,cue,flow,token,sealed,disconnected):
        if cue not in 'CD': return super().use(cue,flow,token,sealed,disconnected)
        self.checks=self.decodes=self.n_ed=self.kept=0
        self.k='CD'.index(cue)
        self.checking=True
        result=super().use(cue,flow,token,sealed,disconnected)
        self.checking=False
        self.obs+=[self.checks,self.decodes,self.n_ed,self.kept]
        return result
    def signal(self,action,flow):
        if not self.checking or flow: return super().signal(action,flow)
        mode=self.arm
        if mode in DYNAMIC:
            x=self.access(self.k)
            if x==2:
                self.n_ed=self.edit(self.k,3,0)
            elif x==1 or (x==0 and (mode=='once' or self.coin<.25)):
                self.n_ed=self.edit(self.k,3,2)
                self.kept=int(self.n_ed>0)
        elif mode in ('coin25','coin50'):
            self.kept=int(self.coin<(.25 if mode=='coin25' else .5))
        if self.kept: return None,None
        return super().signal(action,flow)

def setup(i,start):
    d,events=v.make_world(20000+i,start)
    rng=random.Random('supply-order-v1-%04d'%i)
    cuts=[rng.randint(32,43),rng.randint(71,82)]
    initial=E.fork(d['uv'])
    head=E.span(initial,'abundant',dict(zip('UV',map(int,d['uv']))),1,16)
    assert initial.e==26 and not initial.stock and initial.part('R3').data==(0,0)
    return d,events,cuts,initial,head
def monitor(b,k):
    # Logging only. No controller access to these values.
    a=b.act('CD'[k])
    cell=b.part('R3')
    x=cell.data[k] if cell else -1
    hardware=int(bool(cell and a!=None and b.part('W'+str(a)) and b.e>0))
    return x,hardware
def sample(initial,d,events,cuts,seq,arm):
    b=deepcopy(initial)
    b.__class__=Agent
    b.count=Counter()
    b.arm=arm
    b.extra=0
    s=Counter()
    bill=None
    trace=[]
    for j,(g,bad,dry,luck,coin,jump) in enumerate(events):
        k=j%2
        c='CD'[k]
        block=int(j>=cuts[0])+int(j>=cuts[1])
        shortage=int(seq[block]=='1' and dry)
        before=b.balance()
        settle=b.settle(bill)
        x,available=monitor(b,k)
        a=b.act(c)
        hit=int(a!=None and (a in (g,bad) or luck) and not shortage)
        b.coin=coin
        r=E.span(b,'abundant',{c:a if hit else -1},17+j,17+j)[0]
        assert (r[2],r[3])==(a,hit)
        harm=int(hit and a==bad)
        bill=(c,a,hit,harm)
        ob=b.obs
        assert not (ob[1] or ob[7] or ob[9])
        paid=ob[4]+ob[12]+settle[7]
        edits=ob[13]+settle[1]
        sense=ob[11]+settle[6]
        mem=ob[0]+sense+paid*8+edits*64
        base=64*(r[4]+int(bool(r[11]))+int(bool(r[13])))
        cost=mem+base+settle[2]+settle[0]+ob[8]*8
        assert before+192*hit-cost==b.balance()>=0
        s.update(income=hit,harm=harm,dry=int(shortage and a in (g,bad)),drain=settle[0],
            reads=paid,checks=sense,edits=edits,rent=ob[0],memory=mem,base=base,reflex=settle[2],
            motion=8*ob[8],hold=ob[6]+ob[14],trusted=int(x==1),usable=available,unpaid=1-r[4])
        if r[11] and r[11][0]=='M' and r[11][8]=='01': s['turns']+=1
        trace.append([P.pack(r),settle,ob,harm,b.balance(),x,available,mem])
    last=b.settle(bill)
    s.update(checks=last[6],reads=last[7],edits=last[1],memory=last[1]*64+last[6]+8*last[7],
        reflex=last[2],drain=last[0],cutoff=b.balance(),denied=b.count['denied'],forgot=b.count['forgot'])
    assert s['memory']==s['edits']*64+s['reads']*8+s['checks']+s['rent']
    assert s['cutoff']==26*64+192*s['income']-sum(s[k] for k in ['base','motion','reflex','memory','drain'])
    s['ready']=int(E.code(b.part('M'))=='01' and s['turns']>=2)
    goal=dict(zip('EF',map(int,d['ef'])))
    tail=E.span(b,'abundant',goal,131,144)
    ans=(b.act('E'),b.act('F'))
    tail+=E.span(b,'abundant',goal,145,146)
    s['prod']=int(any(r[11] and r[11][0]!='M' and r[11][3] not in ('0M','16M') for r in tail))
    s['ef']=int(ans==tuple(map(int,d['ef'])) and tail[14][3] and tail[15][3])
    s['joint']=s['prod']*s['ef']*s['ready']
    return s,[trace,last,ans,[P.pack(r) for r in tail]]
FIELDS='joint ready prod ef turns income harm dry drain reads checks edits rent memory base reflex motion hold trusted usable unpaid cutoff denied forgot'.split()
def main():
    ROOT.mkdir()
    starts=[0,1]*(N//2)
    random.Random('shortage-v1').shuffle(starts)
    data={}
    with gzip.open(ROOT/'events.jsonl.gz','wt',compresslevel=2) as f,(ROOT/'cases.csv').open('w',newline='') as g:
        def log(row): f.write(json.dumps(row,separators=(',',':'))+'\n')
        w=csv.writer(g)
        w.writerow(['i','schedule','arm']+FIELDS)
        for i,start in enumerate(starts):
            d,events,cuts,initial,head=setup(i,start)
            log(['unit',d,events,cuts,head])
            for seq in SCHEDULES:
                for arm in ARMS:
                    s,trace=sample(initial,d,events,cuts,seq,arm)
                    data[i,seq,arm]=s
                    log(['case',seq,arm]+trace)
                    w.writerow([i,seq,arm]+[s[k] for k in FIELDS])
            if (i+1)%48==0: print(i+1,flush=True)
    results={}
    for label,seqs in [(z,[z]) for z in SCHEDULES]+[('switch',SCHEDULES[:2])]:
        sums={a:{k:sum(data[i,q,a][k] for i in range(N) for q in seqs) for k in FIELDS} for a in ARMS}
        pairs={}
        for a in ARMS:
            if a=='learn': continue
            pairs[a]=P.delta([sum(data[i,q,'learn']['joint']-data[i,q,a]['joint'] for q in seqs)/len(seqs) for i in range(N)])
        results[label]=dict(totals=sums,pairs=pairs)
    (ROOT/'summary.json').write_text(json.dumps(results,indent=2)+'\n')
    print('completed',len(data))
if __name__=='__main__': main()
