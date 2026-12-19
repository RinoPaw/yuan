"""Deterministic support certificate, not a simulation. python3 -I -B certificate.py"""
from fractions import Fraction as F
from pathlib import Path
import ast
import hashlib
import itertools
import math


def verify(src):
    raw = src.encode()
    assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest() == 'cac85b1a05db08c40d6ea37706121ae6ec1f8ba6'
    pure = {'key','plus','sign_and_decision','transition','cut','flux'}
    const = {'D','PROD','CLOCK','ARMS'}
    nodes = [n for n in ast.parse(src).body
             if isinstance(n, ast.FunctionDef) and n.name in pure
             or isinstance(n, ast.Assign) and any(getattr(t,'id',None) in const for t in n.targets)]
    assert len(nodes) == len(pure)+len(const)
    env = {'Q':F}
    exec(compile(ast.Module(nodes, []), '<pinned pure maps>', 'exec'), env)
    tr, cut, key, flux = (env[k] for k in ('transition','cut','key','flux'))
    s0 = (1,1,24,1,1,5100)
    S,G = env['ARMS']['mutual'], env['ARMS']['weak']
    # Two marked proposals; the last mark belongs to the native null-key interval.
    # Same five physical marks in both arms. Exhaust *any* hold choices on S.
    x = (key(0,32),1,0,0,60)
    out = (key(2048,32),1,1,0,0)
    pad = (key(30*env['CLOCK']-1,32),0,0,0,0)
    assert (x[0],out[0],pad[0]) == (0,2,-1)
    gaps=set()
    for h1,h2 in itertools.product([False,True],repeat=2):
        s=g=s0; js=jg=0
        for mark,hold in ((x,h1),(out,h2)):
            s,ds,vs=(s,0,'clock-hold') if hold else tr(s,*mark,S)
            g,dg,vg=tr(g,*mark,G)
            if mark[0]<2:
                js+=ds*(vs=='accepted'); jg+=dg*(vg=='accepted')
            assert not cut(s) and not cut(g)
        # Induction for the remaining 1022 tickets: S open AND closed, G open
        # share the identity state map, no ledger event and no cut.
        assert all(tr(state,*pad,arm)==(state,0,'clock-null')
                   for state,arm in ((s,S),(g,G)))
        assert s==s0 and g==(1,1,23,2,1,5100)
        ratio=F(math.comb(86016,s[3]),math.comb(86016,g[3]))
        assert s[4:]==g[4:] and (js,jg)==(0,1) and ratio==F(2,86015)
        assert abs(js-jg)>F(1,2) and abs(math.log(ratio))>1
        gaps.add((js-jg,ratio))
    assert len(gaps)==1
    j,r=next(iter(gaps))
    print(f'PATH ticks=1024 prefix_hold_masks=4 null_suffix=1022 cutoff=0 delta_J={j} delta_R=ln({r})={math.log(r):+.9f} bands=0.5,1 both=FAIL')
    # Optional local corroboration. This stronger uniform drift-budget test
    # is NOT the original finite-window paired-mean gate.
    w=(2,1,23,1,1,5100)
    assert all(tr(s0,0,1,0,0,0,a)==(w,1,'accepted') for a in (S,G))
    def J(a):
        return sum(flux(w,k,1,32,86016,6800,a)-flux(w,k,-1,32,86016,6800,a) for k in (0,1))
    js,jg=J(S),J(G)
    assert (js,jg)==(F(39,32),F(53,60))
    weights=[]; lbs=(8,-12,8,-12,1,F(-6,5))
    for k,cap in ((2,86016),(3,86016),(4,6800)):
        i=k+1
        for sign in (1,-1):
            dr=env['plus'](w,k,sign)[i]-w[i]
            v=F(cap-w[i],w[i]+1) if dr==1 else F(w[i],cap-w[i]+1)
            f=flux(w,k,sign,32,86016,6800,S)
            assert f==flux(w,k,sign,32,86016,6800,G) and math.log(v)>lbs[len(weights)]
            weights.append(f)
    L=sum(lb*f for lb,f in zip(lbs,weights))
    assert L==F(14433,2048)
    jmax=(jg+F(1,16))/js; rmin=1-1/(8*L)
    assert jmax<rmin
    print(f'LOCAL J_clock_max={jmax} R_clock_min_strictly_above={rmin} disjoint=True')
    print('CLOSEOUT class=shared_native_marks_G_open_S_whole_ticket_holds no_pathwise_guarantee=True population_mean_theorem=False matched_Y=NA seeds=0 new_model_tickets=0')


if __name__=='__main__':
    verify((Path(__file__).resolve().parents[1]/'s2-finite-bath'/'kernel.py').read_text())
