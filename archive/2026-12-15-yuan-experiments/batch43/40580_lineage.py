import pathlib,json,numpy as np,collections,csv
O=pathlib.Path(__file__).resolve().parent;rows=[]
hdr=next(csv.reader((O/'40576_L32_p3.csv').open(encoding='utf-8-sig')))
for s in range(120,128):
 ev=np.fromfile(O/f'events_{s}.bin',dtype='<u8').reshape(-1,7);live={};born={};depth={};counts=collections.Counter();mask=np.zeros(1024,np.uint8);last=-1
 for t,k,i,p,site,slot,aux in map(lambda v:map(int,v),ev):
  assert t>=last and 0<=site<1024 and 0<=slot<4;last=t;counts[f'event_{k}']+=1
  if k==0:
   assert i not in born and (mask[site]&(1<<slot))==0
   if p:assert p in live and live[p][0]==site
   depth[i]=depth[p]+1 if p else 0;counts['recursive']+=bool(p)
   born[i]=(site,slot,t);live[i]=(site,slot);mask[site]|=1<<slot
  elif k==1:
   assert live.pop(i)==(site,slot);mask[site]^=1<<slot;born[i]=(*born[i],t)
  elif k in (2,3):
   assert i in born and born[i][:2]==(site,slot)
   assert i in live or (k==3 and len(born[i])==4 and born[i][3]==t)
   if k==2:counts['additive_birth']+=aux==0
   counts['recursive_used']+=k==2 and depth[i]>0
  else:raise ValueError(k)
 raw=(O/f'traced_3_0_2_32_5_4_0_{s}_0_524288.bin').read_bytes();assert np.array_equal(mask,np.frombuffer(raw,dtype='u1',offset=3*1024,count=1024))
 v=dict(zip(hdr,next(csv.reader((O/f'trace_{s}.csv').open(encoding='utf-8-sig')))))
 for k,key in enumerate(('linkbirth','linkdeath','linked_birth','signal_cost')):assert counts[f'event_{k}']==int(v[key])
 assert counts['recursive']==int(v['recursive_linkbirth'])
 rows.append(dict(seed=s,**counts,max_depth=max(depth.values(),default=0),live=len(live)))
(O/'40580_lineage.json').write_text(json.dumps(rows,indent=2));print(rows);print('total',dict(collections.Counter({k:sum(r.get(k,0) for r in rows) for k in ('event_0','event_1','event_2','event_3','recursive','additive_birth','recursive_used','live')})),'max depth',max(r['max_depth'] for r in rows))
print('events',64*640*2048+24*1024*2048+8*1024*512)

