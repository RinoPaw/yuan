from core import *
def offline(seed,n,f):
    for d in (.3,.1):
        tape=draw(np.random.default_rng(seed),n,512,d)
        for t in (16,64,128,512):
            A=tape[:,:t]
            raw=hist(A)
            # shift LAST TWO bits to another segment, leave within-step pairing intact
            broken=hist(4*(A//4)+np.roll(A%4,1,axis=1))
            pooled=(raw@(Z*S*V*T))/t
            for label,counts in [('joint',raw+1.),('broken',broken+1.),
                                 ('pooled',1+np.maximum(0,pooled[:,None])*(Z*S*V*T)),
                                 ('zero',np.ones_like(raw,dtype=float))]:
                for target,dt,redraw in [('same',d,0),('swap',.4-d,0),('independent',d,1)]:
                    truth=law(dt,redraw)
                    for c,late,one in [(.12,0,0),(.12,1,0),(.12,0,1),(.18,0,0),(.24,0,0)]:
                        a=choose(counts,c,late,one)
                        val=score(counts,a,truth,c,late,one)
                        f[f'{d}_{t}_{label}_{target}_{c}_{late}_{one}']=np.stack([a,val])
                        if target=='same' and c==.12 and not late and not one:
                            print(d,t,label,'value/pair',round(val.mean(),5),round((a==3).mean(),4))
            f[f'train_{d}_{t}']=raw
        f[f'tape_{d}']=tape
