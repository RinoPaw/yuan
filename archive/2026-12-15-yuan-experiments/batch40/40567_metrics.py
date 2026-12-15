import pathlib,csv,json,statistics as st,numpy as np
O=pathlib.Path(__file__).resolve().parent;N=1024;rng=np.random.default_rng(40567);rows=[]
def contact(h):
 h=h.reshape(32,32);return sum(int(np.count_nonzero(h&np.roll(h,1,axis=a))) for a in (0,1))
for m in range(4):
 rr=list(csv.DictReader((O/f'40567_m{m}.csv').open(encoding='utf-8-sig')))
 for s in range(88,96):
  z=[v for v in rr if int(v['seed'])==s];assert len(z)==6
  hist={}
  for v in z:
   a,t=int(v['arm']),int(v['t'])//N;n,e,b=[int(v[k]) for k in ('occ','energy','bound')]
   old=(int(z[0]['occ']),0,2*N) if a==0 else hist[0,512][:3] if a%2==0 else hist[a-1,t-512][:3]
   assert n==old[0]+int(v['birth'])-int(v['death']) and b==old[1]+int(v['fold'])-int(v['unfold'])-int(v['bounddeath'])
   assert e+int(v['use'])+int(v['heat'])==int(v['charge0'])+int(v['feed']) and int(v['charge0'])==old[2]
   assert int(v['use'])==sum(int(v[k]) for k in ('opcost','bindcost','birthcost','movecost','releasecost'))
   if a in (10,12):assert int(v['feed'])==0
   if t==0:continue
   raw=(O/f'adhesion_{m}_32_2_4_0_{s}_{a}_{t*N}.bin').read_bytes();assert len(raw)==19*N
   f,H=np.frombuffer(raw,dtype='u1',offset=N,count=2*N).reshape(2,N);g=np.frombuffer(raw,dtype='<u4',offset=3*N,count=N);A,B,C=np.frombuffer(raw,dtype='<i4',offset=7*N).reshape(3,N)
   ok=g!=0xffffffff;assert n==ok.sum() and b==H.sum() and e==f.sum() and f.max()<=4 and H.max()<=1 and not np.any(H[~ok])
   assert min(A.min(),B.min(),C.min())>=0 and n+b+A.sum()+C.sum()==n+b+B.sum()+C.sum()==N
   h=H.astype(bool);ct=contact(h);null=2*b*(b-1)/(N-1)
   hist[a,t]=(n,b,e,ct,null,int(v['bmoves']),int(v['btries']))
  for a,d in ((10,256),(12,512)):
   cut=hist[a,512+d];end=hist[a+1,1024+d];rows.append(dict(mode=m,seed=s,duration=d,pre=hist[0,512][0],cut=cut[0],bound=cut[1],contacts=cut[3],null=cut[4],moves=cut[5],try_moves=cut[6],end=end[0],extinct=end[0]==0))
(O/'40567_metrics.json').write_text(json.dumps(rows,indent=2))
for d in (256,512):
 for m in range(4):
  z=[r for r in rows if (r['duration'],r['mode'])==(d,m)]
  print(d,m,{k:round(st.mean(v[k] for v in z),3) for k in ('pre','cut','bound','contacts','null','moves','try_moves','end','extinct')})
print('total events',96*1024*3904+16*1024*6400+32*1024*2304)

