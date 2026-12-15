from pathlib import Path
p=Path(r'D:\yuan-experiments\batch29')
for name in ('host.cpp','evolve.comp'):
 f=p/name;s=f.read_text()
 # Encode external regime in high bits, local mechanism in low four bits.
 s=s.replace('c.mode==','(c.mode%16)==')
 if name.endswith('.comp'):
  a=s.index('uint inputBit(');b=s.index('const int dx',a)
  s=s[:a]+'''uint inputBit(uint i,uint p,uint t){uint a=get(base(i)+1u+p);if(a!=E)return bit(a);
 uint env=(get(base(i))>>9u)&1u,phase=t/1024u,m=c.mode%16u,h=c.mode/16u;
 uint v=(i/8u+p+phase)&1u;
 if(m==10u||h==1u)v=(i%8u+t/512u+p)&1u;
 if(m==11u||h==2u)v=(i/8u+(t/512u)%4u+p)&1u;
 if(h==3u)v=(i/8u+i%8u+p+phase)&1u;
 if(h==4u)v=uint((phase+p+i/8u)%8u==0u);
 if(h==5u)v=(uint(bitCount(i*2654435761u))+(phase>>1u)+p)&1u;
 return (m==6u||m==7u)?env^v:v;}
'''+s[b:]
  s=s.replace('if((c.mode%16)==5u)', 'if((c.mode%16)==5u)')
  s=s.replace('if(z!=old){put(ib,z);changes++;}', '''if((c.mode%16)==12u){uint src=get(ib+3u);if(src!=E){uint v2=table(get(base(src)),s),shift=1u+4u*s;z=(old&~(15u<<shift))|(v2<<shift);}}
   if((c.mode%16)==13u){uint shift=1u+4u*s,mask=15u<<shift;z=(old&~mask)|(h&mask);put(ub,(h&~mask)|(old&mask));}
   if((c.mode%16)==14u){uint mask=512u;z=(old&~mask)|(h&mask);put(ub,(h&~mask)|(old&mask));}
   if((c.mode%16)==15u){uint mask=1u<<(1u+rp);z=old^((v!= (g&1u))?mask:0u);}
   if(z!=old){put(ib,z);changes++;}''')
 else:
  a=s.index(' auto input=');b=s.index(' for(U k=0;',a)
  s=s[:a]+''' auto input=[&](U i,U p){U a=get(H+9*i+1+p);if(a!=E)return bit(a);
 U env=(get(H+9*i)>>9)&1,phase=t/1024,m=c.mode%16,h=c.mode/16,v=(i/8+p+phase)&1;
 if(m==10||h==1)v=(i%8+t/512+p)&1;
 if(m==11||h==2)v=(i/8+(t/512)%4+p)&1;
 if(h==3)v=(i/8+i%8+p+phase)&1;
 if(h==4)v=U((phase+p+i/8)%8==0);
 if(h==5){U a=i*2654435761u,n=0;while(a){n+=a&1;a>>=1;}v=(n+(phase>>1)+p)&1;}
 return m==6||m==7?env^v:v;};
'''+s[b:]
  s=s.replace('if(z!=old){get(j)=z;get(7)++;}', '''if((c.mode%16)==12){U src=get(j+3);if(src!=E){U v2=tab(get(H+9*src),s),shift=1+4*s;z=(old&~(15u<<shift))|(v2<<shift);}}
 if((c.mode%16)==13){U shift=1+4*s,mask=15u<<shift;z=(old&~mask)|(h&mask);get(ub)=(h&~mask)|(old&mask);}
 if((c.mode%16)==14){U mask=512u;z=(old&~mask)|(h&mask);get(ub)=(h&~mask)|(old&mask);}
 if((c.mode%16)==15)z=old^((v!=(g&1))?mask:0u);
 if(z!=old){get(j)=z;get(7)++;}''')
 f.write_text(s)
