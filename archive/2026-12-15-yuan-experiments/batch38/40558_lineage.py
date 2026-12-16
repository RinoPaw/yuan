import pathlib,json,numpy as np,statistics as st,collections
O=pathlib.Path(__file__).resolve().parent;rows=[]
for m in (2,3):
 for h in (50,85):
  for s in range(40,48):
   f=O/f'trace_{m}_{h}_{s}.bin';ev=np.fromfile(f,dtype='<u8').reshape(-1,8)
   g=np.full(1024,0xffffffff,dtype=np.uint32);loc={};byid={};C={};cpos=[set() for _ in range(1024)]
   depth={};pa={};stats=collections.Counter();lifetime=[];cage=[];parents=[]
   last=-1
   for row in ev:
    t,k,i,site,a,b,c,q=map(int,row);assert t>=last;last=t;stats[f'event_{k}']+=1
    if k in (0,1):
     assert i not in byid and g[site]==0xffffffff
     if k==0:depth[i]=0;pa[i]=set()
     else:
      assert a in loc and b in loc and a!=b
      assert a in byid and b in byid
      pa[i]={a,b}
      if c:
       assert c in C and c in cpos[site]
       producer,ct,cs=C.pop(c);cpos[site].remove(c)
       stats['complex_birth']+=1;cage.append(t-ct)
       stats['producer_alive']+=producer in loc
       stats['producer_is_parent']+=producer in (a,b)
       stats['producer_complex_origin']+=depth[producer]>0
       stats['nonparent_producer']+=producer not in (a,b)
       depth[i]=depth[producer]+1;parents.append((producer,i,a,b))
      else:depth[i]=0
     g[site]=q;loc[i]=site;byid[i]=(q,t)
    elif k==2:
     assert loc.pop(i)==site and g[site]==q;g[site]=0xffffffff;lifetime.append(t-byid[i][1])
    elif k==3:
     assert loc[i]==site and g[site]==q and g[a]==0xffffffff
     g[a]=q;g[site]=0xffffffff;loc[i]=a
    elif k==4:
     assert a in loc and byid[a][0]==q and i not in C;C[i]=(a,t,site);cpos[site].add(i)
    elif k==5:
     assert i in C and i in cpos[site];cpos[site].remove(i);cpos[a].add(i)
    elif k==6:
     assert i in C and i in cpos[site];C.pop(i);cpos[site].remove(i)
    else:raise RuntimeError(k)
   b=(O/f'replay_32_{h}_32_{m}_1_{s}_0_524288.bin').read_bytes()
   assert np.array_equal(g,np.frombuffer(b,dtype='<u4',offset=1024,count=1024))
   assert np.array_equal(np.array(list(map(len,cpos))),np.frombuffer(b,dtype='<i4',offset=13*1024,count=1024))
   assert stats['event_4']==stats['event_6']+stats['complex_birth']+len(C)
   assert stats['event_0']+stats['event_1']-stats['event_2']==len(loc)
   stats['complex_remaining']=len(C);stats['live']=len(loc);stats['max_chain']=max(depth.values(),default=0)
   stats['chain_ge2']=sum(v>=2 for v in depth.values());stats['chain_ge3']=sum(v>=3 for v in depth.values())
   rows.append(dict(mode=m,layout=h,seed=s,**stats,median_complex_age=float(np.median(cage)) if cage else None,median_gate_lifetime=float(np.median(lifetime)) if lifetime else None))
(O/'40558_lineage.json').write_text(json.dumps(rows,indent=2))
for m in (2,3):
 for h in (50,85):
  r=[v for v in rows if (v['mode'],v['layout'])==(m,h)];keys=['event_1','event_4','event_5','event_6','complex_birth','producer_alive','producer_is_parent','producer_complex_origin','nonparent_producer','chain_ge2','chain_ge3','complex_remaining'];print(m,h,{k:sum(v.get(k,0) for v in r) for k in keys},'max chain',max(v['max_chain'] for v in r),'median age',st.mean(v['median_complex_age'] for v in r if v['median_complex_age'] is not None))
print('total records',sum(sum(v.get(f'event_{k}',0) for k in range(7)) for v in rows))

