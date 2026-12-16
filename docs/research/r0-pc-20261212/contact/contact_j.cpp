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
 int addF=0,lostF=0;
 int censor=0,Tpos=-1,Fpos=-1,eligible=0,refused=0;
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
  if(c==3&&t<=burn+2048&&censor&&(censor==2||(i==Tpos&&j==Fpos))){
   eligible++;refused+=u<q;g[i]=x;g[j]=v;return;
  }
  if(u>=q){g[i]=x;if(j>=0)g[j]=v;return;}
  if(c==4){
   addF+=X==9;lostF+=x==9;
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

void grid(){
 int dirs[4]={1,-L,-1,L};
 for(int i=0;i<S;i++)for(int d=0;d<4;d++){
  int j=i+dirs[d];if(j<0||j>=S||(d==0&&i%L==7)||(d==2&&i%L==0))j=-1;
  nb[i][d]=j;degree_[i]+=j>=0;
 }
}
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

struct Track{
 int first=0,recover=0,loss=0,early=0,at2048=0,mid=0,earlyAny=0,midAny=0;
 int ti=0,tf=0,tr=0,igone=0,tgone=0,fate=0;
 int use=0,old=0,other=0,fresh=0,freshF=0,both=0,area=0,latePass=0,afterExit=0;
 int nfwd=0,nrev=0,inF=0,outF=0;
 u64 newF=0;
 void record(World &a,const World &w,const Motif &m,int u){
  int i=m.i,t=m.t,f=m.f;
  if(a.leaving){
   if(a.leaving==w.ids[i])igone=u;
   if(a.leaving==w.ids[t])tgone=u;
  }
  if(u<=8192){
   bool any=con(a.g[i],a.g[t],m.dt);
   bool link=any&&a.ids[i]==w.ids[i]&&a.ids[t]==w.ids[t];
   if(u<=2048){
    early+=link;earlyAny+=any;
    if(link&&!recover)recover=u;
    if(!link&&!loss)loss=u;
    if(u==2048){at2048=link;nfwd=a.fwd;nrev=a.rev;}
    if(a.ri==f&&a.newsite==t)tf++;
    if(a.ri==f&&a.off==t)tr++;
    if(a.newsite==t)ti++;
    if(!fate&&(a.from==t||a.from==f||a.ri==f)){
      if(a.newsite==t&&a.ri==f){first=u;assert(a.ids[t]==w.ids[t]);}
      fate=u;
    }
   }else{mid+=link;midAny+=any;}
  }
  if(a.bi>=0){
   int x=a.bi;
   if(a.g[x]==9){newF|=1ULL<<x;inF++;}
   else if(a.g[x]==0)newF&=~(1ULL<<x);
  }
  if(a.from>=0&&(newF>>a.from&1))newF^=(1ULL<<a.from)|(1ULL<<a.dest);
  if(a.newsite<0)return;
  bool ext=(newF>>a.ri)&1;
  newF&=~(1ULL<<a.ri);
  if(u<=2048)return;
  int v=a.newsite;
  if(a.ids[v]>w.serial&&abs(v%8-t%8)+abs(v/8-t/8)<=1&&a.support(v))area++;
  if(v!=t)return;
  latePass++;
  if(!act(a.g[i])||!con(a.g[i],a.g[t],m.dt))return;
  use++;
  if(a.ids[t]==w.ids[t])old++;
  else if(a.ids[t]<=w.serial)other++;
  else{
   fresh++;freshF+=ext;both+=a.ids[i]>w.serial;afterExit+=tgone!=0;
  }
 }
};
void run(int seed,int ar,const string& p){
 World w;setup(w,seed,ar);int chosen=0,candidates=0;
 string id=to_string(seed)+"_"+to_string(ar)+".csv";
 ofstream o(p+"phase_"+id),snap(p+"starts_"+id);
 o<<"seed,bath,frame,rep,z,mode,end,recover,onset,opening,firstspan,early,at2048,preF,preR,postF,postR,eligible,refused,nfwd,nrev,use,old,other,fresh,freshF,both,afterExit,allgone,igone,tgone,inF,outF,F1,fwd,rev,E0,dx,E,bathwork,heat,hash,rng\n";
 snap<<"seed,bath,frame,n,i,t,c,f,dt,dc,support,serial,state,ids,E,F,hash,rng\n";
 assert(o.good()&&snap.good());
 for(int tick=1;tick<=burn+4194304;tick++){
   w.step(tick);if(tick<=burn||(tick-burn)%4096)continue;
   int h=(tick-burn)/4096;
   vector<Motif> list;
   for(auto m:identify(w))if(depth(m.f)&&m.s1==m.s2)list.push_back(m);
   candidates+=list.size();
   if(list.empty())continue;
   verify(w);chosen++;
   auto m=list[(seed+h)%list.size()];
   snap<<seed<<','<<ar<<','<<h<<','<<list.size()<<','<<m.i<<','<<m.t<<','<<m.c<<','<<m.f<<','<<m.dt<<','<<m.dc<<','<<m.s1<<','<<w.serial<<',';
   for(int x:w.g){snap<<"0123456789a"[x];}snap<<',';
   for(int x:w.ids)snap<<x<<' ';
   snap<<','<<w.E<<','<<w.F<<','<<w.h<<','<<w.rng<<'\n';

   for(int rep=0;rep<32;rep++){
    u64 z=(u64(seed)<<32)|(u64(ar)<<28)|(u64(h)<<8)|rep,r0=0,rlate=0,rhit=0;
    int rwhen=0;
    for(int mode=0;mode<4;mode++){
     World a;forkState(a,w,z);
     int before=a.local(m.i);
     a.g[m.i]=5+m.dt;
     int dx=a.local(m.i)-before;
     a.E+=dx;a.work+=dx;
     a.Tpos=m.t;a.Fpos=m.f;
     verify(a);assert(a.support(m.t)==m.s1-1&&a.support(m.c)==m.s2);
     Track b;int opening=0,firstspan=0,preF=0,preR=0,postF=0,postR=0,allgone=0;u64 onset=0;
     int last=rep<12&&(mode==0||mode==3)?32768:2048;
     for(int u=1;u<=last;u++){
       bool met=b.recover!=0;
       if(u<=2048)a.censor=(mode&(met?1:2))?0:1;
       a.step(burn+u);
       b.record(a,w,m,u);
       if(u<=2048){
         if(a.ri==m.f&&a.newsite==m.t)(met?postF:preF)++;
         if(a.ri==m.f&&a.off==m.t)(met?postR:preR)++;
         if(b.recover==u){onset=a.h;opening=act(a.g[m.t]);}
         if(b.recover&&u==b.recover+firstspan&&a.ids[m.i]==w.ids[m.i]&&a.ids[m.t]==w.ids[m.t]&&con(a.g[m.i],a.g[m.t],m.dt))firstspan++;
         if(u==2048){
            verify(a);if(!mode)r0=a.rng;else assert(r0==a.rng);
            if(!b.recover)onset=a.h;
            if(mode%2==0){rhit=onset;rwhen=b.recover;}else assert(onset==rhit&&b.recover==rwhen);
         }
       }else if(a.newsite==m.t&&a.ids[m.t]>w.serial&&a.ids[m.i]>w.serial&&b.tgone&&b.igone&&act(a.g[m.i])&&con(a.g[m.i],a.g[m.t],m.dt))allgone++;
     }
     verify(a);assert(b.inF==a.addF&&w.F+a.addF-a.lostF-a.F==a.fwd-a.rev);
     assert(firstspan<=b.early&&((firstspan!=0)==(b.recover!=0)));
     assert((mode&2)||(!preF&&!preR));assert((mode&1)||(!postF&&!postR));
     assert(b.use==b.fresh+b.old+b.other&&b.both>=allgone&&b.tf==preF+postF&&b.tr==preR+postR);
     if(last==32768){if(!mode)rlate=a.rng;else assert(rlate==a.rng);}
     o<<seed<<','<<ar<<','<<h<<','<<rep<<','<<z<<','<<mode<<','<<last<<','<<b.recover<<','<<onset<<','<<opening<<','<<firstspan<<','<<b.early<<','<<b.at2048
      <<','<<preF<<','<<preR<<','<<postF<<','<<postR<<','<<a.eligible<<','<<a.refused<<','<<b.nfwd<<','<<b.nrev
      <<','<<b.use<<','<<b.old<<','<<b.other<<','<<b.fresh<<','<<b.freshF<<','<<b.both<<','<<b.afterExit<<','<<allgone<<','<<b.igone<<','<<b.tgone
      <<','<<a.addF<<','<<a.lostF<<','<<a.F<<','<<a.fwd<<','<<a.rev<<','<<w.E<<','<<dx<<','<<a.E<<','<<a.work-w.work-dx<<','<<a.heat-w.heat<<','<<a.h<<','<<a.rng<<'\n';
    }
   }
 }
 o.close();snap.close();assert(o.good()&&snap.good());
 World a;setup(a,seed,ar);
 for(int tick=1;tick<=burn+4194304;tick++)a.step(tick);
 verify(a);verify(w);assert(a.rng==w.rng&&a.h==w.h&&equal(a.g,a.g+S,w.g)&&equal(a.ids,a.ids+S,w.ids));
 ofstream meta(p+"audit_"+id);
 meta<<"seed,bath,frames,selected,candidates,hash,rng\n"<<seed<<','<<ar<<",1024,"<<chosen<<','<<candidates<<','<<w.h<<','<<w.rng<<'\n';meta.close();assert(meta.good());
}
int main(int argc,char**argv){
 assert(argc==2);grid();string p=string(argv[1])+"j_";
 #pragma omp parallel for schedule(dynamic,1) num_threads(22)
 for(int k=0;k<128;k++)run(12642001+k/2,k%2?3:1,p);
 cout<<"J 128 main trajectories passed"<<endl;
}

