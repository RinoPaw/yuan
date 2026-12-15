#include <cstdint>
#include <cstdio>
#include <vector>
#include <array>
#include <algorithm>
#include <fstream>
#include <string>
#include <cmath>
#include <cstdlib>
using namespace std;using U=uint64_t;using G=uint32_t;
G idperm(){G g=0;for(int i=0;i<8;i++)g|=i<<(3*i);return g;}
int eval(G g,int x){return (g>>(3*x))&7;}
G comp(G a,G b){G g=0;for(int i=0;i<8;i++)g|=eval(a,eval(b,i))<<(3*i);return g;}
G inv(G a){G g=0;for(int i=0;i<8;i++)g|=i<<(3*eval(a,i));return g;}
G base(int j){G g=0;for(int i=0;i<8;i++){int v=i;
 if(j==0)v=i^1;
 if(j==1)v=i^((i&1)?2:0);
 if(j==2)v=i^((i&3)==3?4:0);
 if(j==3)v=(i&4)|((i&1)<<1)|((i&2)>>1);
 g|=v<<(3*i);}return g;}

constexpr G EMPTY=0xffffffffu;
struct W{
 int L,m,decay,s,br,density;U r,t=0,births=0,deaths=0,attempts=0,active=0;vector<uint8_t>x;vector<G>g;vector<int>free,other;int mass0;
 U rnd(){r^=r>>12;r^=r<<25;r^=r>>27;return r*2685821657736338717ULL;}
 W(int l,int mode,int de,int seed,int birthrate,int dens):L(l),m(mode),decay(de),s(seed),br(birthrate),density(dens),r(4054301+seed),x(l*l),g(l*l),free(l*l),other(l*l){
  for(int i=0;i<L*L;i++){x[i]=rnd()&1;G v=base(rnd()%4);g[i]=rnd()%100<70?v:EMPTY;free[i]=g[i]==EMPTY;other[i]=free[i];}
  mass0=L*L;if(density==85){int a=0,b=0;for(int i=0;i<L*L;i++){a+=free[i];b+=other[i];free[i]=other[i]=0;}for(int i=0;i<a;i++)free[i%(L*L/2)]++;for(int i=0;i<b;i++)other[L*L/2+i%(L*L/2)]++;}
 }
 int nb(int i,int d){return ((i/L+(d==0)-(d==1)+L)%L)*L+(i%L+(d==2)-(d==3)+L)%L;}
 void clear(){births=deaths=attempts=active=0;}
 void run(U n,bool uncouple=false){while(n--){
 int i=rnd()%x.size(),d=rnd()%4,j=nb(i,d),k=nb(i,(d+2)%4),u=rnd()%8,ev=rnd()%64,side=rnd()%2;
 G A=g[i],B=g[k];int a=x[i]|2*x[j]|4*x[k],v=A==EMPTY?a:eval(A,a);active+=a!=v;
 x[i]=v&1;x[j]=(v>>1)&1;x[k]=(v>>2)&1;
 // One conserved construction unit per gate, free substrate diffuses. No reward or usage counter in law.
 if(ev<8&&free[i]){int dst=j;if(m==4&&!uncouple&&A!=EMPTY)dst=nb(i,d^((v&1)?1:0));else if(m==5||(m==4&&uncouple)){if(A!=EMPTY)dst=nb(i,d^((eval(A,u)&1)?1:0));}free[i]--;free[dst]++;}
 if(ev>=8&&ev<16&&other[i]){int dst=j;if(m==4&&!uncouple&&A!=EMPTY)dst=nb(i,d^((v&2)?1:0));else if(m==5||(m==4&&uncouple)){if(A!=EMPTY)dst=nb(i,d^((eval(A,u)&2)?1:0));}other[i]--;other[dst]++;}
 if(ev>=16&&ev<16+decay&&A!=EMPTY){g[i]=EMPTY;free[i]++;other[i]++;deaths++;}
 if(ev>=32&&ev<32+br&&g[j]==EMPTY&&free[j]&&other[j]){
  attempts++;G z=EMPTY;
  if(m==1)z=base(u%4);
  if(m==2&&A!=EMPTY)z=A;
  if(m>=3&&A!=EMPTY&&B!=EMPTY){
   bool ok=true;
   if(ok)z=side?comp(A,B):comp(B,A);
  }
  if(z!=EMPTY){g[j]=z;free[j]--;other[j]--;births++;}
 }
 t++;
 }}
 void report(int arm){
 int n=0,f=0,fo=0;vector<G>types;
 for(int i=0;i<(int)g.size();i++){f+=free[i];fo+=other[i];if(free[i]<0||other[i]<0)abort();if(g[i]!=EMPTY){n++;types.push_back(g[i]);if(comp(g[i],inv(g[i]))!=idperm())abort();}}
 if(n+f!=mass0||n+fo!=mass0)abort();sort(types.begin(),types.end());int k=unique(types.begin(),types.end())-types.begin();
 printf("%d,%d,%d,%d,%d,%d,%d,%llu,%d,%d,%d,%llu,%llu,%llu,%llu\n",L,m,decay,s,br,density,arm,(unsigned long long)t,n,f,k,(unsigned long long)births,(unsigned long long)deaths,(unsigned long long)attempts,(unsigned long long)active);
 }
 void save(int arm){ofstream f("transport_"+to_string(br)+"_"+to_string(density)+"_"+to_string(L)+"_"+to_string(m)+"_"+to_string(decay)+"_"+to_string(s)+"_"+to_string(arm)+"_"+to_string(t)+".bin",ios::binary);f.write((char*)x.data(),x.size());f.write((char*)g.data(),g.size()*4);f.write((char*)free.data(),free.size()*4);f.write((char*)other.data(),other.size()*4);if(!f)abort();}
};

int main(int argc,char**argv){int L=argc>1?atoi(argv[1]):16;
 puts("L,mode,decay,seed,birthrate,density,arm,t,occupied,free,types,births,deaths,attempts,active");
 for(int m=3;m<6;m++)for(int de:{1,2})for(int br:{32})for(int density:{50,85})for(int s=0;s<8;s++){
 W w(L,m,de,s,br,density);w.report(0);w.run(128ULL*L*L);w.report(0);w.run(128ULL*L*L);w.report(0);w.save(0);
 W b=w,c=w;for(int i=0;i<L*L/2;i++)if(b.g[i]!=EMPTY){b.g[i]=EMPTY;b.free[i]++;b.other[i]++;}c=b;
 for(int a=1;a<=3;a++){auto&v=a==1?w:a==2?b:c;v.clear();v.run(128ULL*L*L,a==3);v.report(a);v.save(a);}
 }return 0;}
