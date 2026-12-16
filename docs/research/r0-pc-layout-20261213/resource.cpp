#include "../r0-pc-20261212/mobile/mobile_v2.hpp"
#include <sstream>
struct Start{int seed,bath,win,c,cut,x,y,id[64];u64 z;string state;};
int distanceTo(int a,int b){return abs(a/8-b/8)+abs(a%8-b%8);}
int totalE(World&w){
 int s=0;
 for(int i=0;i<64;i++){
  s+=site(w.g[i]);
  for(int d=0;d<4;d++)if(nb[i][d]>i)s+=pairE(w.g[i],w.g[nb[i][d]],d);
 }
 return s;
}
void simulate(ostream&o,const Start&s,int rep,int p,int stop){
 World w;setup(w,s.seed,s.bath);w.rng=s.z+1024+rep;w.serial=s.cut;
 int category[64]={}; // 1 selected, 2 other stock, 3 entered later
 bool taggedActive[64]={};
 for(int i=0;i<64;i++){
   int a=w.g[i]=s.state[i]=='a'?10:s.state[i]-'0';
   w.ids[i]=s.id[i];w.serial=max(w.serial,s.id[i]);
   w.M+=mat(a);w.F+=a==9;w.W+=a==10;w.R+=a>=9;w.A+=act(a);
   if(a>=9)category[i]=(i==s.x||i==s.y)?1:2;
 }
 w.work=w.E=totalE(w);verify(w);
 if(p){swap(w.g[s.x],w.g[s.y]);swap(category[s.x],category[s.y]);}
 verify(w);
 int F=w.F,R=w.R,pass[3][4]={},direct[3]={},relay[3]={},triggers=0,removed=0,added=0,taggedF=0,taggedW=0;
 for(int t=1;t<=2048;t++){
  int l=t<=256?0:t<=1024?1:2;
  w.censor=0;
  if(t<=256&&stop){
   auto rng=w.rng,q=w.rand64();w.rng=rng;
   int i=q&63,d=(q>>9)&3,j=nb[i][d];
   if(j>=0&&category[j]==1){w.censor=1;w.Tpos=i;w.Fpos=j;}
  }
  w.step(burn+t);
  if(w.from>=0){swap(category[w.from],category[w.dest]);swap(taggedActive[w.from],taggedActive[w.dest]);}
  if(w.bi>=0){
   int i=w.bi;removed+=category[i]>0;added+=w.g[i]>=9;
   category[i]=w.g[i]>=9?3:0;taggedActive[i]=false;
  }
  if(w.off>=0)taggedActive[w.off]=false;
  if(w.activated>=0)taggedActive[w.activated]=false;
  if(w.ri>=0){
   int g=category[w.ri];assert(g);
   assert(!(stop&&t<=256&&g==1));
   if(g==1&&t<=256){
    if(w.newsite>=0)taggedF++;else taggedW++;
   }
   int j=w.newsite;
   if(j>=0&&distanceTo(j,s.c)<=3&&w.ids[j]>s.cut){
    int k=w.support(j);bool any=false,related=false;
    for(u64 mask=w.neighbors(j);mask;mask&=mask-1){
      int i=__builtin_ctzll(mask);
      if(w.ids[i]>s.cut){any=true;related|=taggedActive[i];}
    }
    if(any){
     pass[l][g]++;
     if(g==1&&t<=256){taggedActive[j]=true;triggers++;}
     if(g!=1&&related){
      direct[l]++;
      double q=.25*k*exp(min(0.,(12*(k-1)-8)*.05));
      relay[l]+=w.uniform>=q;
     }
    }
   }
  }
  if(t==256||t==1024||t==2048){
   verify(w);assert(w.F==F+w.addF-w.lostF-w.fwd+w.rev&&w.R==R+added-removed);
   for(int i=0;i<64;i++){assert((w.g[i]>=9)==(category[i]>0));assert(!taggedActive[i]||act(w.g[i]));}
  }
 }
 assert(!stop||!triggers);
 o<<s.seed<<','<<s.bath<<','<<s.win<<','<<rep<<','<<p<<','<<stop;
 for(int i=0;i<3;i++)o<<','<<pass[i][1]<<','<<pass[i][2]<<','<<pass[i][3]<<','<<direct[i]<<','<<relay[i];
 o<<','<<w.refused<<','<<taggedF<<','<<taggedW<<','<<w.fwd<<','<<w.rev<<','<<w.addF<<','<<w.lostF<<','<<F<<','<<w.F<<','<<w.work<<','<<w.heat<<','<<w.E<<','<<w.h<<','<<w.rng<<'\n';
}
int main(int argc,char**argv){
 assert(argc==3);grid();ifstream f(argv[1]);assert(f.good());
 Start s;vector<Start> v;
 while(f>>s.seed>>s.bath>>s.win>>s.c>>s.cut>>s.x>>s.y>>s.z>>s.state){
   for(int&x:s.id)f>>x;
   assert(f&&s.state.size()==64&&s.x>=0&&s.y>=0);v.push_back(s);
 }
 assert(v.size()==1717);
 vector<string> records(v.size());
 #pragma omp parallel for schedule(dynamic,1) num_threads(22)
 for(int i=0;i<int(v.size());i++){
   ostringstream o;
   for(int j=0;j<32;j++)for(int p:{0,1})for(int m:{0,1})simulate(o,v[i],j,p,m);
   records[i]=o.str();
 }
 ofstream o(argv[2],ios::binary);assert(o.good());
 o<<"seed,bath,win,rep,P,stop";for(int i:{0,1,2})o<<",tag"<<i<<",stock"<<i<<",input"<<i<<",direct"<<i<<",relay"<<i;
 o<<",refused,tagF,tagW,fwd,rev,in,out,F0,F1,work,heat,E,hash,rng\n";
 for(auto&line:records)o<<line;
 o.close();assert(o.good());
}
