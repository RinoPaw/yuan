from shift import *
import resource
def windows(c,t=192):
    return np.arange(len(c))[:,None],c[:,None]+np.arange(t)
def summarize(data,c,name):
    tab={}
    for key,y in data.items():
        if key in ('seedX','cut','prob'):continue
        a=y[:,:,0].astype(float)
        if key=='C':
            v=stats(y)[:,0]
            e=y[:,:,0];a=y[:,:,1]
            a=P[a].sum(-1)/2.
            z=y[:,:,2]*S[e]+y[:,:,3]*T[e]-.24*a
            assert np.allclose(z.mean(1),v)
        else:z=net(y)
        tab[key]=z[windows(c)]
        rate=a[windows(c)]
        print(name,key,'y/all,1:192,1:48,145:192,rate pre48/12/24/48/145:192',np.round([z.mean(),tab[key].mean(),tab[key][:,:48].mean(),tab[key][:,-48:].mean(),a[windows(c-48,48)].mean(),*[rate[:,:k].mean() for k in (12,24,48)],rate[:,-48:].mean()],5))
    for key in ('base','window','oracle'):
        print(name,'mix minus',key,report(tab['mix']-tab[key],12))
if __name__=='__main__':
    n=512;seed=806003
    pol,_=bellman(512)
    for d,e in [(.3,.1),(.3,.3),(.1,.3),(.1,.1)]:
        name=str(int(d*10))+str(int(e*10))
        x,c=fork(d,e,n,seed)
        data=dict(seedX=x,cut=c)
        for mode in ('base','mix','window','oracle'):
            y,p=track(x,seed,mode,c if mode=='oracle' else None)
            data[mode]=y
            if mode=='mix':data['prob']=p
        data['dp']=run(x,'dp',pol,seed)
        data['C']=play(x,'mix',seed)[0]
        summarize(data,c,name)
        with open('D3'+name+'.npz','xb') as f:np.savez_compressed(f,**data)
        print(time.process_time(),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
    print('END')
