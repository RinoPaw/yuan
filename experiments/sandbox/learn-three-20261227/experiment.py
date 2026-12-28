"""Run one continuous body through two turnovers, no simulator edits."""
import csv, gzip, json, sys
from pathlib import Path
from copy import deepcopy
from itertools import product
from hashlib import sha256
from dataclasses import asdict
sys.path.insert(0, str(Path(__file__).resolve().parent / 'source'))
from run import make, advance
from machine import ORDER, Part

OLD = Path('../learn-twice-20261226')
NATIVE = ('live','no_cd','seal_cd','cut','sham','w7','resident','rescue','no_ef')
RINGS = {'fixed':'01234567','cycle8':'01234567','cycle2':'34','cycle5':'12345'}
POL = [name+'_'+a+b for name,s in RINGS.items() for a,b in product(s,repeat=2)]
ARMS = NATIVE + tuple(POL)
FUTURES=('66','67','76','77')


def first(uv, permanent):
    kind = 'battery' if permanent else 'parts'
    return advance(make(kind,'A',kind+uv+'A'), uv,16)


def compact(r):
    m=r['built']
    return [r['t'],r['cue'],r['a'],r['hit'],r['paid'],r['e'],r['stock'],r['sealed'],
            r['reader'],r['writer'],r['value'],
            [m['slot'],m['raw'],m['src'],m['data']] if m else None, r['retired']]


def output(b, keys):
    return ''.join('_' if b.act(k)==None else str(b.act(k)) for k in keys)


def drive(h, goal, c, t, arm, selected, forced=None):
    b, owner, _, _ = h
    if forced is not None:
        p,i=b.sense(c)
        assert p is not None and t<=63
        p.data=(p.data[0],forced) if i else (forced,p.data[1])
    action=b.act(c)
    hit=int(action==goal[c])
    raw=owner+'/m'+str(t) if hit else None
    cut=(arm=='no_cd' and c in 'CD' and t<=63) or (arm=='no_ef' and c in 'EF' and t>=64)
    seal=(arm=='seal_cd' and c in 'CD' and t<=63)
    u=b.use(c,hit,raw,seal,cut)
    blank=()
    if t<=63 and arm=='w7':
        blank=('W7',)
    if t<=63 and arm in ('cut','rescue','resident') and selected is None and b.stock:
        z=int(b.stock[0].rsplit('m',1)[1])
        # A target is declared by the receipt, not by the success of the next task.
        if goal['visit'][z] in 'CD':
            blank=('W2','W3','W4','W5')
    made=b.assemble(t,blank,arm=='sham' and t<=63)
    if made and made['slot'] in blank:
        selected=made['slot']
    gone=b.retire(t)
    row=dict(t=t,cue=c,a=action,hit=hit,token=raw,**u,built=made,retired=gone,
             e=b.e,stock=len(b.stock),sealed=b.sealed)
    return row,selected


def middle(seed,uv,cd,old,arm,ref):
    h=deepcopy(seed)
    goal=dict(zip('UVCD',map(int,uv+cd)))
    visit={r['t']:r['cue'] for r in h[2]}
    goal['visit']=visit
    selected=None
    logs=[]
    script=None
    if arm in POL:
        name,ab=arm.split('_')
        script={c:int(x) for c,x in zip('CD',ab)}
        ring=RINGS[name]
    for t in range(17,64):
        c=('UV' if old==4 and t in (17,18,31,32) else 'CD')[(t+1)%2]
        visit[t]=c
        forced=None
        if script and c in 'CD':
            forced=script[c]
            if name!='fixed':
                script[c]=int(ring[(ring.index(str(forced))+1)%len(ring)])
        r,selected=drive(h,goal,c,t,arm,selected,forced)
        logs.append(compact(r))
        if ref and t<=32:
            r['preview']=[h[0].act(c0) for c0 in 'CDUV']
            assert json.loads(json.dumps(r))==ref[t-1]
    return h,logs,selected,goal


