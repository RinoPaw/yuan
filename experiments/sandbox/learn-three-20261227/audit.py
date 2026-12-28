"""Replay the ledger without importing the simulation. Python stdlib only."""
from collections import Counter,defaultdict
from itertools import product
from pathlib import Path
import sys,json,gzip,csv

D=Path(sys.argv[1])
SLOTS='R1 R0 R2 R3 W0 W1 W2 W3 W4 W5 W6 W7'.split()
FAMILIES={'fixed':'01234567','cycle2':'34','cycle5':'12345','cycle8':'01234567'}
CORE='live no_cd seal_cd cut sham w7 resident rescue no_ef'.split()
ARMS=set(CORE)|{f+'_'+a+b for f,l in FAMILIES.items() for a,b in product(l,repeat=2)}
count=Counter()
summ=defaultdict(Counter)
hits=Counter()
matched=Counter()
picked=Counter()
raw_counts=Counter()
issues=[]
examples={}
visits={}
root={}
def test(name,x,key):
    count[name]+=1
    if not x:
        issues.append((name,key))


def start(uv,res):
    owner=('battery' if res else 'parts')+uv+'A'
    data={'R0':[0,0],'R1':[0,0],'R2':[1,2],'R3':[0,0]}
    data.update({'W'+str(a):[(a+1)%8,a] for a in range(8)})
    body={s:[[16,owner+'/old/'+s,*data[s]]] for s in SLOTS}
    return [body,[],16,0,owner,{},None]


def fork(state):
    body,raw,e,sealed,owner,rc,slot=state
    return [{s:[p[:] for p in q] for s,q in body.items()},raw[:],e,sealed,owner,rc.copy(),slot]


