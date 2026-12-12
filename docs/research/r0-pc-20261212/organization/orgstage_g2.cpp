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
int depth(int i){return min({i/8,i%8,7-i/8,7-i%8});}
struct Share {
 int i,r,s=-1,id,others=0,ar=0,L;
 Share(World &w){
    i=w.off;r=w.ri;id=w.ids[i];L=depth(r);
    for(int h:nb[r])if(h>=0&&h!=i){others+=pas(w.g[h]);ar+=act(w.g[h]);}
    if(!others||ar)return;
    for(int j:nb[i])if(j>=0&&j!=r&&w.g[j]==10&&depth(j)==L){
        bool good=true;
        for(int h:nb[j])if(h>=0&&h!=i&&mat(w.g[h]))good=false;
        if(good){s=j;break;}
    }
 }
};
struct Role{bool excluded=false,fresh=false,newActor=false,late=false,deferred=false;int donor=0;};
struct Tracker{
 Role units[64];
 int serial0=0,opps=0,success=0,freshUse=0,freshDonor=0,afterGone=0,fromBuyer=0,deferred=0,joint=0;
 void reset(World &a,Share &q){
   units[q.r].excluded=units[q.s].excluded=true;serial0=a.serial;
 }
 void renew(World &a,Share &q,int u){
   if(a.bi>=0){
    units[a.bi]=Role{};
    units[a.bi].fresh=a.g[a.bi]>=9;
   }
   if(a.from>=0&&a.g[a.dest]>=9)swap(units[a.from],units[a.dest]);
   if(a.ri<0)return;
   auto &b=units[a.ri];if(b.excluded)return;
   if(a.off>=0){
     assert(!b.donor);
     int i=a.off;
     if(a.ids[i]==q.id||!nearSite(i,q.i))return;
     int passive=0,active=0;
     for(int j:nb[a.ri])if(j>=0){passive+=pas(a.g[j]);active+=act(a.g[j]);}
     if(passive>=2&&!active){
       b.donor=a.ids[i];b.newActor=b.donor>serial0;b.late=coregone!=0;b.deferred=u>8192;opps++;
     }
   }else if(b.donor){
     int user=a.ids[a.newsite];
     if(user!=b.donor&&user!=q.id){
       success++;freshUse+=b.fresh;freshDonor+=b.newActor;afterGone+=b.late;deferred+=b.deferred;joint+=b.late&&b.newActor&&b.fresh;fromBuyer+=b.donor==who&&who!=q.id;
     }
     b.donor=0;
   }
 }

