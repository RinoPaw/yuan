"""One residual evaluation at each archived EQ/DRIVE vector; no iteration or RNG."""
import hashlib, io, json, math, sys, zipfile
from pathlib import Path
import numpy as np

if not __debug__:
    raise RuntimeError('assertions required')
path=Path(sys.argv[1])
assert hashlib.sha256(path.read_bytes()).hexdigest()=='f54941f7e84a7168190b9e7fbb9b4616ca3d7e9c89e5e35ee8d31ca8e75ced19'
with zipfile.ZipFile(path) as archive:
    for m in range(3):
        def read(s):
            return archive.read(str(m)+'.'+s)
        def rows(s):
            return np.loadtxt(io.BytesIO(read(s)),dtype=np.int64).T
        ids,mult,E,K,M,F,W,A,B=rows('states')
        gcode,deg,me,mk,mm,mf,mw,ma,mb=rows('macro')
        a,b,c=rows('projection')
        x,y,slot,q=rows('events')
        deltas=np.asarray([X[y]-X[x] for X in (E,K,M,F,W,A,B)])
        e,k,dM,dF,dW,_,_=deltas
        reaction=dW*((slot==3)|(slot==5))
        assert np.all(np.bincount(x,q)<=24192)
        theo=np.zeros(int(gcode.max())+1)
        theo[gcode]=deg*np.exp(-me/20.-mk*np.log(2.)+(-20*mm+6*mf+6*mw)/20.)
        theo/=theo.sum()
        gibbs=mult*np.exp(-(E/20.+K*np.log(2.))+(-20*M+6*F+6*W)/20.)
        gibbs/=gibbs.sum()
        for bath in ('EQ','DRIVE'):
            orig=json.loads(read('result.json'))[bath]
            p=np.load(io.BytesIO(read(bath.lower()+'.npy')),allow_pickle=False)
            assert p.shape==mult.shape and np.all(p>0) and abs(p.sum()-1)<1e-11
            if bath=='DRIVE':
                assert 0<orig['iterations']<=100000 and orig['iterations']%100==0
            f,w=(6,6) if bath=='EQ' else (24,-12)
            work=(-20*dM+f*dF+w*dW)*(slot==4)
            z=(e-work)/20.+k*math.log(2)
            # Same scalar Metropolis convention as bind_archived_kernel.cpp.
            vals,labels=np.unique(z,return_inverse=True)
            prob=lambda sign: q/24192.*np.array([math.exp(-max(0.,sign*v)) for v in vals])[labels]
            forward,reverse=prob(1),prob(-1)
            out=p[x]*forward
            r=np.bincount(y,out,minlength=len(p))-np.bincount(x,out,minlength=len(p))
            residual=abs(r).sum()
            minself=1-np.bincount(x,forward).max()
            chem=out@reaction
            workrate=out@work/20.
            logratio=np.log(out/mult[x])-np.log(p[y]*reverse/mult[y])
            entropy=out@logratio
            drift=abs(deltas[2:]@out).max()
            assert minself>=0.5 and abs(residual-orig['residual_L1'])<1e-14
            assert abs(entropy-orig['entropy'])<1e-14 and abs(chem-orig['net_chemical'])<1e-14
            assert abs(workrate-orig['boundary_power'])<1e-14
            print(m,bath,'orbit_resid_L1=%.9g min_diag=%.9g chem=%.9g power=%.9g entropy=%.9g'%(residual,minself,chem,workrate,entropy),end=' ')
            if bath=='EQ':
                macro=np.bincount(b,p[a]*c/mult[a],minlength=len(theo))
                projection=abs(macro-theo).sum()
                db=abs(logratio).max()
                absdb=abs(out/mult[x]-p[y]*reverse/mult[y]).max()
                gibbsdb=abs(np.log(gibbs[x]/mult[x]*forward)-np.log(gibbs[y]/mult[y]*reverse)).max()
                print('Gibbs_logDB=%.9g saved_absDB=%.9g saved_logDB=%.9g macro_L1=%.16g JSON_macro=%.16g'%(gibbsdb,absdb,db,projection,orig['projection_L1']))
                if db>1e-12:
                    print('FLAG: additional numerical-mass log diagnostic > 1e-12; different from Gibbs identity')
                if abs(projection-orig['projection_L1'])>1e-15:
                    print('FLAG: saved mass and JSON disagree')
                    if m==0:
                        for name in ('solve0.log','solve0_retry.log'):
                            log=archive.read(name).decode()
                            r=json.loads(next(line[5:] for line in log.splitlines() if line.startswith('EQ 0 ')))
                            print(name,'bytes',len(log.encode()),'macro_L1',r['projection_L1'],'resid',r['residual_L1'],'micro_min',r['min_p_micro'])
                assert max(gibbsdb,absdb,residual,projection,abs(chem),abs(entropy),abs(workrate))<=1e-12
            else:
                assert residual<=1e-11 and drift<=1e-8 and abs(entropy-workrate)<=1e-8 and chem>0
                print('max_MFWAB_drift=%.9g entropy_minus_power=%.9g'%(drift,entropy-workrate))
print('STATIC_RESIDUAL_CHECK_FINISHED_WITH_FLAGS; six archived vectors only, no power iteration or sampling')
