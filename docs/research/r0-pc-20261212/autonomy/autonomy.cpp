#include <array>
#include <vector>
#include <fstream>
#include <iostream>
#include <cmath>
#include <cassert>
#include <string>
#include <set>
#include <cstdint>
#include <algorithm>
#include <iomanip>
#include <omp.h>
using namespace std;
using u64=uint64_t;
constexpr int L=8,S=L*L, burn=400000, endt=1600000;
int nb[S][4],degree_[S];
bool mat(int x){return 1<=x && x<=8;}
bool act(int x){return 5<=x && x<=8;}
bool pas(int x){return 1<=x && x<=4;}
bool con(int x,int y,int d){return mat(x)&&mat(y)&&(x-1)%4!=d&&(y-1)%4!=(d+2)%4;}
int site(int x){return 12*act(x)-4*(x==10);}
int pairE(int x,int y,int d){
 return -3*(mat(x)&&mat(y))-con(x,y,d)*(13+12*(act(x)&&act(y)))-2*((mat(x)&&y>=9)||(mat(y)&&x>=9));
}
struct Spell{
 int id=0,start=0,n=0,up[4]={},deg=0,now=0,opp=0,done=0,back=0,contact=0;
 bool old(int k)const{for(int j=0;j<n;j++)if(up[j]==k)return true;return false;}
};
struct World{
 int g[S]={},ids[S]={},serial=0,seed,arm;
 u64 rng,h=0;
 bool drive,context,observe,trace;
 int E=0,M=0,R=0,A=0,F=0,W=0,work=0,heat=0,live=0,fwd=0,rev=0,nt=0,fin=0;
 int starts=0,closes=0; long long nAA=0,msamp=0,samp=0;
 double maxerr=0;
 Spell rec[S]; ofstream o,log;
 u64 rand64(){
   u64 z=(rng+=0x9e3779b97f4a7c15ULL);
   z=(z^(z>>30))*0xbf58476d1ce4e5b9ULL;z=(z^(z>>27))*0x94d049bb133111ebULL;return z^(z>>31);
 }
 int local(int i){
   int e=site(g[i]);for(int d=0;d<4;d++){int j=nb[i][d];if(j>=0)e+=pairE(g[i],g[j],d);}return e;
 }
 int energy(int i,int j,int d){return local(i)+(j<0?0:local(j)-pairE(g[i],g[j],d));}
 int support(int i,Spell* s=nullptr){
  int k=0;
  for(int d=0;d<4;d++){
    int j=nb[i][d];if(j>=0&&act(g[j])&&con(g[i],g[j],d)){
      assert(k<3); if(s)s->up[k]=ids[j]; k++;
    }
  }return k;
 }
 void inspect(int t){
   if(!live)return;
   for(int i=0;i<S;i++)if(rec[i].id){
     auto &b=rec[i];assert(act(g[i])&&ids[i]==b.id);
     if(b.opp)continue;
     int now=0;
     for(int d=0;d<4;d++){
       int j=nb[i][d];if(j<0||!pas(g[j])||!con(g[i],g[j],d)||b.old(ids[j]))continue;
       if(!b.contact)b.contact=t;
       for(int l:nb[j])if(l>=0&&g[l]==9){now++;break;}
     }
     if(now)b.opp=t;
     if(b.start==t){b.now=now;assert(now<=min(3-b.n,b.deg-1-b.n));}
   }
 }
 void close(int i,int t,int c){
   auto &b=rec[i];if(!b.id)return;
   assert(b.id==ids[i]&&t>b.start&&(!b.done||(b.opp&&b.opp<b.done))&&(!b.opp||b.contact));
   o<<seed<<','<<arm<<','<<b.start<<','<<i<<','<<b.id<<','<<b.n<<','<<b.deg<<','<<b.now<<','<<b.contact<<','<<b.opp<<','<<b.done<<','<<b.back<<','<<t<<','<<c<<'\n';
   b=Spell{}; --live;++closes;
 }
 void audit(bool sample){
   int a=0,m=0,f=0,w=0,e=0,aa=0;set<int> seen;
   int checking=0;
   for(int i=0;i<S;i++){
     assert(mat(g[i])==(ids[i]!=0));if(ids[i])assert(seen.insert(ids[i]).second);
     if(rec[i].id){assert(act(g[i])&&rec[i].id==ids[i]);checking++;}
     a+=act(g[i]);m+=mat(g[i]);f+=g[i]==9;w+=g[i]==10;e+=site(g[i]);
     for(int d=0;d<4;d++)if(nb[i][d]>i){
       int j=nb[i][d];e+=pairE(g[i],g[j],d);aa+=con(g[i],g[j],d)&&act(g[i])&&act(g[j]);
     }
   }
   assert(a==A&&m==M&&f==F&&w==W&&f+w==R&&e==E&&E==work+heat&&checking==live&&starts-closes==live);
   if(sample){samp++;msamp+=m;nAA+=aa;}
 }
 int newsite=-1,lost=0,leaving=0,activated=-1,from=-1,dest=-1,off=-1;
 bool sealed=false;
 u64 broad=0,narrow=0;
 static u64 bit(int i){return 1ULL<<i;}
 bool linked(int i,int j,int d){return j>=0 && con(g[i],g[j],d);}
 bool ready(int i){
    if(!pas(g[i]))return false;
    for(int v:nb[i])if(v>=0&&g[v]==9)return true;
    return false;
 }
 int avail(int i){
   int n=0;
   for(int d=0;d<4;d++){
     int j=nb[i][d]; if(linked(i,j,d)&&ready(j))n++;
   }return n;
 }
 u64 activeSet(){
    u64 s=0;for(int i=0;i<S;i++)if(act(g[i]))s|=bit(i);return s;
 }
 u64 neighbors(int i){
   u64 s=0;
   for(int d=0;d<4;d++){
     int j=nb[i][d];if(linked(i,j,d)&&act(g[j]))s|=bit(j);
   }return s;
 }
 void step(int t){
  newsite=activated=from=dest=off=-1;lost=leaving=0;
  u64 z=rand64(); int i=z&63,slot=(z>>6)&7,d=(z>>9)&3;
  u64 y=rand64();while(y<2)y=rand64();int pick=y%7;
  double u=(rand64()>>11)*0x1.0p-53;
  int c=min(slot,3);if(slot==7)c=4;
  int j=c==0||c==3?nb[i][d]:-1,x=g[i],v=j>=0?g[j]:0,X=x,V=v;
  int w=0,n=0;double factor=1;
  if(!c){if(!x||j<0||v)return;X=0;V=x;}
  if(c==1){if(!mat(x))return;X=(act(x)?5:1)+d;if(X==x)return;}
  if(c==2){if(!mat(x))return;X=act(x)?x-4:x+4;}
  if(c==3){
   if(pas(x)&&v==9){X=x+4;V=10;}
   else if(act(x)&&v==10){X=x-4;V=9;}else return;
   n=support(i);factor=context?(1+n)*.25:.4356431882075831;
  }
  if(c==4){
   if(sealed||degree_[i]==4||act(x))return;
   constexpr int choices[7]={0,1,2,3,4,9,10};
   X=choices[pick];if((x==0)==(X==0))return;
   int b=x?x:X;
   w=(x?-1:1)*(mat(b)?-20:b==9?(drive?24:6):(drive?-12:6));
  }
  int old=energy(i,j,d);g[i]=X;if(j>=0)g[j]=V;
  int de=energy(i,j,d)-old;
  double dw=(de-w)*.05,q=factor*exp(min(0.,-dw));
  if(c==3)assert(n==support(i));
  double err=abs(std::log(q/(factor*exp(min(0.,dw))))+dw);maxerr=max(maxerr,err);
  if(u>=q){g[i]=x;if(j>=0)g[j]=v;return;}
  if(c==4){
   M+=mat(X)-mat(x);R+=(X>=9)-(x>=9);F+=(X==9)-(x==9);W+=(X==10)-(x==10);
   leaving=ids[i];ids[i]=mat(X)?++serial:0;
  }else if(c==0){
   from=i;dest=j;
   if(broad&bit(i))broad^=bit(i)|bit(j);
   if(narrow&bit(i))narrow^=bit(i)|bit(j);
   swap(ids[i],ids[j]);swap(rec[i],rec[j]);}
  else if(c==2||c==3){
   bool up=act(X); A+=up?1:-1;
   if(!up){lost=ids[i];off=i;broad&=~bit(i);narrow&=~bit(i);}
   else {
     activated=i;
     if(broad){
       u64 p=neighbors(i);
       if(p&broad)broad|=bit(i);
       if(c==3&&(p&narrow))narrow|=bit(i);
     }
   }
   if(up&&c==3)newsite=i;
   if(!up&&observe)close(i,t,c);
   if(c==3){
     F+=up?-1:1;W+=up?1:-1;
     bool count=t>burn&&t<=endt;
     if(count){if(up)fwd++;else rev++;}
     if(up&&observe&&t>burn){
       // Only the target and its resource have changed. The eligible supporters are unchanged.
       for(int k=0;k<4;k++){
         int a=nb[i][k];if(a<0||!rec[a].id||!con(g[i],g[a],k))continue;
         Spell &b=rec[a];
         if(b.old(ids[i])){if(!b.back)b.back=t;}
         else if(!b.done){assert(b.opp&&b.opp<t);b.done=t;}
       }
       if(count){
         auto &b=rec[i];assert(!b.id);
         b.id=ids[i];b.start=t;b.deg=degree_[i];b.n=support(i,&b);assert(b.n==n);
         starts++;live++;
       }
     }
   }
  }
  E+=de;work+=w;heat+=de-w;
  if(observe)inspect(t);
  if(trace)log<<t<<','<<c<<','<<i<<','<<j<<','<<X<<','<<V<<'\n';
  h=h*1000003u+((u64)t<<24)+(i<<18)+((j+1)<<10)+(X<<5)+V;
 }
 string run(int sd,int ar,string prefix,bool obs,bool tr,bool test){
   seed=sd;arm=ar;rng=sd;context=arm%2;drive=arm<2;observe=obs;trace=tr;
   string name=prefix+to_string(seed)+"_"+to_string(arm)+".csv";
   if(observe){o.open(name);assert(o.good());o<<"seed,arm,start,exit_site,id,n,degree,immediate_targets,first_contact,first_chance,first_next,first_return,stop,off_channel\n";}
   if(trace){log.open(prefix+"trace.csv");assert(log.good());log<<"tick,channel,i,j,new_i,new_j\n";}
   int t=0;
   for(t=1;t<=endt+400000;t++){
    step(t);if(t%8000==0)audit(t>burn&&t<=endt);
    if(t==endt){nt=E;fin=serial;}
    if(t>=endt&&(test||!live))break;
   }
   audit(false);assert(maxerr<1e-12);
   if(!test)assert(live==0&&starts==closes&&closes==fwd);
   if(observe){o.close();assert(o.good());}
   if(trace){log.close();assert(log.good());}
   return to_string(seed)+","+to_string(arm)+","+to_string(t)+","+to_string(fwd)+","+to_string(rev)+","+to_string(msamp)+","+to_string(nAA)+","+to_string(samp)+","+to_string(nt)+","+to_string(fin)+","+to_string(E)+","+to_string(work)+","+to_string(heat)+","+to_string(h)+","+to_string(rng);
 }
};
void setup(World &a,int sd,int arm){
 a.seed=sd;a.arm=arm;a.rng=sd;a.drive=arm==1;a.context=true;a.observe=a.trace=false;
}
void forkState(World &w,World &src,u64 z){
 setup(w,src.seed,src.arm);w.rng=z;
 copy(src.g,src.g+S,w.g);copy(src.ids,src.ids+S,w.ids);
 w.serial=src.serial;w.E=src.E;w.M=src.M;w.R=src.R;w.A=src.A;w.F=src.F;w.W=src.W;
 w.work=src.work;w.heat=src.heat;
}
bool central(int i){return i/8>=2&&i/8<6&&i%8>=2&&i%8<6;}
bool nearSite(int i,int j){return abs(i/8-j/8)+abs(i%8-j%8)<=2;}
void verify(World &w){
 w.audit(false);assert(!(w.broad&~w.activeSet()) && !(w.narrow&~w.broad));assert(w.maxerr<1e-12);
}
void original(World &src){
 World a;setup(a,src.seed,src.arm);
 for(int t=1;t<=endt;t++)a.step(t);
 verify(a);verify(src);
 assert(a.rng==src.rng&&a.h==src.h&&a.fwd==src.fwd&&a.rev==src.rev&&equal(a.g,a.g+S,src.g)&&equal(a.ids,a.ids+S,src.ids));
}
void wound(World &w,int kind){
 int e=w.E;
 for(int i=0;i<S;i++)if(act(w.g[i])&&(kind>=2||(kind==1&&central(i)))){
   int before=w.local(i);w.g[i]-=4;w.A--;w.E+=w.local(i)-before;
 }
 w.work+=w.E-e;w.sealed=kind==3;w.narrow=w.broad=w.activeSet();verify(w);
}
void snap(World &w,World &src,int t,int kind,int u,int ex,int extinct,int thin,int originalGone,ofstream &o){
 verify(w);
 int ca=0,cmark=0,fresh=0,nmark=0,nout=0,aa=0,ops=0,opMark=0;
 for(int i=0;i<S;i++){
   fresh+=w.ids[i]>src.serial;
   if(!act(w.g[i]))continue;
   int q=w.avail(i);ops+=q;aa+=w.support(i);
   bool b=w.broad&World::bit(i);
   ca+=central(i);cmark+=b&&central(i);nmark+=b&&w.ids[i]>src.serial;
   nout+=w.ids[i]>src.serial;opMark+=b*q;
 }
 assert(aa%2==0);
 if(w.sealed)assert(!fresh&&w.R==src.R&&w.M==src.M&&w.work==src.work+ex);
 o<<src.seed<<','<<src.arm<<','<<t<<','<<kind<<','<<u<<','<<src.A<<','<<src.M<<','<<w.A<<','<<w.M<<','<<w.F<<','<<w.W<<','<<ca<<','<<aa/2<<','<<ops<<','<<opMark<<','<<__builtin_popcountll(w.broad)<<','<<__builtin_popcountll(w.narrow)<<','<<cmark<<','<<fresh<<','<<nout<<','<<nmark<<','<<extinct<<','<<thin<<','<<originalGone<<','<<w.fwd<<','<<w.rev<<','<<ex<<','<<w.E<<','<<w.work-src.work-ex<<','<<w.heat-src.heat<<','<<src.E<<','<<w.h<<'\n';
}
void collective(int sd,int arm,string prefix){
 World src;setup(src,sd,arm);
 ofstream o(prefix+"A_"+to_string(sd)+"_"+to_string(arm)+".csv");assert(o.good());
 o<<"seed,arm,t,kind,u,A0,M0,A,M,F,W,central,AA,opps,tag_opps,tagged,fuel_tag,central_tag,newM,newA,new_tagged,extinct,fuel_extinct,original_spells_gone,fwd,rev,external,E,bath,heat,E0,hash\n";
 for(int t=1;t<=endt;t++){
   src.step(t);
   if(t<burn||t>=endt||(t-burn)%50000)continue;
   verify(src);
   u64 z=(u64(sd)<<34)|(u64(arm)<<30)|(u64(t)<<6)|57,rngEnd=0;
   for(int k=0;k<4;k++){
    World w;forkState(w,src,z);wound(w,k);
    int ex=w.E-src.E;int ext=w.A?-1:0,thin=ext,old=ext;
    u64 start=w.broad;
    snap(w,src,t,k,0,ex,ext,thin,old,o);
    for(int u=1;u<=65536;u++){
      w.step(burn+u);
      if(start){
        if(w.from>=0&&(start&World::bit(w.from)))start^=World::bit(w.from)|World::bit(w.dest);
        if(w.off>=0)start&=~World::bit(w.off);
        if(!start)old=u;
        assert(!(start&~w.broad));
      }
      if(!w.broad&&ext<0)ext=u;
      if(!w.narrow&&thin<0)thin=u;
      if(ext>=0)assert(!w.broad);
      if(u==512||u==2048||u==8192||u==32768||u==65536)snap(w,src,t,k,u,ex,ext,thin,old,o);
    }
    if(!k)rngEnd=w.rng;else assert(w.rng==rngEnd);
   }
 }
 original(src);o.close();assert(o.good());
}
struct Choice{
 int ready=-1,dry=-1,up=0;
 bool check(World &w,int i){
   if(degree_[i]!=4)return false;
   Spell s;int n=w.support(i,&s);
   if(n!=1)return false;
   up=s.up[0];int total=0;
   for(int d=0;d<4;d++){
     int j=nb[i][d],x=w.g[j];
     if(!pas(x)||(x-1)%4==(d+2)%4)continue;
     total++;if(w.ready(j))ready=d;else dry=d;
   }
   int old=w.g[i]-5;
   return total==2&&ready>=0&&dry>=0&&(old==ready||old==dry);
 }
};
struct Score{
  int dead=0,gone=0,direct=0,op=0,exact=0,done=0,fresh=0,after=0,tag=0,late=0,tail=0,count=0,child=0;
  int left=0;
  u64 candidates=0;
  void track(World &w,int b,int a,int center,int threshold,int u){
    if(w.lost==b&&!dead)dead=u;
    if(w.leaving==b){assert(dead);gone=u;}
    if(w.from>=0&&candidates&World::bit(w.from))candidates^=World::bit(w.from)|World::bit(w.dest);
    if(w.off>=0)candidates&=~World::bit(w.off);
    if(!w.broad&&!left)left=u;
    int i=w.newsite;if(i<0)return;
    u64 links=w.neighbors(i);
    if(!links)return;
    if(!dead&&w.ids[i]!=a&&!direct){
       for(int j:nb[i])if(j>=0&&w.ids[j]==b&&(links&World::bit(j)))direct=u;
    }
    if(links&candidates)done=1;
    if(!nearSite(center,i)||w.ids[i]==a||w.ids[i]==b||!w.avail(i))return;
    if(u>8192)late=1;
    if(!dead)return;
    count++;op=1;
    candidates|=World::bit(i);
    Choice alt;
    if(alt.check(w,i)&&w.g[i]-5==alt.dry)exact=1;
    if(w.broad&World::bit(i))tag=1;
    if(w.ids[i]>threshold)fresh=1;
    if(gone)after=1;
    if(w.narrow&World::bit(i))child=1;
  }
  void dump(ofstream &o,World &w){
    assert(!done||op);assert(!exact||op);assert(!child||tag);assert(!after||gone);assert(!gone||dead);
    o<<','<<direct<<','<<dead<<','<<gone<<','<<op<<','<<exact<<','<<done<<','<<fresh<<','<<after<<','<<tag<<','<<child<<','<<late<<','<<count<<','<<left<<','<<w.fwd<<','<<w.rev<<','<<w.h<<','<<w.E<<','<<w.work<<','<<w.heat;
  }
};
void localStudy(int sd,int arm,string prefix){
 World src;setup(src,sd,arm);
 ofstream o(prefix+"B_"+to_string(sd)+"_"+to_string(arm)+".csv");assert(o.good());
 o<<"seed,arm,t,i,B,A,wasOpen,rep,rng,side,direct,off,exit,op,exact,done,fresh,after_exit,tagged,fuel_tag,late,op_count,extinct,fwd,rev,hash,E,work,heat\n";
 int n0=0,n1=0;
 for(int t=1;t<=endt;t++){
   src.step(t);if(t<=burn||src.newsite<0)continue;
   int i=src.newsite;
   n0+=src.support(i)>0;
   Choice ch;
   if(!ch.check(src,i))continue;
   n1++;verify(src);
   for(int rep=0;rep<16;rep++){
     u64 z=(u64(sd)<<34)|(u64(arm)<<30)|(u64(t)<<6)|rep,rngEnd=0;
     for(int side=0;side<2;side++){
       World w;forkState(w,src,z);
       w.g[i]=5+(side?ch.dry:ch.ready);
       w.narrow=w.broad=World::bit(i);verify(w);
       Choice chk;assert(chk.check(w,i)&&chk.up==ch.up&&w.avail(i)==side);
       assert(w.local(i)==src.local(i)&&w.E==src.E);
       Score score;
       for(int u=1;u<=32768;u++){
         w.step(burn+u);score.track(w,src.ids[i],ch.up,i,src.serial,u);
       }
       verify(w);if(!side)rngEnd=w.rng;else assert(w.rng==rngEnd);
       o<<sd<<','<<arm<<','<<t<<','<<i<<','<<src.ids[i]<<','<<ch.up<<','<<(src.g[i]==5+ch.dry)<<','<<rep<<','<<z<<','<<side;
       score.dump(o,w);o<<'\n';
     }
   }
 }
 original(src);o.close();assert(o.good());
 ofstream f(prefix+"counts_"+to_string(sd)+"_"+to_string(arm)+".csv");
 f<<"seed,arm,forward,supported,eligible,hash\n"<<sd<<','<<arm<<','<<src.fwd<<','<<n0<<','<<n1<<','<<src.h<<'\n';f.close();assert(f.good());
}
int main(int argc,char**argv){
 assert(argc==3);string prefix=argv[1],mode=argv[2];assert(mode=="A"||mode=="B");
 int dirs[4]={1,-L,-1,L};
 for(int i=0;i<S;i++)for(int d=0;d<4;d++){
  int j=i+dirs[d];if(j<0||j>=S||(d==0&&i%L==7)||(d==2&&i%L==0))j=-1;
  nb[i][d]=j;degree_[i]+=j>=0;
 }
 #pragma omp parallel for schedule(dynamic,1) num_threads(22)
 for(int k=0;k<48;k++){
   if(mode=="A")collective(12621001+k/2,k%2?3:1,prefix);
   else localStudy(12622001+k/2,k%2?3:1,prefix);
 }
 cout<<mode<<" validated worlds 48"<<endl;
}
