from pathlib import Path
import shutil
p=Path(r'D:\yuan-experiments\batch29\recovery40505'); b=p.parent/'reversible40504'
for n in ('host.cpp','evolve.comp'):
 s=(b/n).read_text()
 if n.endswith('.comp'):
  anchor='z=(old&~(15u<<sh))|(nf<<sh);'
  extra='''if(m==5u)nf=f^(1u<<(a+2u*b));
 if(m==10u && bit(u)!=v)nf=f^(1u<<(a+2u*b));
 if(m==11u)nf=f^((q&1u)<<(a+2u*b));
 if(m==12u)nf=(f&~(1u<<(a+2u*b)))|((bit(u)^v)<<(a+2u*b));
 '''
 else:
  anchor='z=(old&~(15u<<sh))|(nf<<sh);'
  extra='''if(m==5)nf=f^(1u<<(a+2u*b));
 if(m==10 && bit(u)!=v)nf=f^(1u<<(a+2u*b));
 if(m==11)nf=f^((q&1u)<<(a+2u*b));
 if(m==12)nf=(f&~(1u<<(a+2u*b)))|((bit(u)^v)<<(a+2u*b));
 '''
 assert s.count(anchor)==1
 (p/n).write_text(s.replace(anchor,extra+anchor))

