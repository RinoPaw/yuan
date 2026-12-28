from online import *
from fixed import offline
import resource
def main():
    st=time.process_time()
    f={}
    offline(805001,512,f)
    with open('A.npz','xb') as fp:np.savez_compressed(fp,**f)
    print('A finished',time.process_time()-st,flush=True)
    for d in (.3,.1,0.):
        data={}
        for mode in ['sample','greedy','fixed22','bandit','pair','random']:
            A,H=live(805002,512,512,d,mode)
            val=score(H,choose(H),law(d))
            assert H.sum()==(A[:,:,1]==3).sum()+16*512
            if len(data):assert np.array_equal(A[:,:,0],data['sample'][:,:,0])
            data[mode]=A
            print(d,mode,stats(A).mean(0).round(5),val.mean().round(5),round(time.process_time()-st,2),flush=True)
        with open('B'+str(d)+'.npz','xb') as fp:np.savez_compressed(fp,**data)
    print('END',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
if __name__=='__main__':main()
