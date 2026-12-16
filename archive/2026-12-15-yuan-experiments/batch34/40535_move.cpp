#include <cstdint>
#include <cstdio>
#include <vector>
#include <array>
#include <algorithm>
#include <fstream>
#include <string>
using namespace std;using U=uint64_t;
U hash64(U x){x+=0x9e3779b97f4a7c15ULL;x=(x^(x>>30))*0xbf58476d1ce4e5b9ULL;x=(x^(x>>27))*0x94d049bb133111ebULL;return x^(x>>31);}
struct W{
 int L,m,s;U r,t=0;vector<uint8_t>x,initial;vector<int>id;vector<uint64_t>seen;int stride;
 array<U,4>exposure{},choices{},cross{},novel{},updates{};U moves=0;
 W(int l,int mode,int seed):L(l),m(mode),s(seed),r(4053501+seed),x(l*l),id(l*l),seen(l*l*((l*l+63)/64)),stride((l*l+63)/64){for(int i=0;i<L*L;i++){x[i]=rnd()%256;id[i]=i;seen[i*stride+i/64]|=1ULL<<(i%64);}initial=x;}
 U rnd(){r^=r>>12;r^=r<<25;r^=r>>27;return r*2685821657736338717ULL;}
 int nb(int i,int d){return ((i/L+(d==0)-(d==1)+L)%L)*L+(i%L+(d==2)-(d==3)+L)%L;}
 int zone(int i,int flip){return ((i/L>=L/2)*2+(i%L>=L/2)+s%4+2*flip)%4;}
 int sig(int i,int flip){int z=zone(i,flip);U k=t/(4*L*L);if(z==0)return i%2;if(z==1)return (i%2)^(k&1);if(z==2)return (i%2)^((k^(k>>1))&1);return hash64(U(s)*0x100000001b3ULL+t*L*L+i)&1;}
 void reset(){exposure={};choices={};cross={};novel={};updates={};moves=0;}
 void run(U n,int flip,bool uncouple=false){while(n--){
 int a=rnd()%x.size(),fallback=rnd()%4,coin=rnd()%4;uint8_t c=rnd()%256,old=x[a];int pos[4],v[4];for(int d=0;d<4;d++){pos[d]=nb(a,d);v[d]=sig(pos[d],flip);exposure[zone(pos[d],flip)]++;}
 int ctl=m==1?initial[id[a]]:m==2?c:old;int read=(ctl>>6)&3;
 int sensor=v[read];int dir=((ctl>>2)&3)^((sensor)?(ctl&3):0);
 if(m==2||m==3||uncouple)dir=fallback;
 int b=pos[dir],z=zone(b,flip);choices[z]++;
 // all selected exchanges execute, no regional reward or accept/reject gate
 swap(x[a],x[b]);swap(id[a],id[b]);moves++;cross[z]+=(zone(a,flip)!=z);
 for(int p:{a,b}){U bit=1ULL<<(p%64);U &v=seen[id[p]*stride+p/64];if(!(v&bit)){novel[zone(p,flip)]++;v|=bit;}}
 // physically local signal-dependent writes, no success score
 int k=(ctl>>3)&7;int delta=((old>>5)&1)^sig(b,flip);
 if(coin==0 && delta){x[b]^=1<<k;updates[z]++;}
 t++;
 }}
 void report(int arm){for(int z=0;z<4;z++)printf("%d,%d,%d,%d,%llu,%d,%llu,%llu,%llu,%llu,%llu,%llu\n",L,m,s,arm,(unsigned long long)t,z,(unsigned long long)exposure[z],(unsigned long long)choices[z],(unsigned long long)cross[z],(unsigned long long)novel[z],(unsigned long long)updates[z],(unsigned long long)moves);}
 void save(int a){ofstream f("move_"+to_string(L)+"_"+to_string(m)+"_"+to_string(s)+"_"+to_string(a)+".bin",ios::binary);f.write((char*)x.data(),x.size());f.write((char*)id.data(),id.size()*sizeof(int));if(!f)abort();}
};
int main(int argc,char**argv){int L=argc>1?atoi(argv[1]):16;puts("L,mode,seed,arm,t,zone,exposure,choices,cross,novel,updates,moves");
for(int m=0;m<4;m++)for(int s=0;s<16;s++){
 W w(L,m,s);w.run(128ULL*L*L,0);w.report(0);w.reset();w.run(128ULL*L*L,0);w.report(1);
 W b=w,c=w;w.reset();b.reset();c.reset();w.run(128ULL*L*L,0);b.run(128ULL*L*L,1);c.run(128ULL*L*L,0,true);w.report(2);b.report(3);c.report(4);w.save(2);b.save(3);c.save(4);
}return 0;}
