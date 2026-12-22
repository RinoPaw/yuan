import hashlib,itertools,json,pathlib,re,statistics
from collections import Counter,defaultdict
import numpy as np
P=pathlib.Path.home()/'yuan-1001/A'
R=pathlib.Path(__file__).resolve().parent
HH=lambda b:hashlib.sha256(b).hexdigest()
for line in (R/'1001-SHA256SUMS').read_text().splitlines():
    if line.startswith('# 解压原值') and line.endswith('A/pairs.jsonl'):
        assert HH((P/'pairs.jsonl').read_bytes())==line.split()[-2]
    elif len(line.split())==2 and '  A/' in line:
        h,p=line.split()
        if p!='A/pairs.jsonl.gz':
            assert HH((P/pathlib.Path(p).name).read_bytes())==h,p
a,b=[(P/x).read_bytes() for x in ('pairs-first.jsonl','pairs-resume.jsonl')]
assert a+b==(P/'pairs.jsonl').read_bytes()
rows=[json.loads(x) for x in (a+b).splitlines()]
C=list(itertools.product((8,32,128),(3,6),(24,72),(0.,.15),('continuous','binary-product')))
A=('yuan','sparse_omp','poly2','truncdict'); modes=('count','wall')
expect=[]; evid={}
for p in range(1,17):
    h=HH(f'LEO-20261222-1001/A/dev/{p:02d}'.encode())[:16]; s=int(h,16)
    for c in np.random.default_rng(np.random.SeedSequence([s,99101])).permutation(48).tolist():
        rng=np.random.default_rng(np.random.SeedSequence([s,99102,c]))
        mm=rng.permutation(modes).tolist()
        for m in mm:
            aa=rng.permutation(A).tolist()
            rng.integers(2**32)
            k=(p,c,m);expect.append(k);evid[k]=(h,mm,aa)
key=lambda r:(r['pair'],r['cell'],r['mode'])
assert [key(r) for r in rows]==expect and len(set(expect))==16*48*2
groups=defaultdict(list); tapes={}; ext=Counter()
for r in rows:
    p,c,m=key(r); assert evid[p,c,m]==(r['seed_hex'],r['mode_order'],r['arm_order'])
    assert C[c]==tuple(r[k] for k in ('d','k','nfit','noise','case'))
    assert r['nval']==(24 if r['nfit']==24 else 56)
    assert tapes.setdefault((p,c),r['tape_sha256'])==r['tape_sha256'] 
    for k,u in r['arms'].items():
        assert u['overrun']==(m=='wall' and u['wall_ms']>44.00000000000001)
        assert u['elapsed_cap_ms']==(40. if m=='wall' else None)
        assert u['score_cap']==(2048 if m=='count' else None)
        assert (u['cost'] is None)==(k=='poly2')
        if k!='poly2':
            assert u['cost']==sum(u['breakdown'].values())
            if m=='count': assert 0<=u['cost']<=2048
        ext[m,k,r['d']]+=u['overrun']
    groups[c,m].append(r)
def opp(r):
    y=r['arms']['yuan']; rr=[r['arms'][k] for k in A[1:]]
    return dict(accuracy=all(y['mse']<v['mse'] and y['mse']<=.9*v['mse'] for v in rr),
                clock=all(y['wall_ms']<=.9*v['wall_ms'] for v in rr),
                valid=not any(v['overrun'] for v in r['arms'].values()))
L=len(a.splitlines())
assert int((P/'first.exit').read_text())==1 and int((P/'resume.exit').read_text())==0
inc=[expect[L]]
for l in (P/'resume.stderr').read_text().splitlines():
    g=re.fullmatch(r'INCOMPLETE_SIGNAL (\d+) (\d+) (\w+) (\d+)',l)
    assert g,l
    p,c,m,retry=g.groups();assert retry=='1';inc.append((int(p),int(c),m))
imp={k[0] for k in inc}
gaterows=[]; selected=[]
for (c,m),rs in sorted(groups.items()):
    assert len(rs)==16
    z=[(key(r),opp(r)) for r in rs]
    actual=sum(v['accuracy'] and v['clock'] and v['valid'] for _,v in z)
    unveto=sum(v['accuracy'] and v['clock'] for _,v in z)
    perfectclock=sum(v['accuracy'] for _,v in z)
    u=sum((k in inc) or (v['accuracy'] and v['clock'] and v['valid']) for k,v in z)
    clean=sum(v['accuracy'] and v['clock'] and v['valid'] for k,v in z if k[0] not in imp)
    gaterows.append(dict(cell=c,mode=m,actual=actual,ignore_overrun=unveto,perfect_clock_accuracy_bound=perfectclock,incident_favorable_bound=u,clean_excluding_roots=clean))
    if m!='count':continue
    def countwin(r):
        y=r['arms']['yuan'];e=min(('sparse_omp','truncdict'),key=lambda k:(r['arms'][k]['mse'],k));v=r['arms'][e]
        return v['cost']>0 and y['cost']<=.9*v['cost'] and y['mse']<=v['mse']
    q=sum(countwin(r) for r in rs)
    if q>=15:
        ww=groups[c,'wall']
        def view(xx):
            return {k:dict(mse=statistics.median(r['arms'][k]['mse'] for r in xx),
                           ms=statistics.median(r['arms'][k]['wall_ms'] for r in xx),
                           over=sum(r['arms'][k]['overrun'] for r in xx)) for k in A}
        selected.append(dict(cell=c,factors=C[c],count_pass=q,count=view(rs),wall=view(ww),
                             wall_pairs_vs_omp=sum(r['arms']['yuan']['wall_ms']<r['arms']['sparse_omp']['wall_ms'] for r in ww),wall_joint=sum(all(opp(r).values()) for r in ww)))
def part(rs):
    return dict(n=len(rs),roots=sorted({r['pair'] for r in rs}),by_d=Counter(r['d'] for r in rs),by_mode=Counter(r['mode'] for r in rs),by_case=Counter(r['case'] for r in rs))
out=dict(first=part(rows[:L]),resumed=part(rows[L:]),incident=[dict(key=k,factors=C[k[1]],arm_order=evid[k][2],cause_logged='shared fit comparison; arm unknown' if k==inc[0] else 'wrapper catch; arm unknown') for k in inc],unique_tapes=len(tapes),gaterows=gaterows,count_four=selected,overrun={str(k):v for k,v in ext.items()})
print(json.dumps(out,indent=2,ensure_ascii=False))
