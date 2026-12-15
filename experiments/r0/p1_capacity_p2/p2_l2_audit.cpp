#include <array>
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <map>
#include <numeric>
#include <sstream>
#include <string>
#include <vector>
#include <chrono>
#include <functional>
using namespace std;
constexpr int L=2,N=4,NE=4;
constexpr double LN2=0.693147180559945309417232121458176568;
const int QW[7]={189,189,756,189,108,63,21};
const int D=8*N*84*9;
struct Edge{int i,j,d;};
vector<Edge> edges;
int eid[N][4];
vector<int> inc[N];
int nb(int i,int d){int x=i%L,y=i/L; static int dx[4]={1,0,-1,0},dy[4]={0,-1,0,1};x+=dx[d];y+=dy[d];if(x<0||x>=L||y<0||y>=L)return -1;return y*L+x;}
bool mat(int s){return s>=1&&s<=8;}
bool act(int s){return s>=5&&s<=8;}
bool contact(int a,int b,int d){return mat(a)&&mat(b)&&((a-1)%4)!=d&&((b-1)%4)!=((d+2)%4);}
int cap(int s,int model){if(model==0)return 2+(int)act(s);if(model==1)return 2;return 3;}
struct State{array<int,N> g{};array<int,NE> p{};};
struct Key{int a,i,o,u; bool operator==(const Key&x)const{return a==x.a&&i==x.i&&o==x.o&&u==x.u;}};
struct Proposal{bool ok=false;State target;Key rev{};int q=0;};
struct Thermo{int E=0,K=0,M=0,F=0,W=0;};
int encode(const array<int,N>&g){int z=0;for(int s:g)z=z*11+s;return z;}
array<int,N> decode(int n){array<int,N>g{};for(int i=N-1;i>=0;--i){g[i]=n%11;n/=11;}return g;}
array<int,N> occupancy(const State&s){array<int,N>o{};for(int e=0;e<NE;++e)if(s.p[e]>=0){auto ed=edges[e];int a=s.p[e]/3,b=s.p[e]%3;o[ed.i]|=1<<a;o[ed.j]|=1<<b;}return o;}
Thermo thermo(const array<int,N>&g){Thermo t;for(int s:g){if(mat(s))t.M++;if(s==9)t.F++;if(s==10)t.W++;if(act(s))t.E+=12;else if(s==10)t.E-=4;}
 for(auto ed:edges){int a=g[ed.i],b=g[ed.j];if(mat(a)&&mat(b)){bool c=contact(a,b,ed.d);t.E+=-3-(c?(13+12*(act(a)&&act(b))):0);if(c)t.K++;}else if((mat(a)&&(b==9||b==10))||((a==9||a==10)&&mat(b)))t.E-=2;}return t;}
Proposal propose(const State&s,const array<int,N>&occ,int model,Key k){Proposal r; r.target=s; auto &g=s.g;auto &p=s.p;auto &ng=r.target.g;auto &np=r.target.p;int a=k.a,i=k.i,o=k.o,u=k.u;if(i<0||i>=N)return r;
 if(a==0){int j=nb(i,o);if(j<0||g[i]==0||g[j]!=0)return r;if(mat(g[i])&&occ[i])return r;ng[j]=g[i];ng[i]=0;r.rev={0,j,(o+2)%4,0};}
 else if(a==1){int s0=g[i];if(!mat(s0))return r;int base=act(s0)?5:1,ns=base+o;if(ns==s0)return r;for(int e:inc[i])if(p[e]>=0){auto ed=edges[e];int other=ed.i==i?ed.j:ed.i;int d=ed.i==i?ed.d:(ed.d+2)%4;if(!contact(ns,g[other],d))return r;}ng[i]=ns;r.rev={1,i,s0-base,0};}
 else if(a==2){int s0=g[i];if(!mat(s0))return r;if(act(s0)&&model==0&&(occ[i]&(1<<2)))return r;ng[i]=act(s0)?s0-4:s0+4;r.rev={2,i,0,0};}
 else if(a==3){int j=nb(i,o);if(j<0)return r;int s0=g[i];if(s0>=1&&s0<=4&&g[j]==9){ng[i]=s0+4;ng[j]=10;}else if(s0>=5&&s0<=8&&g[j]==10){if(model==0&&(occ[i]&(1<<2)))return r;ng[i]=s0-4;ng[j]=9;}else return r;r.rev={3,i,o,0};}
 else if(a==4){int s0=g[i];if(s0==0&&o>=0&&o<6){ng[i]=o<4?o+1:(o==4?9:10);r.rev={4,i,6,0};}else if(o==6&&((s0>=1&&s0<=4)||s0==9||s0==10)){if(mat(s0)&&occ[i])return r;ng[i]=0;int ro=(s0>=1&&s0<=4)?s0-1:(s0==9?4:5);r.rev={4,i,ro,0};}else return r;}
 else if(a==5){if(o<0||o>=16)return r;int df=o/4,dv=o%4;if(df==dv)return r;int j=nb(i,df),h=nb(i,dv);if(j<0||h<0)return r;int s0=g[i];if(s0>=1&&s0<=4&&g[j]==9&&g[h]==0){if(occ[i])return r;ng[i]=10;ng[j]=0;ng[h]=s0+4;}else if(s0==10&&g[j]==0&&g[h]>=5&&g[h]<=8){if(occ[h])return r;ng[i]=g[h]-4;ng[j]=9;ng[h]=0;}else return r;r.rev={5,i,o,0};}
 else if(a==6){int d=o;if(d<0||d>=4||u<0||u>=9)return r;int e=eid[i][d];if(e<0)return r;auto ed=edges[e];if(!contact(g[ed.i],g[ed.j],ed.d))return r;int flip=(ed.i==i?0:1);int aa=u/3,bb=u%3,other=flip==0?ed.j:ed.i;if(p[e]<0){if(aa>=cap(g[i],model)||bb>=cap(g[other],model))return r;if(occ[i]&(1<<aa)||occ[other]&(1<<bb))return r;np[e]=flip==0?3*aa+bb:3*bb+aa;}else{int actual=flip==0?p[e]:3*(p[e]%3)+(p[e]/3);if(actual!=u)return r;np[e]=-1;}r.rev={6,i,d,u};}
 else return r;
 r.ok=true;r.q=QW[a];return r;}
