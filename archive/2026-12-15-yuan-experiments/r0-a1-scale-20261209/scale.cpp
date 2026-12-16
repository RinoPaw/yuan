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
 if(j==4)v=(i&1)|((i&2)<<1)|((i&4)>>1);
 g|=v<<(3*i);}return g;}

constexpr G EMPTY=0xffffffffu;
struct RNG{U r;U next(){r^=r>>12;r^=r<<25;r^=r>>27;return r*2685821657736338717ULL;}};
struct Chem{array<int,16>a,b,c;Chem(int k){RNG z{4060001ULL+(U)k};for(int i=0;i<16;i++){a[i]=z.next()%4;b[i]=i;c[i]=i;}for(int i=15;i>0;i--){swap(b[i],b[z.next()%(i+1)]);swap(c[i],c[z.next()%(i+1)]);}}};
ofstream logf0, fluxlog, events;bool logging=true;int target_width=0;U eligible=0,quenched=0;ofstream localf;
struct Site{int g=-1,e=2;G rule=EMPTY;U id=0;array<int,4> f{},v{};};
struct W{int L,chem,seed,mode,rate;RNG r;Chem law;vector<Site>x;vector<array<vector<int>,4>> tags;vector<array<vector<array<U,5>>,4>> provenance;array<int,4> total{};array<int,16> pop{};U t=0,e0=0,feed=0,heat=0,act=0,birth=0,death=0,block=0;array<U,256> ass{},activ{};array<U,16> born{},dead{},activated{};int off=-1,off2=-1,arm=0;U nextid=1;U novel=0,novelact=0,novelbirth=0;
 bool inside(int i,int w){return i/L>=L/2-w/2&&i/L<L/2+w/2&&i%L>=L/2-w/2&&i%L<L/2+w/2;}
 array<array<U,6>,2> localcnt{};
