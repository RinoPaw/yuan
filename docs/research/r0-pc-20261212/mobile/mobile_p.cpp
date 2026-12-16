#include "mobile_v2.hpp"
#include <sstream>
#include <map>
#include <utility>
u64 bit(int j){return 1ULL<<j;}
int pop(u64 m){return __builtin_popcountll(m);}
double chance(int k){return .25*(1+k)*exp(min(0.,(12*k-8)*.05));}
struct Motif{int i,t,c,f,dt,dc,s1,s2;};
vector<Motif> identify(World &w){
 vector<Motif> res;
 for(int i=9;i<55;i++)if(depth(i)>0&&act(w.g[i])){
  for(int d=0;d<4;d++){
   int t=nb[i][d];
   if(!depth(t)||!pas(w.g[t])||!con(w.g[i],w.g[t],d))continue;
   int f=-1,n=0;
   for(int j:nb[t])if(w.g[j]==9){f=j;n++;}
   if(n!=1)continue;
   for(int e=0;e<4;e++){
    int c=nb[i][e];if(c==t||depth(c)!=depth(t)||!pas(w.g[c])||!con(w.g[i],w.g[c],e)||w.ready(c))continue;
    res.push_back({i,t,c,f,d,e,w.support(t),w.support(c)});
   }
  }
 }
 return res;
}
int deg(World &a,int i){int k=0;for(int d=0;d<4;d++){int j=nb[i][d];k+=j>=0&&con(a.g[i],a.g[j],d);}return k;}

