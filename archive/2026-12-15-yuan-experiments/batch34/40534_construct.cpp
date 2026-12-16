#include <cstdint>
#include <cstdio>
#include <vector>
#include <array>
#include <algorithm>
#include <fstream>
#include <string>
#include <cmath>
using namespace std;using U=uint64_t;
struct W{
 int L,m,s;U r,t=0,writes=0,flips=0;vector<uint8_t> x,g;array<U,16>born{};
 U rnd(){r^=r>>12;r^=r<<25;r^=r>>27;return r*2685821657736338717ULL;}
 W(int l,int mode,int seed):L(l),m(mode),s(seed),r(4053401+seed),x(l*l),g(l*l){int initial[]={6,7,8,14};for(int i=0;i<L*L;i++){x[i]=rnd()&1;g[i]=initial[rnd()%4];}}
 int nb(int i,int d){return ((i/L+(d==0)-(d==1)+L)%L)*L+(i%L+(d==2)-(d==3)+L)%L;}
 int comp(int f,int q,int side){int z=0;for(int k=0;k<4;k++){int a=(q>>k)&1;int j=side?((k&1)|2*a):((k&2)|a);z|=((f>>j)&1)<<k;}return z;}
 void run(U n){while(n--){
 int i=rnd()%x.size(),d=rnd()%4,j=nb(i,d),k=nb(i,(d+1)%4),event=rnd()%32,side=rnd()%2;
 int v=(g[i]>>(x[j]+2*x[k]))&1;flips+=(v!=x[i]);x[i]=v;
 if(event==0){int a=g[i],b=g[j],z=a;
 if(m==1){z=b;g[j]=a;}
 if(m==2)z=b;
 if(m==3)z=comp(a,b,side);
 if(m==4)z=a^b;
 if(m==5)z=a^((b<<1|b>>3)&15);
 if(z!=a){writes++;born[z]++;g[i]=z;}}
 t++;
 }}
 void report(int arm){
 array<int,16> h{};for(auto v:g)h[v]++;int types=0,novel=0;for(int v=0;v<16;v++){types+=h[v]>0;if(v!=6&&v!=7&&v!=8&&v!=14)novel+=h[v];}
 printf("%d,%d,%d,%d,%llu,%d,%d,%d,%llu,%llu",L,m,s,arm,(unsigned long long)t,types,h[0]+h[15],novel,(unsigned long long)writes,(unsigned long long)flips);
 for(int v:h)printf(",%d",v);puts("");
 }
 void save(int arm){ofstream f("construct_"+to_string(L)+"_"+to_string(m)+"_"+to_string(s)+"_"+to_string(arm)+"_"+to_string(t)+".bin",ios::binary);f.write((char*)x.data(),x.size());f.write((char*)g.data(),g.size());if(!f)abort();}
};
int main(int argc,char**argv){int L=argc>1?atoi(argv[1]):16;
 puts("L,mode,seed,arm,t,types,constants,novel,writes,flips,h0,h1,h2,h3,h4,h5,h6,h7,h8,h9,h10,h11,h12,h13,h14,h15");
 for(int m=0;m<6;m++)for(int s=0;s<16;s++){
 W w(L,m,s);w.report(0);w.save(0);w.run(32ULL*L*L);w.report(0);w.run(96ULL*L*L);w.report(0);w.save(0);auto early=w.g;
 w.run(384ULL*L*L);w.report(0);w.save(0);
 W b=w,c=w;b.g=early;U r=c.r;for(int i=c.g.size()-1;i>0;i--)swap(c.g[i],c.g[c.rnd()%(i+1)]);c.r=r;
 for(int a=1;a<=3;a++){auto&v=a==1?w:a==2?b:c;v.run(128ULL*L*L);v.report(a);v.save(a);}
 }return 0;}
