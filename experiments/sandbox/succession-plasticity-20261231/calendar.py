"""A2: change the measurement window, then directly interrupt the corresponding writers."""
import random
from common import *
import resources as A

N=128
A.H.OFFSET=110000
A.H.N=N
OUT=A.OUT
SLOTS={'old':(131,146),'shift':(148,163)}
original=A.Twin.signal

def test(initial,events,cuts,seq,plan,mode,gate):
    touches=[]
    def signal(self,a,hit):
        tag,v=original(self,a,hit)
        if tag and self.t>180 and v!=a:
            w=self.part('W'+str(a))
            birth=w.end-48
            assert tag==str(birth)+'W'+str(a)
            touches.append((self.t,tag,birth,a,v))
            if gate in SLOTS and SLOTS[gate][0]<=birth<=SLOTS[gate][1]:
                v=a
        return tag,v
    A.Twin.signal=signal
    try:
        stat,log,last,marks=A.life(initial,events,cuts,seq,plan,'early',mode)
    finally:
        A.Twin.signal=original
    assert len(marks)==9
    built={p[0]:p[9] for p,*_ in log if p[9] and p[9][3] not in ('0M','16M') and p[9][0]!='M'}
    passed=int(all(marks))
    row={'Y':passed,'ready':stat['ready'],'orig':stat['end']}
    for name,(lo,hi) in SLOTS.items():
        row[name]=int(any(lo<=t<=hi for t in built) and stat['ready'] and passed)
        row['use_'+name]=int(any(lo<=b<=hi for _,_,b,_,_ in touches))
    assert row['old']==row['orig']
    fresh=[(t,b) for t,tag,b,a,v in touches if b>=131 and b in built and built[b][1]==tag]
    row['actual']=int(stat['ready'] and passed and bool(fresh))
    return row,log,last,marks,touches

def main():
    OUT.mkdir()
    starts=[0,1]*(N//2)
    random.Random('handoff-v1-110000').shuffle(starts)
    with (OUT/'calendar.csv').open('x',newline='') as f, archive(OUT/'events.jsonl.gz') as out:
        tab=Table(f)
        for i,start in enumerate(starts):
            d,events,cuts,initial,head=A.H.prepare(i,start)
            assert d['id']==430000+i
            plan=A.target_list(d)
            dump(out,['unit',d,events,cuts,plan])
            for q in ('010','101'):
                for mode in ('full','material'):
                    key=dict(world=d['id'],order=q,mode=mode)
                    ref,log,last,marks,uses=test(initial,events,cuts,q,plan,mode,'monitor')
                    base=A.life(initial,events,cuts,q,plan,'early',mode)
                    assert (log,last,marks)==base[1:]
                    dump(out,[q,mode,'monitor',log,last,marks,uses])
                    for k in SLOTS:
                        r,sub,z,y,hits=test(initial,events,cuts,q,plan,mode,k)
                        assert log[:164]==sub[:164] and z==last
                        assert r['Y']<=ref['Y'] or any(row[0][1]!=o[0][1] for row,o in zip(log,sub))
                        if not ref['use_'+k]:assert sub==log
                        ref['block_'+k]=r['Y']
                        dump(out,[q,mode,k,sub[164:],y,hits])
                    tab.put(dict(**key,**ref))
            if i%32==31:print(i+1,flush=True)
if __name__=='__main__':main()
