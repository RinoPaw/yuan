"""Independent transition ledger and predeclared comparisons. No simulator imports."""
import json, csv, gzip, sys
from collections import Counter,defaultdict
from pathlib import Path
from itertools import product
from copy import deepcopy
D=Path(sys.argv[1])
A='UVCDEFGH'
schedule=('UV'*8+'CD'*23+'C'+'EF'*7+'EFUVCDUV CDEFEFUVCDUU'.replace(' ','')+
          'GH'*8+'GHUVCDEF'*2+'U'+'GHUVCDEF')
assert len(schedule)==138
order='R1 R0 R2 R3 W0 W1 W2 W3 W4 W5 W6 W7 M'.split()
ref={}
with gzip.open('../learn-three-20261227/out/events.jsonl.gz','rt') as f:
    for ln in f:
        if ln.startswith('["root",'):
            _,uv,r,rows=json.loads(ln)
            if not r: ref[uv]=[(z['a'],z['hit']) for z in rows]
        if ln.startswith('["mid",') and ',"live",' in ln:
            _,uv,o,cd,_,rows,_,_,_=json.loads(ln)
            if o: continue
            for _ in range(4):
                _,ef,end,_=json.loads(next(f))
                ref[uv+cd+ef]=ref[uv]+[(z[2],z[3]) for z in rows+end]
assert len(ref)==202

def init():
    d=dict(R0='00',R1='00',R2='12',R3='00',M='01')
    for i in range(8): d['W'+str(i)]=str((i+1)%8)+str(i)
    return ({s:[['0'+s,16,x]] for s,x in d.items()},[],16,0,{},[])

