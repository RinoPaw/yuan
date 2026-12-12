#include "../r0-pc-20261212/mobile/mobile_v2.hpp"
#include <sstream>
#include <tuple>
#include <cstdlib>
const int T=262144,H=4096;
int dist(int a,int b){return abs(a%8-b%8)+abs(a/8-b/8);}
double prob(int n){return .25*(1+n)*exp(min(0.,(12*n-8)*.05));}
int total(World& a){
 int E=0;
 for(int j=0;j<S;j++){
  E+=site(a.g[j]);for(int d=0;d<4;d++)if(nb[j][d]>j)E+=pairE(a.g[j],a.g[nb[j][d]],d);
 }
 return E;
}
bool equalState(World&a,World&b){
 return equal(a.g,a.g+S,b.g)&&equal(a.ids,a.ids+S,b.ids)&&a.serial==b.serial;
}
string gridStr(World&a){string t;for(int x:a.g)t+="0123456789a"[x];return t;}
string idStr(World&a){ostringstream o;for(int x:a.ids)o<<x<<' ';return o.str();}
void ledger(World&a,int f0){
 verify(a); assert(f0+a.addF-a.lostF-a.F==a.fwd-a.rev && total(a)==a.E);
}
int opp(World&a,int c){
 int n=0;for(int j=0;j<S;j++)if(dist(j,c)<=3&&pas(a.g[j])&&a.support(j))
  for(int v:nb[j])if(v>=0&&a.g[v]==9)n++;
 return n;
}
void layout(ostream&o,World&a,int c){
 int f=0,w=0,z=0;for(int i=0;i<S;i++)if(dist(i,c)<=3){f+=a.g[i]==9;w+=a.g[i]==10;z+=a.g[i]==0;}
 o<<','<<f<<','<<w<<','<<z<<','<<opp(a,c);
}
struct Pair{
 int x=-1,y=-1;
 void apply(World&a)const{if(x>=0)swap(a.g[x],a.g[y]);}
};
struct Options{
 vector<Pair> v[2]; Pair best;
 Options(World&a,int c){
  int k[S]={};for(int i=0;i<S;i++)for(int j:nb[i])k[i]+=j>=0&&mat(a.g[j]);
  int high=opp(a,c);
  for(int i=0;i<S;i++)if(!mat(a.g[i])&&dist(c,i)<=3)
   for(int j=i+1;j<S;j++)if(dist(c,j)<=3&&!mat(a.g[j])&&a.g[i]!=a.g[j]&&depth(i)==depth(j)){
    bool vacant=!a.g[i]||!a.g[j];if(vacant&&k[i]!=k[j])continue;
    Pair p{i,j};v[vacant].push_back(p);
    p.apply(a);assert(a.E==total(a));int n=opp(a,c);p.apply(a);
    if(n>high){high=n;best=p;}
   }
 }
 Pair draw(int l,World&r){
   auto n=v[l].size();u64 x=r.rand64();if(!n)return {};
   while(x<u64(0-n)%n)x=r.rand64();
   return v[l][x%n];
 }
};
struct Result{
 int n=0,m=0,net=0,in=0,out=0,first=0,at=0,all=0;
 u64 hash=0,rng=0;
 bool operator==(const Result&x)const{
  return tie(n,m,net,in,out,first,at,all,hash,rng)==tie(x.n,x.m,x.net,x.in,x.out,x.first,x.at,x.all,x.hash,x.rng);
 }
};
Result future(World&a,int c,int last){
 Result r;int f=a.F;r.at=opp(a,c);
 for(int v=1;v<=H;v++){
  a.step(burn+v);
  int i=a.newsite;
  if(i<0||dist(c,i)>3)continue;
  int k=a.support(i);if(k==0)continue;
  r.all++;
  if(a.ids[i]<=last)continue;
  bool newPartner=false;
  u64 bits=a.neighbors(i);
  while(bits){int j=__builtin_ctzll(bits);bits&=bits-1;newPartner|=a.ids[j]>last;}
  if(!newPartner)continue;
  assert(abs(prob(k)-a.accept)<1e-12);
  r.n++;if(!r.first)r.first=v;
  r.m+=a.uniform>=prob(k-1);
 }
 ledger(a,f);
 r.net=a.fwd-a.rev;r.in=a.addF;r.out=a.lostF;r.hash=a.h;r.rng=a.rng;return r;
}
void test(World&a,int c,int serial,u64 z,ostream&o){
 Options opts(a,c);
 o<<','<<opts.v[0].size()<<','<<opts.v[1].size()<<','<<opts.best.x<<','<<opts.best.y;
 for(int l=1;l<=4;l++){
  World rnd;rnd.rng=z+l+256;
  Pair moves[4]={{},opts.draw(0,rnd),opts.draw(1,rnd),opts.best};
  Result first;
  for(int t=0;t<4;t++){
   World w;forkState(w,a,z+l);Pair p=moves[t];p.apply(w);
   verify(w);assert(equal(a.ids,a.ids+S,w.ids));
   auto v=future(w,c,serial);
   if(t==0)first=v;
   assert(first.rng==v.rng);
   if(p.x<0)assert(first==v);
   if(t==3)assert(v.at>=first.at);
   o<<','<<p.x<<','<<p.y<<','<<v.at<<','<<v.n<<','<<v.m<<','<<v.first<<','<<v.all<<','<<v.net<<','<<v.in<<','<<v.out<<','<<v.hash<<','<<v.rng;
  }
  World s;forkState(s,a,z+l);
  for(int u=1;u<=3;u++){moves[u].apply(s);moves[u].apply(s);assert(equalState(a,s));}
  if(l==1){auto v=future(s,c,serial);assert(v==first);o<<','<<v.hash;}
 }
}
void trial(World&w,int win,int tick,int supp,ostream&o){
 int c=w.newsite,f=w.ri,uid=w.ids[c],sid=w.ids[supp];assert(uid!=sid&&w.support(c)==1&&act(w.g[c])&&w.g[f]==10);
 u64 z=u64(w.seed)<<32|u64(w.arm)<<28|u64(win)<<12;
 World a[2];
 int gone[2][2]={},f0[2]={};
 o<<w.seed<<','<<w.arm<<','<<win<<','<<tick<<','<<z<<','<<c<<','<<supp<<','<<f<<','<<w.serial<<','<<setprecision(17)<<w.uniform<<','<<gridStr(w)<<','<<idStr(w);
 for(int j=0;j<2;j++){
  auto &h=a[j];forkState(h,w,z);
  if(j==1){
   h.g[c]-=4;h.g[f]=9;h.F++;h.W--;h.A--;h.E=total(h);
   assert(h.E==w.E+4);
  }
  h.work=h.E;h.heat=0;f0[j]=h.F;verify(h);layout(o,h,c);
 }
 int same=0,physical=0;
 for(int v=1;v<=T;v++){
  for(int j=0;j<2;j++){
   World&h=a[j];h.step(burn+v);
   if(h.leaving==uid)gone[j][0]=v;
   if(h.leaving==sid)gone[j][1]=v;
   if(v==2048){ledger(h,f0[j]);layout(o,h,c);}
  }
  if(!physical&&v%128==0&&equal(a[0].g,a[0].g+S,a[1].g))physical=v;
  if(!same&&physical&&v%128==0&&equalState(a[0],a[1]))same=v;
 }
 assert(a[0].rng==a[1].rng);
 if(physical)assert(equal(a[0].g,a[0].g+S,a[1].g));
 if(same)assert(equalState(a[0],a[1]));
 o<<','<<physical<<','<<same;
 for(int j=0;j<2;j++){
  World&h=a[j];ledger(h,f0[j]);
  assert(bool(gone[j][0])==(find(h.ids,h.ids+S,uid)==h.ids+S));
  assert(bool(gone[j][1])==(find(h.ids,h.ids+S,sid)==h.ids+S));
  layout(o,h,c);
  o<<','<<gone[j][0]<<','<<gone[j][1]<<','<<h.fwd<<','<<h.rev<<','<<h.addF<<','<<h.lostF<<','<<h.F<<','<<h.E<<','<<h.work<<','<<h.heat<<','<<h.h<<','<<h.rng<<','<<gridStr(h)<<','<<idStr(h);
  if(gone[j][0]&&gone[j][1])test(h,c,w.serial,z,o);
  else for(int x=0;x<4+4*4*12+1;x++)o<<',';
 }
 o<<'\n';
}
string run(int seed,int arm,int windows){
 World w;setup(w,seed,arm);
 ostringstream o;
 for(int t=1;t<=burn;t++)w.step(t);
 for(int win=0;win<windows;win++){
  bool taken=false;
  for(int i=1;i<=32768;i++){
   int tick=burn+32768*win+i;w.step(tick);
   int c=w.newsite;
   if(taken||c<0||depth(c)<1||w.support(c)!=1||w.uniform<prob(0))continue;
   assert(w.uniform<.5);int j=__builtin_ctzll(w.neighbors(c));verify(w);
   trial(w,win,tick,j,o);taken=true;
  }
 }
 verify(w);
 return o.str();
}
int main(int argc,char**argv){
 assert(argc==4);grid();int seeds=stoi(argv[2]),windows=stoi(argv[3]);
 assert(seeds>0&&seeds<=64&&windows>0&&windows<=96);
 ofstream o(argv[1],ios::binary);assert(o.good());
 o<<"seed,bath,win,tick,z,c,supp,f,serial,u,post,ids";
 for(string time:{"0","2048"})for(string mode:{"K","D"})for(string n:{"F","W","Z","opp"})o<<','<<mode<<n<<time;
 o<<",physical,same";
 for(string m:{"K","D"}){
  for(string n:{"F","W","Z","opp","exit1","exit2","fwd","rev","add","lost","finalF","E","work","heat","hash","rng","final","ids","nF","nV","bestX","bestY"})o<<','<<m<<n;
  for(int l=1;l<=4;l++){
   for(string t:{"base","fw","vac","best"})for(string n:{"x","y","opp","n","need","first","all","net","in","out","hash","rng"})o<<','<<m<<l<<t<<n;
   if(l==1)o<<','<<m<<"sham";
  }
 }
 o<<'\n';vector<string> rows(2*seeds);
 #pragma omp parallel for schedule(dynamic,1) num_threads(22)
 for(int j=0;j<2*seeds;j++)rows[j]=run(12645001+j/2,j%2?3:1,windows);
 for(auto&line:rows)o<<line;
 o.close();assert(o.good());
}