vector<Key> candidates(const State&s){vector<Key>v;for(int i=0;i<N;++i){int st=s.g[i];if(st){for(int d=0;d<4;++d){int j=nb(i,d);if(j>=0&&s.g[j]==0)v.push_back({0,i,d,0});}}
 if(mat(st)){for(int o=0;o<4;++o)v.push_back({1,i,o,0});v.push_back({2,i,0,0});for(int d=0;d<4;++d)v.push_back({3,i,d,0});}
 if(st==0){for(int o=0;o<6;++o)v.push_back({4,i,o,0});}else if((st>=1&&st<=4)||st==9||st==10)v.push_back({4,i,6,0});
 for(int df=0;df<4;++df)for(int dv=0;dv<4;++dv)if(df!=dv)v.push_back({5,i,df*4+dv,0});}
 for(int e=0;e<NE;++e){auto ed=edges[e];if(contact(s.g[ed.i],s.g[ed.j],ed.d)){for(auto an:array<pair<int,int>,2>{{{ed.i,ed.d},{ed.j,(ed.d+2)%4}}})for(int u=0;u<9;++u)v.push_back({6,an.first,an.second,u});}}
 return v;}
struct Stats{string model;long long macro=0,micro=0,expected=0;array<long long,7> ev{};array<long long,2> ldb{};array<double,2> maxres{};array<long long,4> fails{};int maxq=0;array<int,N> maxg{};array<int,NE> maxp{};double secs=0;};
long long fall(int v,int d){long long z=1;for(int k=0;k<d;++k)z*=v-k;return z;}
void enumerate_local(int model,Stats&st){auto t0=chrono::steady_clock::now();
 for(int code=0;code<14641;++code){auto g=decode(code);State base;base.g=g;base.p.fill(-1);vector<int> elig;for(int e=0;e<NE;++e){auto ed=edges[e];if(contact(g[ed.i],g[ed.j],ed.d))elig.push_back(e);}int lim=1<<elig.size();
 for(int sub=0;sub<lim;++sub){State s=base;array<int,N>deg{};for(int h=0;h<(int)elig.size();++h)if(sub>>h&1){int e=elig[h];s.p[e]=0;deg[edges[e].i]++;deg[edges[e].j]++;}
 array<int,N>v{};bool feasible=true;for(int i=0;i<N;++i){v[i]=mat(g[i])?cap(g[i],model):0;if(deg[i]>v[i])feasible=false;}if(!feasible)continue;st.macro++;
 long long eg=1;for(int i=0;i<N;++i)eg*=fall(v[i],deg[i]);st.expected+=eg;
 vector<int> selected[N];for(int i=0;i<N;++i)for(int e:inc[i])if(s.p[e]>=0)selected[i].push_back(e);
 vector<vector<vector<int>>> opts(N);for(int i=0;i<N;++i){vector<int> cur;function<void(int)> rec=[&](int start){if((int)cur.size()==deg[i]){opts[i].push_back(cur);return;}for(int z=start;z<v[i];++z){cur.push_back(z);rec(z+1);cur.pop_back();}};rec(0);if(opts[i].empty()&&deg[i]==0)opts[i].push_back({});
 vector<vector<int>> perms;for(auto comb:opts[i]){sort(comb.begin(),comb.end());do{perms.push_back(comb);}while(next_permutation(comb.begin(),comb.end()));}opts[i].swap(perms);}
 array<int,N> pos{};function<void(int)> assign=[&](int node){if(node==N){st.micro++;State cur=s;
 for(int e=0;e<NE;++e)if(s.p[e]>=0){auto ed=edges[e];int ki=find(selected[ed.i].begin(),selected[ed.i].end(),e)-selected[ed.i].begin();int kj=find(selected[ed.j].begin(),selected[ed.j].end(),e)-selected[ed.j].begin();cur.p[e]=3*opts[ed.i][pos[ed.i]][ki]+opts[ed.j][pos[ed.j]][kj];}
 auto occ=occupancy(cur);int qsum=0;auto keys=candidates(cur);Thermo t0=thermo(g);
 for(auto key:keys){auto pr=propose(cur,occ,model,key);if(!pr.ok)continue;qsum+=pr.q;st.ev[key.a]++;auto occ2=occupancy(pr.target);auto back=propose(pr.target,occ2,model,pr.rev);if(!back.ok){st.fails[0]++;continue;}if(!(back.target.g==cur.g&&back.target.p==cur.p)||!(back.rev==key)||back.q!=pr.q){st.fails[1]++;continue;}
 Thermo t1=thermo(pr.target.g);int de=t1.E-t0.E,dk=t1.K-t0.K;
 for(int b=0;b<2;++b){int muF=b==0?6:24,muW=b==0?6:-12;int work=0;if(key.a==4)work=-20*(t1.M-t0.M)+muF*(t1.F-t0.F)+muW*(t1.W-t0.W);int workr=-work;double z=(de-work)/20.0+dk*LN2;double zr=(-de-workr)/20.0-dk*LN2;double rr=fabs(z+zr);st.maxres[b]=max(st.maxres[b],rr);st.ldb[b]++;if(rr>1e-12)st.fails[2]++;double aa=z<=0?1.0:exp(-z),ar=zr<=0?1.0:exp(-zr);double lr=log((double)pr.q*aa)-log((double)back.q*ar);if(fabs(lr+z)>1e-12)st.fails[3]++;}
 }
 if(qsum>st.maxq){st.maxq=qsum;st.maxg=g;st.maxp=cur.p;}
 return;}
 for(int k=0;k<(int)opts[node].size();++k){pos[node]=k;assign(node+1);}}
 ;assign(0);
 }
 }
 st.secs=chrono::duration<double>(chrono::steady_clock::now()-t0).count();}
