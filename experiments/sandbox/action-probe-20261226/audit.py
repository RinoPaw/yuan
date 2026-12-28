"""Independent trajectory replay and a posteriori bounds. Does not import the simulator."""
import csv,cmath,math
from math import hypot
from itertools import product
from statistics import fmean as mean
from pathlib import Path
def get(filename):
    return list(csv.DictReader(open('run/'+filename+'.csv')))
def out(name,rows):
    with open('audit/'+name+'.csv','x',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def key(row):
    return tuple(float(row[k]) for k in ('f','d','both','local','b'))
def parse(rows,kind):
    a={}
    for r in rows:
        if r[kind] not in a:a[r[kind]]={}
        k=key(r)
        assert k not in a[r[kind]]
        a[r[kind]][k]=r
    return a
def replay(r):
    f,d,both,local,b=key(r)
    pos=vel=0j; target=(6+0j,d*1j); total=0
    for t,symbol in enumerate(r['history']):
        assert min(abs(z-pos) for z in target)>.33-1e-11
        if symbol=='P':
            assert t==0
            cmd=cmath.rect(1.,math.radians(float(r['angle'])))
        else:
            delta=target['EN'.index(symbol)]-pos
            cmd=delta/abs(delta)
        weak=not(local and pos.real>=b)
        targetv=complex(cmd.real*(f if weak else 1),cmd.imag*(f if weak and both else 1))*2
        vel+=(targetv-vel)/5-abs(vel)*vel/1000
        step=vel/10
        if t==len(r['history'])-1:
            goal=target['EN'.index(r['goal'])]
            assert abs(goal-pos-step)<=.33+1e-11
            lo,hi=0.,1.
            for _ in range(52):
                s=(lo+hi)/2
                if abs(pos+s*step-goal)>.33:lo=s
                else:hi=s
            raw=total+abs(step)
            energy=(total+hi*abs(step))/24+(t+hi)/600
            assert abs(raw/24+(t+1)/600-float(r['full']))<1e-10
            assert abs((t+hi)/10-float(r['seconds']))<1e-9
            return abs(energy-float(r['energy']))
        total+=abs(step);pos+=step
def avg(m,keys,col='energy'):
    return mean(float(p[m][k][col]) for k in keys)
def sumup(tag,keys):
    row={'slice':tag,'n':len(keys)}
    for m in ('blind','local','greedy','tiny','diagonal','active','read','masked','oracle'):
        row[m]=avg(m,keys)
    for m in ('greedy','tiny','masked','read'):
        diff=[float(p[m][k]['energy'])-float(p['active'][k]['energy']) for k in keys]
        row[m+'-win']=sum(x>1e-10 for x in diff)
        row[m+'-lose']=sum(x< -1e-10 for x in diff)
        row[m+'-diff']=mean(diff);row[m+'-min']=min(diff);row[m+'-max']=max(diff)
        row[m+'-change']=sum(p[m][k]['goal']!=p['active'][k]['goal'] for k in keys)
    return row
Path('audit').mkdir()
pol,grid=get('policies'),get('candidates')
p=parse(pol,'policy');a=parse(grid,'angle')
keys=list(p['active'])
assert len(keys)==180 and len(pol)==2160 and len(grid)==1980
assert all(set(o)==set(keys) for o in list(p.values())+list(a.values()))
print('replays',len(pol)+len(grid),'worst',max(replay(x) for x in pol+grid))
print('active_read_identical',sum(all(p['active'][k][j]==p['read'][k][j] for j in ['history','energy','goal','angle','metres','seconds']) for k in keys))
for fd in set(k[:2] for k in keys):
    subset=[k for k in keys if k[:2]==fd]
    z=min(a,key=lambda x:mean(float(a[x][k]['energy']) for k in subset))
    assert all(p['active'][k]['angle']==z for k in subset)
    assert len({p['masked'][k]['goal'] for k in subset})==1
    for both in (0,1):
        # no evidence before leaving b can expose local vs persistent
        assert len({p['read'][k]['goal'] for k in subset if k[2]==both})==1
print('common prefix and goal grouping PASS')
summary=[sumup('all',keys)]
for i in range(5):
    for v in sorted({k[i] for k in keys}):
        summary.append(sumup('f d both local b'.split()[i]+'_'+str(v),[k for k in keys if k[i]==v]))
for z in product((0,1),repeat=2):
    summary.append(sumup('both_local'+str(z),[k for k in keys if k[2:4]==z]))
for tag,select in [('central',lambda k:k[:2]==(.5,6) and k[-1]==1),('pair',lambda k:k[:2]==(.5,6) and k[-1]==1 and k[2]==k[3])]:
    summary.append(sumup(tag,[k for k in keys if select(k)]))
out('slices',summary)
print(summary[0])
for s in summary:
    if s['slice'].startswith(('d_','both_local','central','pair')):
        print(s['slice'],*[round(s[c],7) for c in ('greedy-diff','tiny-diff','masked-diff','active','oracle')])
for c in ('energy','seconds','full','brake'):
    print(c,*[round(avg(z,keys,c),9) for z in ('greedy','active','tiny','read','masked')])
for z in ('active','tiny','greedy','read','masked'):
    print(z,'on time',*[sum(float(p[z][k]['seconds'])<=t for k in keys) for t in (4,6,8)])

# Strengthen bound using a shared history across b. Give the controller the directional class.
bounds={key(r):r for r in get('bounds')}
rows=[]
for f,d,both in sorted({k[:3] for k in keys}):
    bs=(.5,1.,2.)
    persists=[bounds[(f,d,both,0,b)] for b in bs]
    local=[bounds[(f,d,both,1,b)] for b in bs]
    cases=[]
    for m in range(4):
        # Persistent path attains m thresholds at step starts. If m<3 it must end N.
        if m==3:
            x=min(float(persists[-1][i]) for i in ('lb_E','lb_exit_N'))
        elif m:x=float(persists[m-1]['lb_exit_N'])
        else:x=float(persists[0]['lb_N'])
        # For higher b that history is necessarily the persistent path until contact.
        # For lower b it has at least reached b, so either E or N via b.
        cases.append(((6-m)*x+sum(min(float(w[i]) for i in ('lb_E','lb_exit_N')) for w in local[:m]))/6)
    subset=[k for k in keys if k[:3]==(f,d,both)]
    old=mean(float(bounds[k]['lb_paired']) for k in subset)
    floor=max(old,min(cases))
    for z in ('active','read','local','masked','blind','tiny','greedy','lateral','diagonal'):
        assert avg(z,subset)>=floor-1e-10
    rows.append(dict(f=f,d=d,both=both,old=old,m0=cases[0],m1=cases[1],m2=cases[2],m3=cases[3],floor=floor))
out('history_bounds',rows)
print('tight floor',mean(x['floor'] for x in rows),'gap greedy/tiny/active',*[avg(z,keys)-mean(x['floor'] for x in rows) for z in ('greedy','tiny','active')])
for z in ('0.01','5.0','15.0','30.0','45.0','90.0'):
    print('angle',z,mean(float(r['energy']) for r in a[z].values()))
print('max energy',max(float(v['energy']) for v in p['active'].values()))
print('rows n',len(rows))
