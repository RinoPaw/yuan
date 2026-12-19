"""Zero-seed design gate. Run python3 -I -B check.py from any directory.
Checks pinned native transition/rate definitions, no kernel import or pilot."""
import ast
import csv
import hashlib
import io
import math
import statistics
from fractions import Fraction as F
from pathlib import Path


def gitblob(data):
    return hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()


def check(src, archived):
    # Load only the four pure functions and fixed D from the pinned source.
    # No kernel import, main(), RNG allocation, or physical trajectory.
    tree=ast.parse(src); names={'plus','sign_and_decision','transition','flux'}
    chosen=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names
            or isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='D' for t in n.targets)]
    assert len(chosen)==5
    env={'Q':F}
    exec(compile(ast.Module(chosen,[]),'<pinned native pure functions>','exec'),env)
    tr,rate,plus=env['transition'],env['flux'],env['plus']
    n,b,g=32,86016,6800
    arms=((45,45),(80,10)); s0=(1,1,24,1,1,5100)
    w=(2,1,23,1,1,5100)
    assert all(tr(s0,0,1,0,0,0,arm)==(w,1,'accepted') for arm in arms)
    assert not any((s[3]>21 or s[4]>21 or abs(s[5]-5100)>136) for s in (s0,w))

    def J(s,arm):
        return sum(rate(s,k,1,n,b,g,arm)-rate(s,k,-1,n,b,g,arm) for k in (0,1))
    def R(s,arm):
        terms=[]
        for k in (2,3,4):
            i,c=(k+1,b) if k!=4 else (5,g)
            for sig in (1,-1):
                count=s[i]; d=plus(s,k,sig)[i]-count
                ratio=F(c-count,count+1) if d==1 else F(count,c-count+1)
                terms.append((rate(s,k,sig,n,b,g,arm),ratio))
        return terms
    assert J(s0,arms[0])==J(s0,arms[1]) and J(s0,arms[0])>0
    js,jg=(J(w,z) for z in arms); assert (js,jg)==(F(39,32),F(53,60))
    terms=R(w,arms[0]); assert terms==R(w,arms[1])
    r=sum(float(u)*math.log(v) for u,v in terms)
    # Analytic sign bound; log(out template ratio)>8, reverse >-12,
    # fuel-in >1 and fuel-out >-1.2. Use lower bounds, not equality of floats.
    logs=[8,-12,8,-12,1,F(-6,5)]
    assert all(math.log(v)>lb for (u,v),lb in zip(terms,logs))
    lower=sum(lb*u for (u,v),lb in zip(terms,logs)); assert lower>0
    assert jg/js==F(424,585) and jg/js!=1
    print(f'WITNESS s={w} J_S={js} J_G={jg} R_S=R_G={r:.9f} positive_lower_bound={lower} ratio_for_J={jg/js} ratio_for_R=1')

    # Independent holding mark open twice; common proposals/marks form a
    # support witness, not a seeded or observed run. Bath playback at the
    # second mark would suppress an accepted G event or invent an S event.
    s,_,sv=tr(s0,0,1,0,0,60,arms[0]); h,_,gv=tr(s0,0,1,0,0,60,arms[1])
    assert (sv,gv)==('legal-rejected','accepted')
    ss,_,sv2=tr(s,2,1,1,0,0,arms[0]); hh,_,gv2=tr(h,2,1,1,0,0,arms[1])
    assert (sv2,gv2)==('illegal','accepted') and (ss[3],hh[3])==(1,2)
    print(f'PLAYBACK first={sv}/{gv} second={sv2}/{gv2} KX={ss[3]}/{hh[3]}')

    # Historical data, never used to choose a new clock, subset or threshold.
    assert gitblob(archived.encode())=='9eab85f7db44ab650088749cf241c9f5e68b60c0'
    rows=list(csv.DictReader(io.StringIO(archived))); assert len(rows)==772
    by={(int(r['pair']),r['arm']):r for r in rows}
    assert set(by)=={(i,z) for i in range(386) for z in ('mutual','weak')}
    assert all(r['ticks']=='1024' and r['exit']=='full-window' for r in rows)
    def summary(key):
        s=[float(by[i,'mutual'][key]) for i in range(141)]
        g=[float(by[i,'weak'][key]) for i in range(141)]
        d=[a-b for a,b in zip(s,g)]; m=statistics.mean(d)
        h=3*statistics.stdev(d)/math.sqrt(len(d))
        return m,h,m-h,m+h
    for key in ('net_internal_J','bath_release','Y_active_pp'):
        m,h,lo,hi=summary(key)
        print(f'ARCHIVE Y_cohort n=141 {key} gap={m:+.6f} half3SE={h:.6f} interval=[{lo:+.6f},{hi:+.6f}]')
    for key,band in [('net_internal_J',.5),('bath_release',1)]:
        *_,lo,hi=summary(key); assert not (lo>=-band and hi<=band)
    assert math.ceil(141*(summary('Y_active_pp')[1]/.5)**2)==242
    # In a fixed complete cohort re-pairing cannot change the arithmetic
    # mean (but may change its SE); check with exact occupancy decimals.
    nums=[[F(by[i,z]['Y_active_pp']) for i in range(141)] for z in ('mutual','weak')]
    d=sum(x-y for x,y in zip(*nums))/141
    assert d==sum(x-y for x,y in zip(nums[0],reversed(nums[1])))/141
    print(f'PAIRING complete_pairs=141 equal_clock=1024 reverse_permutation_mean_equal=True raw_gap_pp={d}')
    print('GATE0=STOP_NO_CERTIFIED_MATCH new_pairs=0 new_tickets=0 formal_seeds=0 matched_Y=NA H1/H2=undecided')


if __name__=='__main__':
    sandbox=Path(__file__).resolve().parent.parent
    check((sandbox/'s2-finite-bath/kernel.py').read_text(),(sandbox/'approve-2311/windows.csv').read_text())
