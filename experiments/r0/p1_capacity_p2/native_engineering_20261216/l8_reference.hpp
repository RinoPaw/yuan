#pragma once
#include <array>
#include <vector>
#include <cmath>
#include <cassert>
#include <cstdint>
#include <algorithm>
#include <optional>
#include <iostream>
using namespace std;
namespace lh8 {
using I=int64_t; using V=array<I,4>; // M,F,W,A
constexpr int L=8,N=64,NB=112,D=8*N*84*9;
struct State {array<uint8_t,N> s{};array<uint8_t,NB> b{}; bool operator==(const State& x)const{return s==x.s&&b==x.b;}};
struct Edge {int i,j,d;};
struct Key {int slot,i,o=0,u=0;};
inline bool mat(int s){return s>=1&&s<=8;}
inline bool act(int s){return s>=5&&s<=8;}
inline int cap(int m,int s){return mat(s)?m==1?2:m==2?3:2+act(s):0;}
inline bool inner(int i){return i%L>0&&i%L<L-1&&i/L>0&&i/L<L-1;}
inline V cnt(int s){return {mat(s),s==9,s==10,act(s)};}
inline V sub(V a,V b){for(int z=0;z<4;z++)a[z]-=b[z];return a;}
inline void add(V& a,V b,I k=1){for(int z=0;z<4;z++)a[z]+=k*b[z];}
inline bool contact(int a,int b,int d){return mat(a)&&mat(b)&&(a-1)%4!=d&&(b-1)%4!=(d+2)%4;}
inline int siteE(int s){return act(s)?12:s==10?-4:0;}
inline int pairE(int a,int b,int d){if(mat(a)&&mat(b))return -3-(contact(a,b,d)?13+12*(act(a)&&act(b)):0);return (mat(a)&&b>=9)||(mat(b)&&a>=9)?-2:0;}
struct Geo {
 array<array<int,4>,N> nb{},eid{};array<Edge,NB> edge{};
 Geo(){for(auto& r:nb)r.fill(-1);for(auto& r:eid)r.fill(-1);int e=0;
   for(int i=0;i<N;i++)for(int d:{0,3}){int j=d==0?(i%L<L-1?i+1:-1):(i/L<L-1?i+L:-1);if(j<0)continue;
     int r=(d+2)%4;nb[i][d]=j;nb[j][r]=i;eid[i][d]=eid[j][r]=e;edge[e++]={i,j,d};}
   assert(e==NB);}
};
inline const Geo G{};
struct Scan {bool ok=true;V whole{},inside{};array<int,N> used{},deg{};int E=0,K=0,B=0,trivalent=0,port=0,pair=0,legal=0;};
inline Scan scan(const State& x,int m){
 Scan r;for(int i=0;i<N;i++){int s=x.s[i];if(s>10){r.ok=false;return r;}add(r.whole,cnt(s));if(inner(i))add(r.inside,cnt(s));r.E+=siteE(s);}
 for(int e=0;e<NB;e++){auto [i,j,d]=G.edge[e];int a=x.s[i],b=x.s[j];bool c=contact(a,b,d);
   r.K+=c;r.E+=pairE(a,b,d);if(!x.b[e])continue;int k=x.b[e]-1,p=k/3,q=k%3;
   if(k<0||k>=9||!c||p>=cap(m,a)||q>=cap(m,b)||(r.used[i]&(1<<p))||(r.used[j]&(1<<q))){r.ok=false;return r;}
   r.used[i]|=1<<p;r.used[j]|=1<<q;r.deg[i]++;r.deg[j]++;r.B++;}
 int ndeg=0;for(int i=0;i<N;i++){ndeg+=r.deg[i];assert(r.deg[i]<=cap(m,x.s[i]));r.trivalent+=r.deg[i]==3;}assert(ndeg==2*r.B);
 for(int e=0;e<NB;e++)if(!x.b[e]){auto [i,j,d]=G.edge[e];if(!mat(x.s[i])||!mat(x.s[j]))continue;int p=cap(m,x.s[i])-r.deg[i],q=cap(m,x.s[j])-r.deg[j];r.port+=p*q;r.pair+=(p>0&&q>0);if(contact(x.s[i],x.s[j],d))r.legal+=p*q;}
 return r;
}
struct Move{State y;Key rev;int q;Scan after;};
inline optional<Move> propose(const State& x,const Scan& before,int m,Key k){
 assert(before.ok);if(k.i<0||k.i>=N||k.slot<0||k.slot>7)return nullopt;
 State y=x;Key inv=k;int i=k.i,s=x.s[i],o=k.o,j=-1,t=-1;
 if(k.slot==0||k.slot==3||k.slot==6){if(o<0||o>=4)return nullopt;j=G.nb[i][o];if(j<0)return nullopt;}
 switch(k.slot){
 case 0:if(!s||x.s[j])return nullopt;y.s[j]=s;y.s[i]=0;inv={0,j,(o+2)%4,0};break;
 case 1:if(!mat(s)||o<0||o>=4||(s-1)%4==o)return nullopt;y.s[i]=(act(s)?5:1)+o;inv.o=(s-1)%4;break;
 case 2:if(!mat(s))return nullopt;y.s[i]=act(s)?s-4:s+4;break;
 case 3:if(mat(s)&&!act(s)&&x.s[j]==9){y.s[i]=s+4;y.s[j]=10;}else if(act(s)&&x.s[j]==10){y.s[i]=s-4;y.s[j]=9;}else return nullopt;break;
 case 4:if(inner(i)||o<0||o>=7)return nullopt;
   if(!s&&o<6){y.s[i]=o<4?o+1:o==4?9:10;inv.o=6;}
   else if(o==6&&((mat(s)&&!act(s))||s>=9)){y.s[i]=0;inv.o=s<=4?s-1:s==9?4:5;}else return nullopt;break;
 case 5:{if(o<0||o>=16)return nullopt;int df=o/4,dv=o%4;if(df==dv)return nullopt;j=G.nb[i][df];t=G.nb[i][dv];if(j<0||t<0)return nullopt;
   if(mat(s)&&!act(s)&&x.s[j]==9&&!x.s[t]){y.s[i]=10;y.s[j]=0;y.s[t]=s+4;}
   else if(s==10&&!x.s[j]&&act(x.s[t])){y.s[i]=x.s[t]-4;y.s[j]=9;y.s[t]=0;}else return nullopt;break;}
 case 6:{if(!contact(s,x.s[j],o)||k.u<0||k.u>=9)return nullopt;int p=k.u/3,q=k.u%3;if(p>=cap(m,s)||q>=cap(m,x.s[j]))return nullopt;int e=G.eid[i][o],code=1+(G.edge[e].i==i?3*p+q:3*q+p);
   if(x.b[e]){if(x.b[e]!=code)return nullopt;y.b[e]=0;}else{if((before.used[i]&(1<<p))||(before.used[j]&(1<<q)))return nullopt;y.b[e]=code;}break;}
 default:return nullopt;
 }
 auto a=scan(y,m);if(!a.ok)return nullopt;
 constexpr int weights[]={189,189,756,189,108,63,21,0};
 return Move{y,inv,weights[k.slot],a};
}
// Independent local E,K delta: evaluate each changed site and touched edge once.
inline pair<int,int> local_delta(const State& x,const State& y){
 int E=0,K=0;array<bool,N> changed{};for(int i=0;i<N;i++)if(x.s[i]!=y.s[i]){changed[i]=true;E+=siteE(y.s[i])-siteE(x.s[i]);}
 for(auto [i,j,d]:G.edge)if(changed[i]||changed[j]){E+=pairE(y.s[i],y.s[j],d)-pairE(x.s[i],x.s[j],d);K+=contact(y.s[i],y.s[j],d)-contact(x.s[i],x.s[j],d);}
 return {E,K};
}
inline pair<V,V> regional(const State& x,const State& y,Key k){
 V c{},r{};auto carrier=[&](int i,int j){int a=inner(i),b=inner(j);add(c,cnt(x.s[i]),b-a);add(c,cnt(y.s[j]),b-a);add(r,cnt(y.s[j]),a+b);add(r,cnt(x.s[i]),-a-b);};
 int i=k.i;switch(k.slot){
 case 0:carrier(i,G.nb[i][k.o]);break;
 case 2:carrier(i,i);break;
 case 3:carrier(i,i);carrier(G.nb[i][k.o],G.nb[i][k.o]);break;
 case 5:{int j=G.nb[i][k.o/4],t=G.nb[i][k.o%4];if(mat(x.s[i])){carrier(i,t);carrier(j,i);}else{carrier(t,i);carrier(i,j);}break;}
 default:break;
 }return {c,r};
}
struct Ledger{
 V X{},cross2{},reaction2{};I C=0,S=0,W=0,Q=0,K=0,birth=0,death=0,accepted=0;array<I,8> slot{};I tri_peak=0;
 void update(const State& x,const Scan& p,const Move& e,Key k,int drive){
   const Scan& a=e.after;auto d=sub(a.whole,p.whole);I dc=0,ds=0;V dx{};
   if(k.slot==3||k.slot==5)dc=(mat(x.s[k.i])&&!act(x.s[k.i]))?1:-1;
   if(k.slot==2)ds=act(x.s[k.i])?-1:1;
   if(k.slot==4)dx=sub(cnt(e.y.s[k.i]),cnt(x.s[k.i]));
   V dz{dx[0],dx[1]-dc,dx[2]+dc,dc+ds};assert(d==dz);
   int db=a.B-p.B;assert(k.slot==6?abs(db)==1:db==0);
   auto [de,dk]=local_delta(x,e.y);assert(de==a.E-p.E&&dk==a.K-p.K);
   I w=-20*dx[0]+(drive?24:6)*dx[1]+(drive?-12:6)*dx[2];
   auto [c,r]=regional(x,e.y,k);auto di=sub(a.inside,p.inside);
   for(int z=0;z<4;z++)assert(c[z]+r[z]==2*di[z]);
   add(X,dx);C+=dc;S+=ds;W+=w;Q+=de-w;K+=dk;birth+=db>0;death+=db<0;add(cross2,c);add(reaction2,r);++accepted;++slot[k.slot];tri_peak=max<I>(tri_peak,a.trivalent);
 }
 void verify(const Scan& init,const Scan& now)const{
   assert(init.ok&&now.ok);
   V d{X[0],X[1]-C,X[2]+C,C+S};assert(sub(now.whole,init.whole)==d);
   assert(now.E-init.E==W+Q&&now.K-init.K==K&&now.B-init.B==birth-death);
   V di=sub(now.inside,init.inside);for(int z=0;z<4;z++)assert(2*di[z]==cross2[z]+reaction2[z]);
 }
};
struct Observer {
 I port=0,pair=0,legal=0,birth=0,ticks=0;array<I,8> dport{},dlegal{};
 void step(const State& x,int m,I duration=1){
   auto r=scan(x,m);assert(r.ok);I channels=0;
   // Explicit enumeration of the two anchors and 9 true microchannels.
   for(int e=0;e<NB;e++)if(!x.b[e]){auto [i,j,d]=G.edge[e];if(!contact(x.s[i],x.s[j],d))continue;
      for(int u=0;u<9;u++){int p=u/3,q=u%3;if(p<cap(m,x.s[i])&&q<cap(m,x.s[j])&&!(r.used[i]&(1<<p))&&!(r.used[j]&(1<<q)))channels+=2;}}
   assert(channels==2*r.legal);port+=duration*r.port;pair+=duration*r.pair;legal+=duration*r.legal;ticks+=duration;
 }
 void accepted(const Scan& a,const Scan& b,int slot){if(slot==6&&b.B>a.B)++birth;if(slot==2||slot==3||slot==5){dport[slot]+=b.port-a.port;dlegal[slot]+=b.legal-a.legal;}}
};
} // namespace
