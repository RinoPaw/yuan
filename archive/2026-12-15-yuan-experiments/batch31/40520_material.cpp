#include <cstdio>
#include <cstdint>
#include <vector>
#include <array>
#include <algorithm>
#include <cmath>
#include <fstream>
using namespace std;
using U=uint64_t;
struct World{
 int L,loc,turn,mutable_ctl;U r,n=0,feed=0,loss=0,changes=0;
 vector<uint8_t>x,f;
 U rnd(){r^=r>>12;r^=r<<25;r^=r>>27;return r*2685821657736338717ULL;}
 World(int l,int a,int b,int c,U seed):L(l),loc(a),turn(b),mutable_ctl(c),r(seed),x(l*l){for(auto &v:x)v=rnd()%256;f=x;}
 int nb(int i,int d){return (((i/L+(d==0)-(d==1)+L)%L)*L+(i%L+(d==2)-(d==3)+L)%L);}
 int mass(){int m=0;for(auto a:x)m+=__builtin_popcount((unsigned)a);return m;}
 void step(){
 int c=rnd()%x.size(),d=rnd()%4,a=nb(c,d),b=nb(c,(d+1+rnd()%2)%4);
 int aa=rnd()%x.size(),bb=rnd()%x.size(),mix=rnd()%1024,slot=rnd()%x.size(),bit=rnd()%8,coin=rnd()%1024,which=rnd()%2;
 if(loc==2||(loc==1&&mix<256)){a=aa;b=bb;}
 uint8_t z=mutable_ctl?x[c]:f[c];int p=z&7,q=(z>>3)&7;
 if(a!=b&&a!=c&&b!=c&&(z&128)&&((x[a]>>p&1)!=(x[b]>>q&1))){x[a]^=1<<p;x[b]^=1<<q;changes++;}
 if(coin<turn){int old=x[slot]>>bit&1;if(which&&!old){x[slot]|=1<<bit;feed++;}if(!which&&old){x[slot]&=~(1<<bit);loss++;}}
 n++;
 }
 void run(U k){while(k--)step();}
 void report(int seed,int arm,int initial){double near=0;array<int,256> h{};for(int i=0;i<(int)x.size();i++){h[x[i]]++;near+=__builtin_popcount((unsigned)(x[i]^x[nb(i,2)]))+__builtin_popcount((unsigned)(x[i]^x[nb(i,0)]));}
 double H=0;for(int k:h)if(k){double p=double(k)/x.size();H-=p*log2(p);}if((int64_t)mass()!=initial+(int64_t)feed-(int64_t)loss)abort();
 printf("%d,%d,%d,%d,%d,%d,%llu,%d,%llu,%llu,%llu,%.8f,%.8f\n",L,loc,turn,mutable_ctl,seed,arm,(unsigned long long)n,mass(),(unsigned long long)feed,(unsigned long long)loss,(unsigned long long)changes,H,near/(16*x.size()));}
};
int main(){puts("L,locality,turnover,mutable,seed,arm,t,mass,feed,loss,changes,entropy,neighbor_diff");
for(int L:{16,32})for(int loc=0;loc<3;loc++)for(int turn:{0,16,128})for(int m=0;m<2;m++)for(int s=0;s<8;s++){
 World w(L,loc,turn,m,4052001+s);int mass=w.mass();w.report(s,0,mass);
 for(int t:{32,96,384}){w.run((U)t*L*L);w.report(s,0,mass);}
 World b=w; // spatial permutation intervention; preserve composition and RNG
 U rr=b.r;for(int i=b.x.size()-1;i>0;i--)swap(b.x[i],b.x[b.rnd()%(i+1)]);b.r=rr;
 for(int t:{32,96,384}){w.run((U)t*L*L);b.run((U)t*L*L);w.report(s,1,mass);b.report(s,2,mass);}
 auto path=to_string(L)+"_"+to_string(loc)+"_"+to_string(turn)+"_"+to_string(m)+"_"+to_string(s);
 for(int arm=1;arm<=2;arm++){auto&v=arm==1?w:b;ofstream f("material_"+path+"_"+to_string(arm)+".bin",ios::binary);f.write((char*)v.x.data(),v.x.size());if(!f)return 2;}
}return 0;}