def see(st,keys):
    out=''
    for c in keys:
        i='UVCDEF'.index(c)
        p=st[0]['R'+str(i//2)]
        out+=str(p[0][2+i%2]) if p else '_'
    return out


def replay(st,events,targets,expected,arm,first,old):
    body,raw,e,sealed,owner,rc,slot=st
    ring=arm.split('_') if arm not in CORE else None
    ordinal={'C':0,'D':0}
    for step,letter,row in zip(range(first,first+len(events)),expected,events,strict=True):
        t,c,a,h,paid,after,nraw,ns,reader,writer,v,build,ret=row
        assert (t,c)==(step,letter)
        idx='UVCDEF'.index(c)
        r=body['R'+str(idx//2)]
        cell=r[0] if r else None
        assert reader==(cell[1] if cell else None)
        if ring and c in 'CD' and 17<=t<=63:
            name,seeds=ring
            alphabet=FAMILIES[name]
            j=alphabet.index(seeds['CD'.index(c)])
            if name!='fixed': j=(j+ordinal[c])%len(alphabet)
            ordinal[c]+=1
            cell[2+idx%2]=int(alphabet[j])
        assert a==(cell[2+idx%2] if cell else None)
        assert h==int(a==int(targets[idx]))
        if h:
            token=owner+'/m'+str(t)
            if arm=='seal_cd' and t<=63 and c in 'CD':
                sealed+=1
            else:
                raw.append(token)
                rc[token]=c
            e+=3
        assert paid==int(e>0)
        e-=paid
        opening=paid and cell is not None and not (arm=='no_cd' and c in 'CD' and t<=63 or arm=='no_ef' and c in 'EF' and t>=64)
        out=src=None
        if opening:
            ws=body['W'+str(a)]
            if arm=='resident':
                src='resident'
                out=a if h else (a+1)%8
            elif ws:
                src=ws[0][1]
                out=ws[0][2+h]
        assert (writer,v)==(src,out)
        if out is not None:
            cell[2+idx%2]=out
        can=None
        if e and raw:
            can=next((s for s in SLOTS if len(body[s])==1 and body[s][0][0]-15<=t),None)
        if can:
            src=body[can][0]
            material=raw.pop(0)
            e-=1
            vals=src[2:]
            if 17<=t<=63 and (arm=='w7' and can=='W7' or
                    arm in ('cut','resident','rescue') and slot is None and can in ('W2','W3','W4','W5') and rc[material] in 'CD'):
                slot=can
                vals=[None,None]
            assert build==[can,material,src[1],vals]
            body[can].append([t+48,material+'/'+can,*vals])
        else:
            assert build is None
        gone=[]
        for q in body.values():
            if q and q[0][0]==t:
                gone.append(q.pop(0)[1])
        assert sorted(ret)==sorted(gone)
        assert (e,len(raw),sealed)==(after,nraw,ns)
        assert e>=0
        if first==64 and t==77:
            preview=see(st,'EFUVCD')
    st[2],st[3],st[6]=e,sealed,slot
    return preview if first==64 else None


def signature(rows):
    return [(r[2],r[3],r[4],r[5],r[6],r[11][0] if r[11] else None) for r in rows]


def rg(r):
    b=r['built']
    return [r['t'],r['cue'],r['a'],r['hit'],r['paid'],r['e'],r['stock'],r['sealed'],
            r['reader'],r['writer'],r['value'],[b['slot'],b['raw'],b['src'],b['data']] if b else None,r['retired']]


seen=set()
with (D/'metrics.csv').open() as table,gzip.open(D/'events.jsonl.gz','rt') as logs:
    metrics=iter(csv.DictReader(table))
    for ln in logs:
        fields=json.loads(ln)
        if fields[0]=='root':
            _,uv,res,rs=fields
            st=start(uv,res)
            replay(st,list(map(rg,rs)),uv,'UV'*8,'resident' if res else 'live',1,4)
            assert st[2]==27 and len(st[1])==1 and see(st,'UV')==uv
            assert all(len(v)==1 and '/old/' not in v[0][1] for v in st[0].values())
            root[uv,res]=st
            count['roots']+=1
        elif fields[0]=='mid':
            _,uv,old,cd,arm,rs,selected,external,pre=fields
            assert arm in ARMS and old in [0,4]
            m=fork(root[uv,int(arm=='resident')])
            enc='UV'+'CD'*6+'UV'+'CD'*15+'C' if old else 'CD'*23+'C'
            replay(m,rs,uv+cd,enc,arm,17,old)
            assert see(m,'UVCD')==pre and m[6]==selected
            builds=[r[11] for r in rs if r[11]]
            source={p[0]:m[5][p[1]] for p in builds}
            assert sum(len(r[12]) for r in rs)==12
            assert len(builds)==sum(len(v) for v in m[0].values())
            assert all(len(q)<=1 for q in m[0].values())
            assert all(int(q[0][1].split('/m')[1].split('/')[0])>0 for q in m[0].values() if q)
            if arm=='live':
                base=signature(rs)
                donor=fork(m)
                normalrows=rs
            if arm in ('cut','sham','resident','rescue','w7'):
                test('equal exposure through 63',signature(rs)==base and pre==uv+cd,(uv,old,cd,arm))
            if arm in ('cut','resident','rescue'):
                test('named material',selected in ('W2','W3','W4','W5') and source[selected] in 'CD',(uv,old,cd,arm))
            if arm=='rescue':
                assert external['data']==donor[0][selected][0][2:]
                assert external['end']==m[0][selected][0][0] and external['tag']=='external/'+selected
                m[0][selected][0]=[external['end'],external['tag'],*external['data']]
            else: assert not external
            sets=[str(old)+'-wide']+([str(old)+'-narrow'] if set(cd)<=set('34') else [])
            for g in sets:
                if arm=='live':
                    raw_counts[g,len(builds),sum(c in 'CD' for c in source.values())]+=1
                if arm=='cut': picked[g,selected]+=1
            count['middles']+=1
        else:
            _,ef,rr,probe=fields
            assert fields[0]=='end'
            k=(uv,old,cd,arm,ef)
            assert k not in seen and cd in {x+y for x in '12345' for y in '12345'} and ef in ('66','67','76','77')
            seen.add(k)
            finish=fork(m)
            preview=replay(finish,rr,uv+cd+ef,'EF'*7+'EFUVCD',arm,64,old)
            actual=''.join('_' if r[2] is None else str(r[2]) for r in rr[-6:])
            assert preview==probe==actual
            z=next(metrics)
            assert (z['uv'],int(z['old']),z['cd'],z['arm'],z['ef'])==k
            assert z['six77']==probe and z['six83']==actual and z['uvcd63']==pre
            good=int(probe[:2]==ef)
            full=int(good and probe[2:]==uv+cd and pre==uv+cd and len(builds)==12)
            assert (int(z['learn']),int(z['complete']))==(good,full)
            assert int(z['cd_used'])==sum(c in 'CD' for c in source.values())
            assert int(z['cd_income'])==sum(r[3] for r in rs if r[1] in 'CD')
            assert (int(z['energy63']),int(z['stock63']),int(z['sealed63']))==(m[2],len(m[1]),m[3])
            assert int(z['made'])==len(builds)
            assert int(z['missing63'])==12-len(builds)
            for g in sets:
                c=summ[g,arm]
                c['n']+=1
                c['EF']+=good
                c['six']+=full
                c['old_ok']+=int(pre==uv+cd==actual[2:])
                c['no_power']+=int(int(z['zero_e'])>0)
                c['no_read']+=int(int(z['no_read'])>0)
                c['all_made']+=int(len(builds)==12)
                c['no_EF_power']+=int(any(not r[4] for r in rr[:14]))
            if arm in ('live','sham','resident','rescue','w7'):
                test('intact sham resident and rescue',full,k)
            if arm=='live':
                test('no earlier EF answers',not {6,7}.intersection(r[2] for r in rs),k)
                test('actual CD writer hits both new cells',
                     all(any(r[1]==cue and r[2] in (2,3,4,5) and r[10]!=r[2] and
                        r[9]==m[0]['W'+str(r[2])][0][1] and source['W'+str(r[2])] in 'CD'
                        for r in rr[:14]) for cue in 'EF'),k)
            if arm=='cut':
                j=int(selected[1:])
                test('selective loss',pre==actual[2:]==uv+cd and probe[:2]==str(j)*2 and
                     all(r[4] and r[2]!=None for r in rr[:14]),k)
            if arm in ('no_cd','seal_cd','no_ef'):
                test('block fails',not good,k)
            if (uv,old,cd,ef)==('12',4,'34','67') and arm in CORE+['cycle2_34','fixed_33','cycle8_00']:
                examples[arm]=z
                if arm=='live':
                    hist=[[r[0],r[1],r[2],r[11][0],int(r[11][1].rsplit('m',1)[1]),source[r[11][0]]] for r in rs if r[11]]
                    examples['receipts']=hist
                    examples['use']=[[r[0],r[1],r[2],r[3],r[9],r[10]] for r in rr[:16]]
            count['histories']+=1
    assert next(metrics,None) is None
assert len(seen)==400*len(ARMS) and count['middles']==100*len(ARMS)
boards={}
for g in ('4-narrow','0-narrow','4-wide','0-wide'):
    board={a:dict(summ[g,a]) for a in CORE}
    for fam in FAMILIES:
        candidates=sorted(a for a in ARMS if a.startswith(fam+'_'))
        best=max(summ[g,a]['EF'] for a in candidates)
        winners=[a for a in candidates if summ[g,a]['EF']==best]
        n=summ[g,candidates[0]]['n']
        universal=[a for a in candidates if summ[g,a]['EF']==n]
        board[fam]=dict(best=best,n=n,guarantee=len(universal),tried=len(candidates),one_best=winners[0])
    boards[g]=board
test('counterexample 34',boards['4-narrow']['cycle2']['guarantee']>0,'4-narrow')
test('bound 1..5',all(boards['0-wide'][a]['guarantee']==0 for a in FAMILIES),'0-wide')
data=dict(checks=count,issues=issues,boards=boards,
    provenance={'/'.join(map(str,k)):v for k,v in raw_counts.items()},
    blocked={'/'.join(map(str,k)):v for k,v in picked.items()})
(D/'audit.json').write_text(json.dumps(data,indent=2)+'\n')
(D/'witness.json').write_text(json.dumps(examples,indent=2)+'\n')
with (D/'all_policies.csv').open('w',newline='') as f:
    w=csv.writer(f)
    cols=list(next(iter(summ.values())))
    w.writerow(['domain','policy']+cols)
    for (g,a),scores in sorted(summ.items()):
        w.writerow([g,a]+[scores[c] for c in cols])
print('replayed',len(seen),'issues',len(issues),flush=True)
if issues: print(issues[:3]); sys.exit(2)
