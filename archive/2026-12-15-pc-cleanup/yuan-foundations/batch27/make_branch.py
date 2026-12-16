from pathlib import Path
p=Path.home()/'yuan-foundations/batch27'
s=(p/'host.cpp').read_text()
s=s.replace('K=H+9*N','K=H+9*N+2')
s=s.replace('U W,steps,mode,ar,cr;','U W,steps,mode,ar,cr,clamp;')
s=s.replace('Config c{W,steps,mode,ar,cr};','Config c{W,steps,mode,ar,cr,argc>10?U(stoul(argv[10])):0u};')
s=s.replace('U v=op==0?a^b:op==1?1-(a&b):op==2?a&b:a|b;', '''U tag=get(7),dst=tag&63,port=(tag>>6)&3,src=(tag>>8)&63,birth=tag>>14;
   auto logic=[&](U k){return k==0?a^b:k==1?1-(a&b):k==2?a&b:a|b;};
   U v=logic(op);
   if(tag && i==dst && port==2 && get(j+3)==src && get(j+8)==birth){
    get(K-2)++;if(c.clamp){U ns=c.clamp-1;U alt=logic((g>>(ns?3:1))&3);get(K-1)+=alt!=v;v=alt;s=ns;}
   }''')
s=s.replace('ifstream f("evolve.spv"','ifstream f("branch.spv"')
s=s.replace('string name="state_"','string name="branch_"+to_string(c.clamp)+"_"')
(p/'branch.cpp').write_text(s)
s=(p/'evolve.comp').read_text()
s=s.replace('uint ar;uint cr;','uint ar;uint cr;uint clamp;')
s=s.replace('uint v=logic((g>>(s==0u?1u:3u))&3u,a,b);','''uint v=logic((g>>(s==0u?1u:3u))&3u,a,b);
  uint tag=get(7),dst=tag&63u,port=(tag>>6u)&3u,src0=(tag>>8u)&63u,birth=tag>>14u;
  if(tag!=0u && i==dst && port==2u && get(ib+3u)==src0 && get(ib+8u)==birth){
   put(584u,get(584u)+1u);
   if(c.clamp!=0u){uint ns=c.clamp-1u;uint alt=logic((g>>(ns==0u?1u:3u))&3u,a,b);put(585u,get(585u)+uint(alt!=v));v=alt;s=ns;}
  }''')
(p/'branch.comp').write_text(s)
