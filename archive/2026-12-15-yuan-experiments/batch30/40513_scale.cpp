#include <cstdio>
#include <cstdint>
#include <vector>
#include <array>
#include <cmath>
#include <fstream>
#include <string>
#include <algorithm>
using namespace std;
struct W{
 int L,mode;uint64_t r;vector<uint8_t>x,f;uint64_t n=0,changes=0;
 uint64_t rnd(){r^=r>>12;r^=r<<25;r^=r>>27;return r*2685821657736338717ULL;}
 W(int l,int m,uint64_t s):L(l),mode(m),r(s),x(l*l){for(auto &v:x)v=rnd()%256;f=x;}
 int nb(int a,int d){int i=a/L,j=a%L;return ((i+(d==0)-(d==1)+L)%L)*L+(j+(d==2)-(d==3)+L)%L;}
 int mass(){int n=0;for(auto v:x)for(int k=0;k<8;k++)n+=(v>>k)&1;return n;}
 void run(uint64_t steps){while(steps--){
 int c=rnd()%x.size(),d=rnd()%4,a=nb(c,d),b=nb(c,(d+1+rnd()%2)%4);
 uint8_t randctl=rnd()%256;uint8_t z=(mode==1||mode==3||mode==6)?f[c]:x[c];if(mode==4||mode==7)z=randctl;
 int p=z&7,q=(z>>3)&7,op=z>>6;int u=(x[a]>>p)&1,v=(x[b]>>q)&1;
 if(mode<=1||mode==4){if((op&1)&&u!=v){x[a]^=1<<p;x[b]^=1<<q;changes++;}}
 else{int k=mode>=5? (v^((op&1)?u:0)) : (op==0?v:op==1?u:op==2?(u^v):(u&v));if(v!=k){x[b]^=1<<q;changes++;}}
 n++;}}
 void report(int seed,const vector<uint8_t>&prev){
 array<int,256> h{};vector<int> pair(65536);double H=0,J=0;int changed=0,edge=0;
 for(int i=0;i<(int)x.size();i++){h[x[i]]++;pair[256*x[i]+x[nb(i,2)]]++;changed+=x[i]!=prev[i];for(int k=0;k<8;k++)edge+=((x[i]^x[nb(i,2)])>>k)&1;}
 double N=x.size();for(int v:h)if(v){double p=v/N;H-=p*log2(p);}for(int v:pair)if(v){double p=v/N;J-=p*log2(p);}
 printf("%d,%d,%d,%llu,%d,%llu,%.8f,%.8f,%.8f,%.8f\n",mode,L,seed,(unsigned long long)n,mass(),(unsigned long long)changes,H,2*H-J,edge/(8*N),changed/N);
 }
};
int main(){puts("mode,L,seed,steps,mass,changes,entropy,pair_mi_biased,neighbor_bit_diff,changed_sites");for(int L:{16,64})for(int m=0;m<8;m++)for(int s=1;s<=8;s++){W w(L,m,4051300+s);int mass=w.mass();auto p=w.x;w.report(s,p);for(int t=0;t<3;t++){p=w.x;w.run((t==0?32:t==1?96:384)*L*L);if((m<=1||m==4)&&w.mass()!=mass)return 2;w.report(s,p);}string name="scale_"+to_string(L)+"_"+to_string(m)+"_"+to_string(s)+".bin";ofstream f(name,ios::binary);f.write((char*)w.x.data(),w.x.size());if(!f)return 3;}return 0;}