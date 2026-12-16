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
 int id=0,start=0,n=0,up[3]={},deg=0,now=0,opp=0,done=0,back=0,contact=0;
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
 int newsite=-1,lost=0;
 void step(int t){
  newsite=-1;lost=0;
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
   if(degree_[i]==4||act(x))return;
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
   ids[i]=mat(X)?++serial:0;
  }else if(c==0){swap(ids[i],ids[j]);swap(rec[i],rec[j]);}
  else if(c==2||c==3){
   bool up=act(X); A+=up?1:-1;
   if(!up)lost=ids[i];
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
struct Endpoints{int b=0,a=0,c=0,first=0,second=0,open=1;
  set<int> barred;
  void monitor(World &w,int t){
    if(!open)return;
    int self=c?c:b;
    if(w.lost==self){open=0;return;}
    if(w.newsite<0)return;
    int i=w.newsite,y=w.ids[i];
    if(y==a||y==b||y==c||barred.count(y))return;
    Spell s;int n=w.support(i,&s);
    if(find(s.up,s.up+n,self)==s.up+n)return;
    if(c){second=t;open=0;}
    else{c=y;first=t;barred.insert(s.up,s.up+n);}
  }
};
void cloneState(World &w,World &src,int i,int mask,u64 z){
  copy(src.g,src.g+S,w.g);copy(src.ids,src.ids+S,w.ids);
  w.g[i]=5+mask;w.serial=src.serial;w.E=src.E;w.M=src.M;w.R=src.R;w.A=src.A;w.F=src.F;w.W=src.W;
  w.work=src.work;w.heat=src.heat;w.observe=false;w.trace=false;w.drive=src.drive;w.context=true;w.rng=z;
  w.audit(false);assert(w.support(i)==1 && w.local(i)==src.local(i));
}
void setup(World &a,int seed,int ar){
 a.seed=seed;a.arm=ar;a.rng=seed;a.drive=ar==1;a.context=true;a.observe=false;a.trace=false;
}
string study(int seed,int ar,const string &prefix){
 World src;setup(src,seed,ar);
 ofstream raw(prefix+"pair_"+to_string(seed)+"_"+to_string(ar)+".csv");assert(raw.good());
 raw<<"seed,arm,tick,site,B,A,initially_open,fuel_neighbors,repeat,rng,first_open,second_open,unfinished_open,fwd_open,net_open,first_closed,second_closed,unfinished_closed,fwd_closed,net_closed\n";
 int supported=0,pairs=0;
 for(int t=1;t<=endt;t++){
  src.step(t);
  if(t%8000==0)src.audit(false);
  int i=src.newsite;
  if(t<=burn||i<0)continue;
  Spell s;int n=src.support(i,&s);supported+=n>0;
  if(degree_[i]!=4||n!=1)continue;
  int ready=-1,dry=-1,total=0,fuel=0;
  for(int d=0;d<4;d++){
   int j=nb[i][d],x=src.g[j];
   if(!pas(x)||(x-1)%4==(d+2)%4)continue;
   total++;int nf=0;
   for(int v:nb[j])if(v>=0&&src.g[v]==9)nf++;
   if(nf){ready=d;fuel=nf;}else dry=d;
  }
  int old=src.g[i]-5;
  if(total!=2||ready<0||dry<0||(old!=ready&&old!=dry))continue;
  pairs++;
  const int B=src.ids[i],A=s.up[0];
  for(int rep=0;rep<64;rep++){
   // unique continuation streams. Neither these seeds nor branch output feed into src.
   u64 z=(u64(seed)<<34) | (u64(ar)<<30) | (u64(t)<<6) | rep;
   World w[2];Endpoints ep[2];
   cloneState(w[0],src,i,dry,z);cloneState(w[1],src,i,ready,z);
   assert(w[0].g[i]!=w[1].g[i] && (w[0].g[i]==src.g[i]||w[1].g[i]==src.g[i]));
   for(int side=0;side<2;side++){
    auto &a=w[side];auto &e=ep[side];e.b=B;e.a=A;
    int good=0,contacts=0,as=0;
    for(int d=0;d<4;d++){
      int h=nb[i][d];if(!con(a.g[i],a.g[h],d))continue;
      contacts++;if(act(a.g[h])){as+=a.ids[h]==A;continue;}
      for(int v:nb[h])if(v>=0&&a.g[v]==9){good++;break;}
    }
    assert(good==1-side&&contacts==2&&as==1);
    for(int u=1;u<=8192;u++){a.step(burn+u);e.monitor(a,u);}
    a.audit(false);assert(!e.second||(e.first>0&&e.second>e.first));
   }
   assert(w[0].rng==w[1].rng);
   raw<<seed<<','<<ar<<','<<t<<','<<i<<','<<B<<','<<A<<','<<(old==dry)<<','<<fuel<<','<<rep<<','<<z;
   for(int l=0;l<2;l++)raw<<','<<ep[l].first<<','<<ep[l].second<<','<<ep[l].open<<','<<w[l].fwd<<','<<w[l].fwd-w[l].rev;
   raw<<'\n';
  }
 }
 raw.close();assert(raw.good());
 World a;setup(a,seed,ar);
 for(int t=1;t<=endt;t++)a.step(t);
 a.audit(false);src.audit(false);
 assert(a.rng==src.rng&&a.h==src.h&&a.fwd==src.fwd&&a.rev==src.rev&&equal(a.g,a.g+S,src.g)&&equal(a.ids,a.ids+S,src.ids));
 return to_string(seed)+","+to_string(ar)+","+to_string(src.fwd)+","+to_string(supported)+","+to_string(pairs)+","+to_string(src.h);
}
int main(int argc,char**argv){
 assert(argc==2); string prefix=argv[1];
 int dirs[4]={1,-L,-1,L};
 for(int i=0;i<S;i++)for(int d=0;d<4;d++){
  int j=i+dirs[d];if(j<0||j>=S||(d==0&&i%L==7)||(d==2&&i%L==0))j=-1;
  nb[i][d]=j;degree_[i]+=j>=0;
 }
 vector<string> rows(32);
 #pragma omp parallel for schedule(dynamic,1) num_threads(22)
 for(int k=0;k<32;k++)rows[k]=study(12613001+k/2,1+2*(k%2),prefix);
 ofstream out(prefix+"pairs.csv");out<<"seed,arm,fwd,supported,pairs,hash\n";
 for(auto &s:rows)out<<s<<"\n";
 out.close();assert(out.good());cout<<"paired histories "<<rows.size()<<endl;
}
