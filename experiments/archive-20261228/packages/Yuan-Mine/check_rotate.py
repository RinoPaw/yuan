import csv,json, numpy as np
import yuan,networks,batch,rotation
from collections import Counter
from pathlib import Path
def check():
    with open('rotation.csv') as f:data=list(csv.DictReader(f))
    y=[r for r in data if r['method']=='yuan']
    assert len(y)==192
    print('size',np.mean([float(r['avg_keep']) for r in y]),max(int(r['max_keep']) for r in y))
    counts=np.array([[sum(evt[1]==key for evt in json.loads(r['events'])) for key in ['grow','prune','recall']] for r in y])
    print('events:',counts.sum(0),counts.mean(0),(counts>0).all(1).sum())
    results={}
    def numbers(label):
        return np.array([[float(r[k]) for k in ['total','A','B','returns','A2','B2','A3','B3']] for r in data if r['method']==label])
    a=numbers('yuan')
    idx=np.random.default_rng(900956).integers(192,size=(20000,192))
    for key in dict.fromkeys(r['method'] for r in data):
        rows=[r for r in data if r['method']==key]
        assert [r['seed'] for r in rows]==[r['seed'] for r in y]
        z=numbers(key);d=a-z
        assert np.allclose(z[:,0],z[:,1:4].sum(1)) and np.allclose(z[:,3],z[:,4:].sum(1))
        ci=[np.quantile(d[:,i][idx].mean(1),[.025,.975]).tolist() for i in [0,3]]
        results[key]=dict(mean=z.mean(0).tolist(),gap=d.mean(0).tolist(),wins=(d>1e-7).sum(0).tolist(),losses=(d< -1e-7).sum(0).tolist(),ci=ci)
        print(key,z.mean(0)[[0,3]].round(2),d.mean(0)[[0,3]].round(2),np.round(ci,2).tolist(),results[key]['wins'][3])
    Path('rotation_summary.json').write_text(json.dumps(results,indent=1))
    # Independent non-vectorized verification of the chosen MLP. Each successful sample enters a queue.
    p=np.load('p7.npy')
    for val in [0,1,31,96,139]:
        s=83261001+val
        for label in ['batch','frozen','now']:
            W=p[val%len(p)].copy()
            skill=yuan.Skills();r=np.random.default_rng(s);ms=np.zeros_like(W);vs=ms.copy();age=0
            hist=[];energy=[];held=np.array([False,False,True,True])
            for k in range(480):
                X=r.uniform(-1,1,(4,2));dist=r.uniform(.2,1.4,4);noi=r.normal(0,.035,4)
                dice=r.random(2);coin=r.random();draw=int(r.integers(4))
                first=W[:14].reshape(2,7);b=W[14:21];read=W[21:28]
                pred=np.tanh(X@first+b)@read+W[-1]
                choose=draw if coin<.22 else np.argmax(np.where(~held|skill.ready(),yuan.utilities(pred,dist,held),-np.inf))
                seal=held[choose];ok=True
                if seal:
                    ok=dice[0]<.9;skill.log(0,ok)
                    if ok:ok=dice[1]<.9;skill.log(1,ok)
                phase=('A' if k<120 or 240<=k<300 or 360<=k<420 else 'B')
                y0=yuan.world(phase,X,noi)[choose]
                energy.append(ok*(5+4*y0+3*seal)-dist[choose]-.65*seal)
                if not ok or label=='frozen':continue
                hist.append((*X[choose],y0))
                if label=='batch' and len(hist)%12:continue
                arr=np.array(hist[-12:]);x=arr[:,:2];t=arr[:,2]
                for _ in range(96 if label=='batch' else 4):
                    u=np.tanh(x@first+b);e=(u@read+W[-1]-t)/len(t);dh=(1-u*u)*np.outer(e,read)
                    g=np.concatenate([(x.T@dh).flatten(),dh.sum(0),e@u,[e.sum()]])
                    ms=.9*ms+.1*g;vs=.999*vs+.001*g*g;age+=1
                    W-=(.03 if label=='batch' else .05)*(ms/(1-.9**age))/(np.sqrt(vs/(1-.999**age))+1e-8)
            assert abs(sum(energy)-numbers(label)[val,0])<1e-6,(val,label,sum(energy),numbers(label)[val,0])
    print('15 scalar control histories verified')
if __name__=='__main__':check()