struct Cycle{bool ok=false;int work=0;};
Cycle cycle_check(int model,int bath){State s;s.g.fill(0);s.p.fill(-1);array<Key,6> path{{{4,0,0,0},{4,1,4,0},{3,0,0,0},{2,0,0,0},{4,0,6,0},{4,1,6,0}}};int sum=0;for(auto k:path){auto occ=occupancy(s);auto p=propose(s,occ,model,k);if(!p.ok)return{};auto t0=thermo(s.g),t1=thermo(p.target.g);int w=0;if(k.a==4){int muF=bath==0?6:24,muW=bath==0?6:-12;w=-20*(t1.M-t0.M)+muF*(t1.F-t0.F)+muW*(t1.W-t0.W);}sum+=w;s=p.target;}Cycle c;c.work=sum;c.ok=all_of(s.g.begin(),s.g.end(),[](int x){return x==0;})&&all_of(s.p.begin(),s.p.end(),[](int x){return x<0;})&&sum==(bath==0?0:36);return c;}
int main(){for(int i=0;i<N;++i)for(int d=0;d<4;++d)eid[i][d]=-1;for(int i=0;i<N;++i)for(int d:{0,3}){int j=nb(i,d);if(j>=0){int e=edges.size();edges.push_back({i,j,d});eid[i][d]=e;eid[j][(d+2)%4]=e;inc[i].push_back(e);inc[j].push_back(e);}}
 vector<Stats> all;for(int model=0;model<3;++model){Stats st;st.model=model==0?"A":(model==1?"A2":"A3");enumerate_local(model,st);all.push_back(st);}
 cout<<setprecision(17)<<"{\n\"source\":\"independent C++17 enumerator\",\n\"grid\":\"L2 open 2x2\",\n\"D\":"<<D<<",\n\"models\":[\n";
 for(int z=0;z<3;++z){auto&s=all[z];if(z)cout<<",\n";cout<<"{\"model\":\""<<s.model<<"\",\"macro_states\":"<<s.macro<<",\"microstates\":"<<s.micro<<",\"sum_g_formula\":"<<s.expected<<",\"events_by_slot\":[";for(int i=0;i<7;++i){if(i)cout<<",";cout<<s.ev[i];}cout<<"],\"max_q\":"<<s.maxq<<",\"max_q_mass\":"<<(double)s.maxq/D<<",\"max_ldb_residual\":["<<s.maxres[0]<<","<<s.maxres[1]<<"],\"ldb_checks\":["<<s.ldb[0]<<","<<s.ldb[1]<<"],\"failures\":["<<s.fails[0]<<","<<s.fails[1]<<","<<s.fails[2]<<","<<s.fails[3]<<"],\"elapsed_seconds\":"<<s.secs<<",\"cycle_eq\":{\"pass\":"<<(cycle_check(z,0).ok?"true":"false")<<",\"work\":"<<cycle_check(z,0).work<<"},\"cycle_drive\":{\"pass\":"<<(cycle_check(z,1).ok?"true":"false")<<",\"work\":"<<cycle_check(z,1).work<<"}}";}
 cout<<"\n]}\n";
}