struct Outcome{
 int pos,back=0,active=0,first=0,firstNeed=0,n=0,need=0,self=0,gone=0,beyond=0,fresh=0;
 void record(World &a,int v,int id,int base){
  if(a.leaving==id){pos=-1;gone=v;}
  if(pos<0)return;
  if(a.from==pos)pos=a.dest;
  assert(a.ids[pos]==id);
  if(!back&&a.changed>=0&&deg(a,pos))back=v;
  if(!active&&act(a.g[pos]))active=v;
  int j=a.newsite;
  if(j<0)return;
  if(j==pos)self++;
  u64 supp=a.neighbors(j);
  if(supp&bit(pos)){
    n++;if(!first)first=v;
    int k=pop(supp);assert(k>0&&abs(chance(k)-a.accept)<1e-12);
    if(a.uniform>=chance(k-1)){
      need++;if(!firstNeed)firstNeed=v;
      fresh+=a.ids[j]>base;
    }
  }
 }
};
bool sameother(World &a,World &b,int pa,int pb){
 if(pa!=pb)return false;
 for(int j=0;j<64;j++)if(a.g[j]!=b.g[j]&&!(j==pa&&mat(a.g[j])&&mat(b.g[j])&&act(a.g[j])==act(b.g[j])))return false;
 return true;
}
void branch(World &w,int frame,int rep,int site,ofstream &o){
 assert(deg(w,site)==0&&pas(w.g[site]));verify(w);
 for(int k=0;k<8;k++){
   u64 z=(u64(w.seed)<<32)|(u64(w.arm)<<28)|(u64(frame)<<12)|(u64(rep)<<8)|128|k;
   World a[4];Outcome e[4]{};int same[4]={},firstEq[4]={};
   for(int d=0;d<4;d++){
    forkState(a[d],w,z);a[d].g[site]=1+(w.g[site]-1+d)%4;e[d].pos=site;
    assert(deg(a[d],site)==0);verify(a[d]);
   }
   for(int v=1;v<=8192;v++){
    for(int d=0;d<4;d++){
     auto &b=a[d];auto &s=e[d];b.step(burn+v);s.record(b,v,w.ids[site],w.serial);
     if(d>0&&!s.beyond&&!firstEq[d]){
       if(!sameother(a[0],b,e[0].pos,s.pos))s.beyond=v;
       else if(s.pos<0||a[0].g[s.pos]==b.g[s.pos])firstEq[d]=v;
     }
     if(v==2048||v==8192){
       verify(b);assert(a[0].rng==b.rng&&w.F+b.addF-b.lostF-b.F==b.fwd-b.rev);
       bool equalNow=equal(a[0].g,a[0].g+64,b.g);
       if(firstEq[d])assert(equalNow);
       if(v==2048)same[d]=equalNow;
       if(v==8192){
         o<<w.seed<<','<<w.arm<<','<<frame<<','<<rep<<','<<k<<','<<z<<','<<d<<','<<site<<','<<depth(site)<<','<<s.back<<','<<s.active<<','<<s.first<<','<<s.firstNeed<<','<<s.n<<','<<s.need<<','<<s.self<<','<<s.gone<<','<<s.fresh<<','<<s.beyond<<','<<firstEq[d]<<','<<same[d]<<','<<equalNow<<','<<b.fwd<<','<<b.rev<<','<<w.E<<','<<b.E<<','<<b.work-w.work<<','<<b.heat-w.heat<<','<<w.F<<','<<b.F<<','<<b.addF<<','<<b.lostF<<','<<b.h<<','<<b.rng<<'\n';
       }
     }
    }
   }
 }
}
void trial(World &w,Motif m,int frame,int rep,ofstream &data,ofstream &snap){
 u64 z=(u64(w.seed)<<32)|(u64(w.arm)<<28)|(u64(frame)<<8)|rep;
 World a;forkState(a,w,z);int e=a.local(m.i);
 a.g[m.i]=5+m.dt;
 int dx=a.local(m.i)-e;
 a.E+=dx;a.work+=dx;verify(a);
 u64 tag=0;int meet=0,handover=0,selected=-1,at=0,ok=0;
 for(int u=1;u<=65536;u++){
   a.step(burn+u);
   if(!meet){
     if(u>2048)break;
     if(a.ids[m.i]==w.ids[m.i]&&a.ids[m.t]==w.ids[m.t]&&con(a.g[m.i],a.g[m.t],m.dt)){
      meet=u;tag=bit(m.i)|bit(m.t);
     }
     continue;
   }
   if(a.bi>=0)tag&=~bit(a.bi);
   if(a.from>=0&&(tag&bit(a.from)))tag^=bit(a.from)|bit(a.dest);
   if(!tag)break;
   if(a.newsite>=0&&!(tag&bit(a.newsite))){
    u64 send=a.neighbors(a.newsite);
    if((send&tag)&&a.uniform>=chance(pop(send)-1)){tag|=bit(a.newsite);handover++;}
   }
   if(handover&&(a.off>=0||a.changed>=0)){
    for(u64 b=tag;b;b&=b-1){
     int i=__builtin_ctzll(b);
     if(a.ids[i]==w.ids[m.i]||a.ids[i]==w.ids[m.t]||!pas(a.g[i])||deg(a,i))continue;
     selected=i;at=u;ok=1;
     for(int d=0;d<4;d++){
       int j=nb[i][d];if(j>=0&&mat(a.g[j])&&(a.g[j]-1)%4!=(d+2)%4)ok=0;
     }
     break;
    }
    if(selected>=0)break;
   }
 }
 verify(a);
 snap<<w.seed<<','<<w.arm<<','<<frame<<','<<rep<<','<<z<<','<<m.i<<','<<m.t<<','<<m.c<<','<<m.f<<','<<m.dt<<','<<w.serial<<','<<meet<<','<<handover<<','<<at<<','<<selected<<','<<ok<<','<<dx<<','<<w.E<<','<<a.E<<','<<a.F<<','<<a.serial<<','<<w.h<<','<<a.h<<',';
 for(int x:w.g){snap<<"0123456789a"[x];}snap<<',';
 for(int x:w.ids){snap<<x<<' ';}snap<<',';
 for(int x:a.g){snap<<"0123456789a"[x];}snap<<',';
 for(int x:a.ids){snap<<x<<' ';}snap<<'\n';
 if(ok)branch(a,frame,rep,selected,data);
}
void mainworld(int seed,int ar,string p){
 World w;setup(w,seed,ar);int chosen=0;
 string id=to_string(seed)+"_"+to_string(ar)+".csv";
 ofstream o(p+"p_data_"+id),s(p+"p_orig_"+id);
 assert(o.good()&&s.good());
 o<<"seed,bath,frame,rep,k,z,d,site,layer,back,active,first,firstNeed,n,need,self,gone,fresh,beyond,equalFirst,same2048,same8192,fwd,rev,E0,E,bathwork,heat,F0,F1,addF,lostF,hash,rng\n";
 s<<"seed,bath,frame,rep,z,i,t,c,f,dt,oldSerial,meet,carriers,at,site,ok,dx,oldE,E,F,serial,oldHash,hash,oldState,oldIds,state,ids\n";
 for(int tick=1;tick<=burn+4194304;tick++){
   w.step(tick);if(tick<=burn||(tick-burn)%4096)continue;
   int h=(tick-burn)/4096;vector<Motif> list;
   for(auto m:identify(w))if(depth(m.f)&&m.s1==m.s2)list.push_back(m);
   if(list.empty())continue;
   verify(w);chosen++;
   auto m=list[(seed+h)%list.size()];
   for(int rep=0;rep<4;rep++)trial(w,m,h,rep,o,s);
 }
 o.close();s.close();assert(o.good()&&s.good());
 World a;setup(a,seed,ar);
 for(int tick=1;tick<=burn+4194304;tick++)a.step(tick);
 verify(a);verify(w);assert(a.rng==w.rng&&a.h==w.h&&equal(a.g,a.g+S,w.g)&&equal(a.ids,a.ids+S,w.ids));
 ofstream f(p+"p_ledger_"+id);
 f<<"seed,bath,origins,hash,rng\n"<<seed<<','<<ar<<','<<chosen<<','<<a.h<<','<<a.rng<<'\n';f.close();assert(f.good());
}
int main(int argc,char**argv){
 assert(argc==2);grid();string p=argv[1];
 #pragma omp parallel for schedule(dynamic,1) num_threads(22)
 for(int k=0;k<64;k++)mainworld(12644001+k/2,k%2?3:1,p);
 cout<<"P complete"<<endl;
}