def replay(state,arm,world,rows):
    rack,stock,e,blocked,receipts,items=deepcopy(state)
    for r in rows:
        t,c,a,h,pay,E,N,B,rid,wid,signal,made,expired,shared,aid,snap=r
        assert c==schedule[t-1]
        i=A.index(c)
        group=rack['R'+str(i//2)]
        oldspare=group[1] if len(group)>1 else None
        assert rid==(group[0][0] if group else None)
        assert a==(int(group[0][2][i%2]) if group else None)
        assert h==int(a==int(world[i]))
        if h:
            receipts[t]=c
            lim={'abundant':100,'limit12':12}.get(arm,13)
            if (17<=t<=63 and sum(s>=17 for s in receipts)>lim) or (arm=='seal_ef' and c in 'EF'):
                blocked+=1
            else: stock.append(str(t))
            e+=3
        assert pay==int(e>0)
        e-=pay
        off=(arm=='no_uv' and t<17 or arm=='no_cd' and 17<=t<=63 or
            arm=='no_ef' and c in 'EF' or arm=='no_gh' and c in 'GH')
        if pay and not off and a!=None and rack['W'+str(a)]:
            piece=rack['W'+str(a)][0]
            assert wid==piece[0] and signal==int(piece[2][h])
            q=list(group[0][2]);q[i%2]=str(signal);group[0][2]=''.join(q)
        else: assert wid==signal==None
        selected=None
        if e and stock and rack['M'] and rack['M'][0][2]!='--':
            selected=next((s for s in order if len(rack[s])==1 and t>=rack[s][0][1]-15),None)
        if not selected: assert made is None
        else:
            src=rack[selected][0]
            maker=rack['M'][0]
            link=maker[2]
            if maker[0]=='49M' and ((selected=='W0' and arm=='wire0') or (selected=='R3' and arm=='wireR')):
                link='10'
            if arm.startswith('gate_'): link='01'
            assert link in ('01','10')
            new=src[2] if link=='01' else src[2][::-1]
            if selected=='M' and maker[0]=='16M':
                if arm in ('empty','gate_empty','aid'): new='--'
                if arm in ('reverse','gate_reverse'): new='10'
            tag=str(t)+selected
            token=stock.pop(0)
            assert made[:9]==[selected,tag,src[0],maker[0],token,src[2],maker[2],link,new]
            items.append(made)
            rack[selected].append([tag,t+48,new])
            e-=1
        gone=[]
        for group2 in rack.values():
            if group2 and group2[0][1]==t: gone.append(group2.pop(0)[0])
        assert sorted(gone)==sorted(expired)
        if oldspare and len(group)==2 and signal!=None and signal!=a and e>0:
            assert shared==group[1][0]
            q=list(group[1][2]);q[i%2]=str(signal);group[1][2]=''.join(q)
            e-=1
        else: assert not shared
        if arm=='aid' and t==64:
            assert aid=='aid49M' and rack['M'][0]==['49M',97,'--']
            rack['M'][0]=[aid,97,'01']
        else: assert not aid
        assert len(receipts)==len(items)+blocked+len(stock)
        assert (e,len(stock),blocked)==(E,N,B) and e>=0
        if snap is not None:
            assert snap==''.join(rack[s][0][2] if rack[s] else '__' for s in ('R0','R1','R2','R3'))
    return rack,stock,e,blocked,receipts,items

def sig(rows):
    return [(z[2],z[3],z[5],z[6],z[11][0] if z[11] else None) for z in rows]

def act(r):
    return ''.join('_' if z[2]==None else str(z[2]) for z in r)

checks=Counter()
errors=[]
def test(label,result):
    checks[label]+=1
    if not result: errors.append((arm,world,label))

boards=defaultdict(Counter)
memo={}
examples={}
seen=set()
with gzip.open(D/'events.jsonl.gz','rt') as log,(D/'metrics.csv').open() as fh:
    table=csv.DictReader(fh)
    for line in log:
        x=json.loads(line)
        if x[0]=='first':
            _,arm,uv,p=x
            s1=replay(init(),arm,uv,p)
            if arm!='no_uv':
                assert (s1[2],len(s1[1]))==(26,0) and p[-1][11][1]=='16M'
        elif x[0]=='second':
            _,cd,q=x
            s2=replay(s1,arm,uv+cd,q)
        elif x[0]=='third':
            _,ef,r=x
            stem=uv+cd+ef
            s3=replay(s2,arm,stem,r)
            if arm in ('limit13','abundant'):
                assert [(z[2],z[3]) for z in (p+q+r)[:83]]==ref[stem]
                checks['prior_83']+=1
            if arm=='limit13': memo[stem]=sig(p+q+r)
        else:
            _,gh,s=x
            world=stem+gh
            assert x[0]=='last' and (arm,world) not in seen and len(world)==8
            seen.add((arm,world))
            state=replay(s3,arm,world,s)
            row=next(table)
            assert (arm,world)==(row['arm'],row['world'])
            allrows=p+q+r+s
            assert [z[0] for z in allrows]==list(range(1,139))
            items=state[5]
            M=[k for k in items if k[0]=='M']
            by2=[k for k in items if k[3] in ('49M','aid49M')]
            w=next((k for k in by2 if k[0]=='W0'),None)
            expect=gh+stem
            p77,p97,p113=[allrows[t-1][15] for t in (77,97,113)]
            efok=p77[4:6]==ef
            old=p97[:6]==stem
            ghok=p113[6:]==gh
            firstuse=act(s[16:24])==expect
            final=act(s[-8:])==expect
            full=(p77[:6]==stem and old and p113==world and firstuse and final and
                 sum(k[8]!='--' and int(k[1][:-1])<=130 for k in M)>=4)
            assert [int(row[k]) for k in ('probe4','actual4','final8','full')]==[ghok,firstuse,final,full]
            board=boards[arm]
            board.update(n=1,ef=int(efok),old=int(old),gh=int(ghok),use=int(firstuse),end=int(final),
                         full=int(full),m2=int(len(M)>=2 and M[1][8]!='--'),m4=int(len(M)>=4 and M[3][8]!='--'),
                         eflink=int(w is not None and schedule[int(w[4])-1] in 'EF'),
                         no_energy=int(int(row['unpowered'])>0),missing=int(int(row['missing'])>0))
            if arm in ('abundant','limit13'):
                test('natural',full and all(z[4] and z[8] for z in allrows))
                test('explicit retirement',all(tag in allrows[t-1][12] for tag,t in [('0M',16),('16M',64),('49M',97)]))
                test('maker lineage',len(M)>=4 and all(mt[2]==mt[3] and mt[8]=='01' for mt in M) and
                     all(a[1]==b[3] for a,b in zip(M,M[1:])) and M[1][1]=='49M' and schedule[int(M[1][4])-1] in 'CD')
            if arm=='limit13':
                test('EF origin and GH exposure',w!=None and w[8]=='10' and schedule[int(w[4])-1] in 'EF' and
                     all(z[2]==0 and z[9]==w[1] and z[10]==1 for z in s[:2]) and act(s[2:4])=='11')
            if arm in ('wire0','wireR','sham0','gate_wire0'):
                test('same history until 97',sig(p+q+r)==memo[stem])
            if arm=='wire0':
                test('only GH stalls',p113==stem+'00' and w[8]=='01' and all(z[9]==w[1] for z in s[:16]) and
                     act(s[18:24])==stem and not ghok)
            if arm in ('wireR','sham0','gate_wire0','gate_reverse','aid'):
                test('positive controls',full)
            if arm in ('empty','gate_empty','limit12'):
                test('separation',efok and not ghok and not by2)
            if arm=='reverse':
                test('actual contents',M[1][8]=='10' and w[8]=='01' and not ghok)
            if arm in ('no_uv','no_cd','no_gh'):
                test('feedback cuts',not ghok)
            if world=='12346776':
                examples[arm]=dict(summary=row,makers=M,w0=w,first=s[:4],receipts=[allrows[int(k[4])-1][:4] for k in M+([w] if w else [])])
    assert next(table,None) is None
assert len(seen)==17*800 and len(boards)==17 and all(c['n']==800 for c in boards.values())
(D/'audit.json').write_text(json.dumps(dict(n=len(seen),checks=checks,errors=errors,arms=boards),indent=2)+'\n')
(D/'example.json').write_text(json.dumps(examples,indent=2)+'\n')
print('histories',len(seen),'failed predictions',len(errors))
if errors: print(errors[:3])
