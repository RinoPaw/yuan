"""Minimal engineering extension. No call to Body.assemble in this experiment."""
import sys, gzip, json, csv
from copy import deepcopy
from pathlib import Path
from itertools import product
sys.path.insert(0,str(Path(__file__).resolve().parent/'source'))
from machine import ORDER,Part
from run import make

KEY='UVCDEFGH'
ORDERED=ORDER+('M',)
SCRIPT='UV'*8+'CD'*23+'C'+'EF'*7+'EFUVCD'+'UVCD'+'EFEF'+'UVCDU'+'U'+'GH'*8+'GHUVCDEF'*2+'U'+'GHUVCDEF'
assert len(SCRIPT)==138
ARMS=('abundant','limit13','limit12','no_uv','no_cd','no_gh','no_ef','seal_ef',
      'empty','aid','reverse','gate_empty','gate_reverse','wire0','sham0','wireR','gate_wire0')
def fork(uv):
    b=make('parts','A','A')[0]
    for k,group in b.rack.items():
        group[0].tag='0'+k
    b.rack['M']=[Part('0M','initial','',16,(0,1))]
    return b

def view(b):
    return ''.join('_' if a is None else str(a) for a in (b.act(c) for c in KEY))

def code(part):
    return ''.join(map(str,part.data)) if part and None not in part.data else '--'

def build(b,t,arm):
    m=b.part('M')
    if not m or None in m.data or not b.e or not b.stock: return None
    for slot in ORDERED:
        q=b.rack[slot]
        if len(q)!=1 or q[0].end-t>=16: continue
        src=q[0]
        link=m.data
        fault=None
        if m.tag=='49M' and (slot=='W0' and arm in ('wire0','gate_wire0','sham0') or
                              slot=='R3' and arm=='wireR'):
            if arm=='sham0': fault='sham'
            else:
                link=link[::-1]
                fault='exchange'
        # The permanent counterexample receives the same signals but uses fixed routing.
        if arm.startswith('gate_'): link=(0,1)
        value=tuple(src.data[k] for k in link)
        if slot=='M' and m.tag=='16M':
            if arm in ('empty','aid','gate_empty'):
                value=(None,None)
                fault='inert'
            if arm in ('reverse','gate_reverse'):
                value=value[::-1]
                fault='crossed'
        raw=b.stock.popleft()
        b.e-=1
        item=Part(str(t)+slot,src.tag,raw,t+48,value)
        q.append(item)
        return [slot,item.tag,src.tag,m.tag,raw,code(src),code(m),''.join(map(str,link)),code(item),fault]
    return None

def span(b,arm,goal,lo,hi,received=0):
    rows=[]
    took=received
    limit=1000 if arm=='abundant' else 12 if arm=='limit12' else 13
    for t in range(lo,hi+1):
        c=SCRIPT[t-1]
        a=b.act(c)
        hit=int(a==goal[c])
        token=str(t) if hit else None
        if hit and 17<=t<=63: took+=1
        seal=(17<=t<=63 and took>limit) or (arm=='seal_ef' and c in 'EF')
        cut=(arm=='no_uv' and t<=16 or arm=='no_cd' and t<=63 and c in 'CD' or
             arm=='no_ef' and c in 'EF' or arm=='no_gh' and c in 'GH')
        bank=b.rack['R'+str(KEY.index(c)//2)]
        waiting=bank[1] if len(bank)==2 else None
        op=b.use(c,hit,token,seal,cut)
        made=build(b,t,arm)
        gone=b.retire(t)
        share=None
        if (waiting and len(bank)==2 and bank[1] is waiting and op['value'] is not None
                and op['value']!=a and b.e):
            idx=KEY.index(c)%2
            z=list(waiting.data)
            z[idx]=op['value']
            waiting.data=tuple(z)
            b.e-=1
            share=waiting.tag
        intervention=None
        if t==64 and arm=='aid':
            p=b.part('M')
            assert p.tag=='49M' and code(p)=='--'
            b.rack['M'][0]=Part('aid49M','external','external',p.end,(0,1))
            intervention='aid49M'
        rows.append([t,c,a,hit,op['paid'],b.e,len(b.stock),b.sealed,op['reader'],
                     op['writer'],op['value'],made,gone,share,intervention,
                     view(b) if t in (16,63,64,77,83,97,113,121,130,138) else None])
    return rows

def dump(f,obj):
    f.write(json.dumps(obj,separators=(',',':'))+'\n')

def trial(out):
    out.mkdir()
    n=0
    with gzip.open(out/'events.jsonl.gz','wt',compresslevel=2) as f,(out/'metrics.csv').open('w',newline='') as ff:
        w=csv.writer(ff)
        w.writerow('arm world hitsCD builtM readyM supplyM2 w0raw m2products at77 at97 at113 at130 probe4 actual4 final8 full missing unpowered'.split())
        for arm in ARMS:
            for uv in ('12','21'):
                seed=fork(uv)
                first=span(seed,arm,dict(zip('UV',map(int,uv))),1,16)
                dump(f,['first',arm,uv,first])
                for cd in (''.join(x) for x in product('12345',repeat=2)):
                    body=deepcopy(seed)
                    second=span(body,arm,dict(zip('UVCD',map(int,uv+cd))),17,63)
                    dump(f,['second',cd,second])
                    for ef in ('66','67','76','77'):
                        b=deepcopy(body)
                        k=uv+cd+ef
                        third=span(b,arm,dict(zip('UVCDEF',map(int,k))),64,97)
                        dump(f,['third',ef,third])
                        head=first+second+third
                        for gh in ('66','67','76','77'):
                            z=deepcopy(b)
                            world=k+gh
                            end=span(z,arm,dict(zip(KEY,map(int,world))),98,138)
                            dump(f,['last',gh,end])
                            rows=head+end
                            units=[r[11] for r in rows if r[11]]
                            makers=[p for p in units if p[0]=='M']
                            made_by_second=[p for p in units if p[3] in ('49M','aid49M')]
                            w0=next((p[4] for p in made_by_second if p[0]=='W0'),'-')
                            visits=lambda t: ''.join('_' if r[2] is None else str(r[2]) for r in rows[t-1:t+7])
                            goal=gh+k
                            a77,a97,a113,a130=[rows[t-1][-1] for t in (77,97,113,130)]
                            full=int(a77[:6]==a97[:6]==k and a113==world and visits(114)==visits(131)==goal
                                     and len([p for p in makers if int(p[4])<=130 and p[8]!='--' and int(p[1][:-1])<=130])>=4)
                            w.writerow([arm,world,sum(r[3] for r in second),len(makers),
                                        sum(p[8]!='--' for p in makers),makers[1][4] if len(makers)>1 else '-',
                                        w0,len(made_by_second),a77,a97,a113,a130,int(a113[6:]==gh),
                                        int(visits(114)==goal),int(visits(131)==goal),full,
                                        sum(r[2] is None for r in rows),sum(1-r[4] for r in rows)])
                            n+=1
            print(arm,n,flush=True)
    (out/'environment.json').write_text(json.dumps(dict(python=sys.version,arms=ARMS,schedule=SCRIPT,
        receipt='time of intake, t in this same history',fields='t cue a hit paid e stock sealed reader writer value build expired sync aid view',
        build='slot id source maker raw source_data maker_data read_order payload intervention',n=n),indent=2)+'\n')
if __name__=='__main__':
    trial(Path(sys.argv[1]))
