import pathlib,json,csv,statistics as st,numpy as np
O=pathlib.Path(__file__).resolve().parent;N=1024
rr=list(csv.DictReader((O/'40563_L32.csv').open(encoding='utf-8-sig')));rows=[]
for m in (1,2):
 for h in (0,1):
  for s in range(64,72):
   z=[v for v in rr if (int(v['mode']),int(v['layout']),int(v['seed']))==(m,h,s)];assert len(z)==17
   stats={}
   for v in z:
    a,t=int(v['arm']),int(v['t'])//N
    n,e,f,u,heat,e0=[int(v[k]) for k in ('occ','energy','feed','use','heat','charge0')]
    assert e+u+heat==e0+f and u==sum(int(v[k]) for k in ('opcost','bindcost','birthcost','movecost'))
    assert int(v['birthcost'])==2*int(v['birth']) and int(v['bindcost'])==int(v['bind']) and int(v['movecost'])==int(v['move'])
    if a==0:assert e0==2*N
    elif a==1 or a%2==0:assert e0==stats[0,512]['energy'] and n==stats[0,512]['n']+int(v['birth'])-int(v['death'])
    else:
     d=(16,64,128,256)[(a-11)//2];prev=stats[a-1,512+d];assert e0==prev['energy'] and n==prev['n']+int(v['birth'])-int(v['death'])
    if a>=10 and a%2==0:assert f==0
    b=(O/f'pulse_32_{m}_4_{h}_{s}_{a}_{t*N}.bin').read_bytes();assert len(b)==18*N
    f0=np.frombuffer(b,dtype=np.uint8,count=N,offset=N);g=np.frombuffer(b,dtype='<u4',count=N,offset=2*N);A,B,C=np.frombuffer(b,dtype='<i4',offset=6*N).reshape(3,N)
    ok=g!=0xffffffff;gs=g[ok];p=sum(int(np.count_nonzero(((gs>>(3*i))^(gs>>(3*(i^4))))&2)) for i in range(8))
    assert n==ok.sum() and e==f0.sum() and f0.max()<=4 and min(A.min(),B.min(),C.min())>=0 and n+A.sum()+C.sum()==n+B.sum()+C.sum()==N and p==int(v['transprop'])
    stats[a,t]=dict(n=n,energy=e,occ=n/N,charge=e/(4*N),types=int(v['types']),birth=int(v['birth']),g=g)
   for i,d in enumerate((16,64,128,256)):
    a=10+2*i;pre=stats[0,512];cut=stats[a,512+d];end=stats[a+1,1024+d];base=stats[1,1024+d];basecut=stats[1,512+d]
    T=set(pre['g'])-{0xffffffff};U=set(end['g'])-{0xffffffff};V=set(base['g'])-{0xffffffff}
    rows.append(dict(mode=m,layout=h,seed=s,duration=d,pre=pre['occ'],cut=cut['occ'],end=end['occ'],baseline=base['occ'],baseline_cut=basecut['occ'],charge_cut=cut['charge'],charge_end=end['charge'],charge_base=base['charge'],extinct=end['n']==0,retained=len(T&U)/max(1,len(T)),retained_base=len(T&V)/max(1,len(T))))
(O/'40563_pulse_metrics.json').write_text(json.dumps(rows,indent=2))
for h in (0,1):
 for d in (16,64,128,256):
  a=[r for r in rows if (r['layout'],r['duration'])==(h,d)]
  print(h,d,{k:round(st.mean(r[k] for r in a),5) for k in ('pre','cut','baseline_cut','end','baseline','charge_cut','charge_end','charge_base','extinct','retained','retained_base')})
print('events',256*640*1792+128*1024*1792+32*1024*3792,'states',len(list(O.glob('*.bin'))),'rows',len(rows))

