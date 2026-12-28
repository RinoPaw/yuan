// External draws only. No agents, resources or world updates.
#include <cstdio>
#include <cstdint>
using U=std::uint64_t;
static U r;
U rnd(){r^=r>>12;r^=r<<25;r^=r>>27;return r*2685821657736338717ULL;}
int main(){
 for(unsigned L=32;L<=64;L*=2){
  unsigned N=L*L;
  r=4059001ULL+261600;
  for(unsigned a=0;a<7*N;a++)rnd();
  for(unsigned t=0;t<2048*N;t++){
   unsigned i=rnd()%N,d=rnd()%4,k=rnd()%4,ev=rnd()%64,c=rnd()%2;
   rnd();unsigned dec=rnd()%128,rel=rnd()%64;rnd();rnd();
   if(t>=1024*N){
    unsigned v=(i<<12)|(d<<10)|(k<<8)|(ev<<2)|(c<<1)|(dec==0);
    if(std::fwrite(&v,sizeof v,1,stdout)!=1)return 1;
   }
  }
 }
}
