import pathlib,csv,json,statistics as st,numpy as np,collections
O=pathlib.Path(__file__).resolve().parent;N=1024;rows=[]
def count_pairs(ok):
 q=ok.reshape(32,32);return sum(int(np.count_nonzero(q&np.roll(q,d,axis=ax)&np.roll(q,-d,axis=ax))) for ax in (0,1) for d in (1,-1))
for m in (2,5):
 rr=list(csv.DictReader((O/f'40566_m{m}.csv').open(encoding='utf-8-sig')))
 for s in range(80,88):
  z=[v for v in rr if int(v['seed'])==s];assert len(z)==44
  hist={}
  for v in z:
   a,t=int(v['arm']),int(v['t'])//N
   n,e,hb,act=[int(v[k]) for k in ('occ','energy','bound','active')]
   if a==0:old=(int(z[0]['occ']),0,2*N)
   elif a in (20,30):old=hist[0,512][:3];assert int(v['feed'])==0
   else:old=hist[a//10*10,768 if a<30 else 1024][:3]
   assert n==old[0]+int(v['birth'])-int(v['death'])
   assert hb==old[1]+int(v['fold'])-int(v['unfold'])-int(v['bounddeath'])
   assert e+int(v['use'])+int(v['heat'])==int(v['charge0'])+int(v['feed']) and int(v['charge0'])==old[2]
   assert int(v['use'])==sum(int(v[k]) for k in ('opcost','bindcost','birthcost','movecost','releasecost'))
   assert int(v['releasecost'])==int(v['unfold'])
   if a%10 in (4,5):assert int(v['fold'])==0
   if t==0:continue
   b=(O/f'geometry_32_{m}_4_0_{s}_{a}_{t*N}.bin').read_bytes();assert len(b)==19*N
   f,H=np.frombuffer(b,dtype='u1',count=2*N,offset=N).reshape(2,N);g=np.frombuffer(b,dtype='<u4',count=N,offset=3*N);A,B,C=np.frombuffer(b,dtype='<i4',offset=7*N).reshape(3,N)
   ok=g!=0xffffffff;aa=ok&((H==0)|(m==5));assert n==ok.sum() and e==f.sum() and hb==H.sum() and act==aa.sum() and f.max()<=4 and H.max()<=1 and not np.any(H[~ok])
   assert min(A.min(),B.min(),C.min())>=0 and n+hb+A.sum()+C.sum()==n+hb+B.sum()+C.sum()==N
   if a>=21 and a%10 and t==(768 if a<30 else 1024):
    pre=hist[a//10*10,t];assert collections.Counter(zip(g[ok].tolist(),H[ok].tolist()))==pre[5];assert np.array_equal(np.concatenate([f,A,B,C]),pre[6])
   hist[a,t]=(n,hb,e,act,count_pairs(ok),collections.Counter(zip(g[ok].tolist(),H[ok].tolist())),np.concatenate([f,A,B,C]),int(v['birth']),count_pairs(aa))
  for base,d in ((20,256),(30,512)):
   t=512+d;pre=hist[base,t]
   for a in range(1,6):
    start=hist[base+a,t];end=hist[base+a,t+512];early=hist[base+a,t+16];mid=hist[base+a,t+64]
    rows.append(dict(mode=m,seed=s,duration=d,arm=a,start=start[0],bound=start[1],pairs=start[4],activepairs=start[8],early_birth=early[7],mid_birth=mid[7],end_birth=end[7],end=end[0],active=end[3],extinct=end[0]==0))
(O/'40566_geometry_metrics.json').write_text(json.dumps(rows,indent=2))
for m in (2,5):
 for d in (256,512):
  for a in range(1,6):
   z=[v for v in rows if (v['mode'],v['duration'],v['arm'])==(m,d,a)]
   print(m,d,a,{k:round(st.mean(v[k] for v in z),3) for k in ('start','bound','pairs','activepairs','early_birth','mid_birth','end_birth','end','extinct')})
print('rows',len(rows))

