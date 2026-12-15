#include <cstdio>
#include <cstdint>
#include <vector>
#include <array>
#include <algorithm>
#include <fstream>
#include <string>
#include <cmath>
using namespace std;using U=uint64_t;
U hash64(U x){x+=0x9e3779b97f4a7c15ULL;x=(x^(x>>30))*0xbf58476d1ce4e5b9ULL;x=(x^(x>>27))*0x94d049bb133111ebULL;return x^(x>>31);}
struct W{
 int L,mode,seed;U t=0,r;vector<uint8_t>x,f;vector<int>id;array<U,4>op{},boundary{},entry{},stay{},change{},novel{};vector<uint64_t>seen;int stride;U moves=0;
 W(int l,int m,int s):L(l),mode(m),seed(s),r(4052800+s),x(l*l),id(l*l),seen((l*l)*((l*l+63)/64)),stride((l*l+63)/64){for(int i=0;i<L*L;i++){x[i]=rnd()%256;id[i]=i;seen[i*stride+i/64]|=1ULL<<(i%64);}f=x;}
 U rnd(){r^=r>>12;r^=r<<25;r^=r>>27;return r*2685821657736338717ULL;}
 int nb(int i,int d){return (((i/L+(d==0)-(d==1)+L)%L)*L+(i%L+(d==2)-(d==3)+L)%L);}
 int zone(int i,int flip){return (((i/L>=L/2)*2+(i%L>=L/2))+seed%4+2*flip)%4;}
 int sig(int i,int flip){int z=zone(i,flip);U k=t/(8*L*L);if(z==0)return (i%2);if(z==1)return ((i%2)^(k&1));if(z==2)return ((i%2)^((k^(k>>1))&1));return hash64(U(seed)*0x100000001b3ULL+t*L*L+i)&1;}
 void clear(){op={};boundary={};entry={};stay={};change={};novel={};moves=0;}
 void run(U n,int flip){while(n--){
 int a=rnd()%x.size(),d=rnd()%4,b=nb(a,d);uint8_t u=x[a],v=x[b],randctl=rnd()%256;
 int s=sig(a,flip),z=zone(b,flip);int ctl=mode==1?f[id[a]]:mode==2?randctl:u;int p=(ctl>>1)&7,q=(ctl>>4)&7;
 // No target, reward, or visit-memory in dynamics. One local bit operation and optional material exchange.
 int gate=((ctl&1)^s);if(mode==3)gate=randctl&1;
 op[z]++;int za=zone(a,flip);if(za!=z){boundary[z]++;boundary[za]++;}if(gate){swap(x[a],x[b]);swap(id[a],id[b]);moves++;if(za!=z){entry[z]++;entry[za]++;}else stay[z]++;for(int pos:{a,b}){U bit=1ULL<<(pos%64);U &v=seen[id[pos]*stride+pos/64];if(!(v&bit)){novel[zone(pos,flip)]++;v|=bit;}}}
 // Local interaction: the source bit and locally available field alter the destination.
 int before=x[b];int bit=((x[a]>>p)&1)^s;if(bit)x[b]^=1<<q;change[z]+=(before!=x[b]);t++;
 }}
 void report(int arm,int flip){for(int z=0;z<4;z++)printf("%d,%d,%d,%d,%llu,%d,%llu,%llu,%llu,%llu,%llu,%llu,%llu\n",L,mode,seed,arm,(unsigned long long)t,z,(unsigned long long)op[z],(unsigned long long)boundary[z],(unsigned long long)entry[z],(unsigned long long)stay[z],(unsigned long long)change[z],(unsigned long long)novel[z],(unsigned long long)moves);}
};
int main(int argc,char**argv){int L=argc>1?atoi(argv[1]):24;puts("L,mode,seed,arm,t,zone,op,boundary,entry,stay,change,novel,moves");
for(int m=0;m<4;m++)for(int s=0;s<16;s++){
 W w(L,m,s);w.run(256ULL*L*L,0);w.report(0,0);W b=w;w.clear();b.clear();w.run(256ULL*L*L,0);b.run(256ULL*L*L,1);w.report(1,0);b.report(2,1);
 for(int a=1;a<=2;a++){auto&v=a==1?w:b;ofstream f("spatial2_"+to_string(L)+"_"+to_string(m)+"_"+to_string(s)+"_"+to_string(a)+".bin",ios::binary);f.write((char*)v.x.data(),v.x.size());}
}return 0;}