def dump_line(f, x):
    f.write(json.dumps(x,separators=(',',':'))+'\n')


def compact_fork(h):
    # Observer logs are immutable, do not duplicate them into the live body.
    return deepcopy(h[0]),h[1],None,None


def main(out):
    out.mkdir()
    for key in ('machine.py','run.py'):
        assert Path('source',key).read_bytes()==(OLD/key).read_bytes()
    metadata={'version':sys.version,'arms':ARMS,'order':ORDER,'source':str(OLD)}
    ref={}
    with (OLD/'out/events.jsonl').open() as f:
        for line in f:
            d=json.loads(line)
            if d['kind']=='parts' and d['arm']=='intact':
                ref[d['world']]=d['log']
    assert len(ref)==8
    total=0
    with gzip.open(out/'events.jsonl.gz','wt',compresslevel=2) as f,(out/'metrics.csv').open('w',newline='') as table:
        w=csv.writer(table)
        w.writerow('uv old cd arm ef cd_income made cd_used energy63 stock63 sealed63 missing63 uvcd63 target ef77 six77 six83 actualEF actualAll complete learn zero_e no_read'.split())
        for uv in ('12','21'):
            roots=[first(uv,k) for k in (False,True)]
            for k,h in enumerate(roots):
                dump_line(f,['root',uv,k,h[2]])
            for old in (4,0):
                for x,y in product('12345',repeat=2):
                    cd=x+y
                    full=None
                    for arm in ARMS:
                        check=ref.get(uv+cd) if old==4 and arm=='live' else None
                        seed=roots[int(arm=='resident')]
                        if check:
                            assert json.loads(json.dumps(seed[2]))==check[:16]
                        h,mid,sel,g=middle(seed,uv,cd,old,arm,check)
                        b=h[0]
                        pre=output(b,'UVCD')
                        missing=sum(not b.part(s) for s in ORDER)
                        parts=[r[11] for r in mid if r[11]]
                        src=sum(g['visit'][int(p[1].rsplit('m',1)[1])] in 'CD' for p in parts)
                        if arm=='live':
                            full=b
                        op=None
                        if arm=='rescue' and sel:
                            replacement=deepcopy(full.part(sel))
                            replacement.tag='external/'+sel
                            op=asdict(replacement)
                            b.rack[sel][0]=replacement
                        dump_line(f,['mid',uv,old,cd,arm,mid,sel,op,pre])
                        m=[uv,old,cd,arm,None,sum(r[3] for r in mid if r[1] in 'CD'),len(parts),src,b.e,len(b.stock),b.sealed,missing,pre,sel or '-']
                        for ef in FUTURES:
                            child=compact_fork(h)
                            g.update(zip('EF',map(int,ef)))
                            end=[]
                            for t,c in enumerate('EF'*7+'EFUVCD',64):
                                r,_=drive(child,g,c,t,arm,sel)
                                end.append(compact(r))
                                if t==77:
                                    probe=output(child[0],'EFUVCD')
                            actual=''.join('_' if r[2] is None else str(r[2]) for r in end[-6:])
                            want=ef+uv+cd
                            learn=int(probe[:2]==actual[:2]==ef)
                            complete=int(len(parts)==12 and not missing and pre==uv+cd and probe==actual==want)
                            m[4]=ef
                            w.writerow(m+[probe[:2],probe,actual,int(actual[:2]==ef),int(actual==want),complete,learn,
                                          sum(1-r[4] for r in mid+end),sum(r[2] is None for r in mid+end)])
                            dump_line(f,['end',ef,end,probe])
                            total+=1
            print('finished',uv,total,flush=True)
    metadata['histories']=total
    metadata['original32']=len(ref)
    (out/'run.json').write_text(json.dumps(metadata,indent=2)+'\n')


if __name__=='__main__':
    main(Path(sys.argv[1]))
