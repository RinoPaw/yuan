from pathlib import Path
p=Path.home()/'yuan-foundations/batch27'
f=p/'host.cpp';s=f.read_text()
s=s.replace('auto initial=init(W,seed),result=initial;void* mapped;', '''auto initial=init(W,seed);
 if(argc>9 && string(argv[9])!="-"){
  ifstream in(argv[9],ios::binary|ios::ate);
  if(!in||uint64_t(in.tellg())!=bytes)throw runtime_error("checkpoint size");
  in.seekg(0);in.read((char*)initial.data(),bytes);if(!in)throw runtime_error("checkpoint read");
  verify(initial,W);for(U w=0;w<W;w++)if(initial[W+w]!=initial[W])throw runtime_error("mixed times");
 }
 if(uint64_t(initial[W])+uint64_t(steps)*rounds>=UINT32_MAX)throw runtime_error("time overflow");
 auto result=initial;void* mapped;''')
s=s.replace('to_string(steps*rounds)+".bin"','to_string(result[W])+".bin"')
# In modes 3/4, control-selected phase changes local bond exchange propensity.
# 3: actual gate selector; 4: opposite selector, same modulation law.
a='if(coin<min(10000u,c.ar*f/5))'
b='if(c.mode>=3){U z=s^U(c.mode==4);f=z?8:2;}\n    if(coin<min(10000u,c.ar*f/5))'
s=s.replace(a,b)
a='if(coin<min(10000u,c.cr*f/5))'
b='if(c.mode>=3){U z=s^U(c.mode==4);f=z?2:8;}\n    if(coin<min(10000u,c.cr*f/5))'
s=s.replace(a,b)
f.write_text(s)
f=p/'evolve.comp';s=f.read_text()
s=s.replace('if(coin<min(10000u,c.ar*factor/5u))','if(c.mode>=3u){uint z=s^uint(c.mode==4u);factor=z==1u?8u:2u;}\n   if(coin<min(10000u,c.ar*factor/5u))')
s=s.replace('if(coin<min(10000u,c.cr*factor/5u))','if(c.mode>=3u){uint z=s^uint(c.mode==4u);factor=z==1u?2u:8u;}\n   if(coin<min(10000u,c.cr*factor/5u))')
f.write_text(s)
