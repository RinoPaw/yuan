import pathlib,csv,json,numpy as np,statistics as st
O=pathlib.Path(__file__).resolve().parent;N=1024;rows=[]
header=next(csv.reader((O/'40584_r16.csv').open(encoding='utf-8-sig')))
for s in range(144,152):
 z=list(csv.reader((O/f'ablate_{s}.csv').open(encoding='utf-8-sig')))
 assert len(z)==13 and z[3][0]=='selected'
 count=int(z[3][1]);assert count==int(z[3][2])
 pre=dict(zip(header,z[0]));old=[int(pre[k]) for k in ('occ','bound','energy','links')]
 assert (O/f'ablate_1_16_3_2_2_0_2_32_5_4_0_{s}_0_786432.bin').read_bytes()==(O/f'deliver_1_16_3_2_2_0_2_32_5_4_0_{s}_1_786432.bin').read_bytes()
 for i in (4,7,10):
  v=dict(zip(header,z[i]));a=int(v['arm']);n,b,e,l=[int(v[k]) for k in ('occ','bound','energy','links')]
  assert n==old[0]+int(v['birth'])-int(v['death']) and b==old[1]+int(v['fold'])-int(v['unfold'])-int(v['bounddeath']) and l==old[3]+int(v['linkbirth'])-int(v['linkdeath'])
  assert int(v['charge0'])==old[2] and e+int(v['use'])+int(v['heat'])==old[2]+int(v['feed'])
  assert int(v['use'])==sum(int(v[k]) for k in ('opcost','bindcost','birthcost','movecost','releasecost','linkcost','signal_cost','freightcost')) and int(v['freightcost'])==2*int(v['freight'])
  raw=(O/f'ablate_1_16_3_2_2_0_2_32_5_4_0_{s}_{a}_1048576.bin').read_bytes();assert len(raw)==20*N
  f,H,link=np.frombuffer(raw,dtype='u1',offset=N,count=3*N).reshape(3,N);g=np.frombuffer(raw,dtype='<u4',offset=4*N,count=N);A,B,C=np.frombuffer(raw,dtype='<i4',offset=8*N).reshape(3,N)
  cnt=np.array([i.bit_count() for i in range(16)])[link];ok=g!=0xffffffff
  assert n==ok.sum() and b==H.sum() and e==f.sum() and f.max()<=4 and l==cnt.sum() and not np.any(H[~ok])
  assert min(A.min(),B.min(),C.min())>=0 and n+b+l+A.sum()+C.sum()==n+b+l+B.sum()+C.sum()==N
  assert z[i+2][0]=='block';opp,paid=map(int,z[i+2][1:]);assert paid<=opp and paid<=int(v['freight']) and (a!=1 or paid==opp==0)
  rows.append(dict(seed=s,arm=a,n=n,links=l,birth=int(v['birth']),paid=int(v['freight']),blocked=paid,opportunities=opp,selected=count,depth=int(z[i+1][-1]),recursive_birth=int(z[i+1][5])))
(O/'40588_metrics.json').write_text(json.dumps(rows,indent=2))
for a in (1,2,3):
 z=[v for v in rows if v['arm']==a];print(a,{k:sum(v[k] for v in z) for k in ('n','links','birth','paid','blocked','opportunities','selected','recursive_birth')},'maxdepth',max(v['depth'] for v in z))
print('events',73400320+8*1024*1536,'states',len(list(O.glob('*.bin'))))