 int pos=0,first=0,who=0,exit=0,coregone=0,nf=0,nr=0,back=0,last=9;
 void observe(World &a,Share &q,int u){
    if(a.leaving==q.id)coregone=u;
    if(pos<0)return;
    if(a.from==pos)pos=a.dest;
    if(a.bi==pos){assert(!a.g[pos]);exit=u;pos=-1;return;}
    if(a.ri==pos){
      if(a.newsite>=0){
        assert(last==9);nf++;
        int id=a.ids[a.newsite];
        if(!first){first=u;who=id;}
        if(who!=q.id&&id==q.id&&!back)back=u;
        last=10;
      }else{assert(last==10&&a.off>=0);nr++;last=9;}
    }
    assert(a.g[pos]==last&&nf-nr==(last==10));
 }
};
void runF(int seed,int arm,string p){
 World w;setup(w,seed,arm);
 int n=0,m=0;
 ofstream f(p+"share_"+to_string(seed)+"_"+to_string(arm)+".csv"),s(p+"origin_"+to_string(seed)+"_"+to_string(arm)+".csv");assert(f.good()&&s.good());
 f<<"seed,bath,t,layer,others,i,r,s,id,z,rep,share,u,first,who,exit,coregone,nf,nr,back,fwd,rev,E0,E,bathwork,heat,hash,opps,success,freshUse,freshDonor,afterGone,fromBuyer,deferred,joint\n";
 s<<"seed,bath,t,state,ids,serial,E,sourcehash\n";
 for(int t=1;t<=burn+4194304;t++){
   w.step(t);if(t<=burn||w.off<0||w.ri<0)continue;
   Share q(w);n++;if(q.s<0)continue;
   verify(w);m++;
   s<<seed<<','<<arm<<','<<t<<',';
   for(int h:w.g){s<<"0123456789a"[h];}s<<',';for(int h:w.ids)s<<h<<' ';
   s<<','<<w.serial<<','<<w.E<<','<<w.h<<'\n';
   for(int rep=0;rep<16;rep++){
    u64 z=(u64(seed)<<34)|(u64(arm)<<30)|(u64(t)<<6)|rep,rngEnd=0;
    for(int k=0;k<2;k++){
      World a;forkState(a,w,z);
      Tracker tr;tr.reset(a,q);tr.pos=k?q.r:q.s;
      if(!k)swap(a.g[q.r],a.g[q.s]);
      verify(a);
      assert(pas(a.g[q.i])&&a.g[tr.pos]==9);
      int nf=0,delta=0;
      for(int v:nb[q.i])if(v>=0)delta+=(a.g[v]==9)-(w.g[v]==9);
      for(int v:nb[tr.pos])if(v>=0)nf+=mat(a.g[v]);
      assert(delta==0&&nf==1+k*q.others);
      for(int u=1;u<=32768;u++){
        a.step(burn+u);tr.observe(a,q,u);tr.renew(a,q,u);
        if(u==2048||u==8192||u==32768){
          verify(a);
          f<<seed<<','<<arm<<','<<t<<','<<q.L<<','<<q.others<<','<<q.i<<','<<q.r<<','<<q.s<<','<<q.id<<','<<z<<','<<rep<<','<<k<<','<<u<<','<<tr.first<<','<<tr.who<<','<<tr.exit<<','<<tr.coregone<<','<<tr.nf<<','<<tr.nr<<','<<tr.back<<','<<a.fwd<<','<<a.rev<<','<<w.E<<','<<a.E<<','<<a.work-w.work<<','<<a.heat-w.heat<<','<<a.h<<','<<tr.opps<<','<<tr.success<<','<<tr.freshUse<<','<<tr.freshDonor<<','<<tr.afterGone<<','<<tr.fromBuyer<<','<<tr.deferred<<','<<tr.joint<<'\n';
        }
      }
      if(!k)rngEnd=a.rng;else assert(a.rng==rngEnd);
    }
   }
 }
 f.close();s.close();assert(f.good()&&s.good());
 World a;setup(a,seed,arm);for(int t=1;t<=burn+4194304;t++)a.step(t);
 verify(a);verify(w);assert(w.rng==a.rng&&w.h==a.h&&equal(w.g,w.g+64,a.g)&&equal(w.ids,w.ids+64,a.ids));
 ofstream h(p+"fledger_"+to_string(seed)+"_"+to_string(arm)+".csv");
 h<<"seed,bath,reverse,eligible,hash\n"<<seed<<','<<arm<<','<<n<<','<<m<<','<<w.h<<'\n';h.close();assert(h.good());
}
int main(int argc,char**argv){
 assert(argc==2);string prefix=string(argv[1])+"g2_";
 int dirs[4]={1,-L,-1,L};
 for(int i=0;i<S;i++)for(int d=0;d<4;d++){
  int j=i+dirs[d];if(j<0||j>=S||(d==0&&i%L==7)||(d==2&&i%L==0))j=-1;
  nb[i][d]=j;degree_[i]+=j>=0;
 }
  #pragma omp parallel for schedule(dynamic,1) num_threads(22)
 for(int k=0;k<128;k++)runF(12635001+k/2,k%2?3:1,prefix);
 cout<<"G2: 128 histories validated"<<endl;
}
