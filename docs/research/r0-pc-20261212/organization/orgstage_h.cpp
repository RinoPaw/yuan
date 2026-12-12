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
 int ri=-1,bi=-1,newsite=-1,lost=0,leaving=0,activated=-1,from=-1,dest=-1,off=-1;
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
  ri=bi=newsite=activated=from=dest=off=-1;lost=leaving=0;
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
   bi=i;M+=mat(X)-mat(x);R+=(X>=9)-(x>=9);F+=(X==9)-(x==9);W+=(X==10)-(x==10);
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
     ri=j;F+=up?-1:1;W+=up?1:-1;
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
constexpr int K=19;
constexpr unsigned mask=(1u<<K)-1;
int layer(int i){return min({i/8,7-i/8,i%8,7-i%8});}


struct Particle {
 int loc=-1,donor=0;
};
int main(int argc,char**argv){
 assert(argc==2);string prefix=argv[1];
 int dirs[4]={1,-L,-1,L};
 for(int i=0;i<S;i++)for(int d=0;d<4;d++){
  int j=i+dirs[d];if(j<0||j>=S||(d==0&&i%L==7)||(d==2&&i%L==0))j=-1;
  nb[i][d]=j;degree_[i]+=j>=0;
 }
 World w;setup(w,12632006,1);
 for(int t=1;t<=burn+262144*5+65536;t++)w.step(t);
 verify(w);assert(w.h==4532166043097397706ULL);
 ofstream snap(prefix+"h_origin.csv");snap<<"state,ids,serial,E,hash\n";
 for(int h:w.g)snap<<"0123456789a"[h];
 snap<<',';for(int h:w.ids)snap<<h<<' ';
 snap<<','<<w.serial<<','<<w.E<<','<<w.h<<'\n';snap.close();assert(snap.good());
 int fs[4]={12,13,38,46},ws[3]={10,49,54};
 Particle units[S];
 for(int f:fs){assert(w.g[f]==9&&layer(f)==1);units[f].loc=f;}
 for(int j:ws){assert(w.g[j]==10&&layer(j)==1);units[j].loc=j;}
 #pragma omp parallel for schedule(dynamic,1) num_threads(22)
 for(int block=0;block<64;block++){
  ofstream o(prefix+"h_block_"+to_string(block)+".csv");
  o<<"k,z,f,s,u,first38,first46,id38,id46,opps,success,fwd,rev,seven,E,bathwork,heat,hash,rng\n";
  for(int k=64*block;k<64*block+64;k++){
   u64 z=(u64(12636001)<<32)+k,ref=0;
   for(int v=-1;v<12;v++){
    Particle part[S];copy(units,units+S,part);
    World a;forkState(a,w,z);
    int f=-1,s=-1,first[64]={},who[64]={},opps=0,success=0,net=0;
    if(v>=0){f=fs[v/3];s=ws[v%3];swap(a.g[f],a.g[s]);swap(part[f],part[s]);}
    verify(a);
    for(int u=1;u<=32768;u++){
     a.step(burn+u);
     if(a.from>=0)swap(part[a.from],part[a.dest]);
     if(a.bi>=0)part[a.bi]=Particle{};
     if(a.ri>=0){
       auto &p=part[a.ri];
       if(p.loc>=0){
         if(a.newsite>=0){
           net++;
           if(!first[p.loc]){first[p.loc]=u;who[p.loc]=a.ids[a.newsite];}
         }else net--;
       }else if(a.off>=0){
         int i=a.off;assert(p.donor==0);
         if(a.ids[i]>w.serial&&nearSite(i,46)){
           int pasn=0,actn=0;
           for(int j:nb[a.ri])if(j>=0){pasn+=pas(a.g[j]);actn+=act(a.g[j]);}
           if(pasn>=2&&!actn){p.donor=a.ids[i];opps++;}
         }
       }else if(p.donor){
         success+=a.ids[a.newsite]!=p.donor;p.donor=0;
       }
     }
     if(u==2048||u==8192||u==32768){
       verify(a);assert(success<=opps&&net>=-3&&net<=4);
       o<<k<<','<<z<<','<<f<<','<<s<<','<<u<<','<<first[38]<<','<<first[46]<<','<<who[38]<<','<<who[46]<<','<<opps<<','<<success<<','<<a.fwd<<','<<a.rev<<','<<net<<','<<a.E<<','<<a.work-w.work<<','<<a.heat-w.heat<<','<<a.h<<','<<a.rng<<'\n';
     }
    }
    if(v<0)ref=a.rng;else assert(ref==a.rng);
   }
  }
  o.close();assert(o.good());
 }
 cout<<"H passed, 4096 x 13"<<endl;
}
