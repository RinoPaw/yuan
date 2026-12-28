#include <cassert>
#include <iostream>
#define main context_archive_main
#include "raw/context.cpp"
#undef main
void advance_to(W& m,U end){
 U cut=1024ULL*m.L*m.L;
 assert(end>=m.t);
 while(m.t<end){U block=16ULL*m.L*m.L;m.run(min(end-m.t,block-m.t%block));m.check();}
}
int unequal(const W &a,const W &b,int except){
 assert(a.r.r==b.r.r && a.t==b.t && a.mode==b.mode);
 int n=a.nextid!=b.nextid;
 for(int i=0;i<a.L*a.L;i++){
   auto &x=a.x[i],&y=b.x[i];
   n+=x.g!=y.g||x.id!=y.id||x.f!=y.f||x.v!=y.v||x.e!=y.e||(i!=except && x.rule!=y.rule);
 }
 return n;
}
void measure(W &m,U t,U actor,int x,int y,int z,int g,U ref){
 int n=0,count=0,returned=0;
 while(m.t<=t){
   auto r=m.r;int i=r.next()%m.x.size();int d=r.next()%4; int j=m.nb(i,d);r.next();int ev=r.next()%64,c=r.next()%2;
   auto prev=m.birth;
   auto &a=m.x[x];int req=4*(eval(a.rule,c?1:3)%4)+eval(a.rule,c?2:4)%4;
   int free0=m.x[j].f[req%4],active=m.x[j].v[req/4],space=m.x[j].g<0;
   U src=active?m.provenance[j][req/4].back()[0]:0;
   m.run(1);
   if(m.t%(16ULL*m.L*m.L)==0)m.check();
   if(m.birth>prev && i==x){n++;count+=req/4==g/4;returned+=ref && src==ref;}
   if(m.t==t+1){
     assert(i==x && j==z && ev>=40 && m.x[i].id==actor && req==g);
     assert(bool(m.birth>prev)==bool(space && free0 && active));
     cout<<" "<<(m.birth>prev)<<" "<<space<<" "<<active<<" "<<free0<<" "<<n<<" "<<count<<" "<<returned<<" "<<(m.birth>prev && ref && src==ref);
   }
 }
 m.check();
}
int main(){
 logf0.open("/dev/null");events.open("/dev/null");fluxlog.open("/dev/null");
 int L,mode,x,y,z,w,g,arms,c;U a,p,b,tp,t,u;G A,B,P;
 while(cin>>L>>mode>>a>>p>>b>>x>>y>>z>>w>>g>>tp>>t>>u>>A>>P>>B>>c>>arms){
   W seed(L,16,261600,2,4);U cut=1024ULL*L*L;
   advance_to(seed,min(cut,tp+1));
   if(seed.t>=cut)seed.mode=mode;
   advance_to(seed,tp+1);
   assert(seed.x[w].id==p && seed.x[w].rule==P && seed.x[x].id==a);
   auto before=[&](W&m){if(m.t<cut){advance_to(m,cut);m.mode=mode;}advance_to(m,t);
     assert(m.x[w].id==p && m.x[x].id==a && m.x[x].rule==A);
     RNG r=m.r;assert(r.next()%(L*L)==U(x));int d=r.next()%4;
     assert(m.nb(x,d)==y && m.nb(x,d^1)==w);r.next();assert(r.next()%64>=40);assert(int(r.next()%2)==c);};
   W base=seed;before(base);
   W after=base;after.run(1);after.check();
   assert(after.x[y].id==b && after.x[y].rule==B);
   for(int j=0;j<arms;j++){
     G V,I;string name;cin>>name>>V>>I;
     W early=seed;early.x[w].rule=V;early.check();before(early);
     int delta=unequal(base,early,w);
     U prev=early.birth;early.run(1);early.check();bool ok=early.birth>prev;
     if(ok){assert(early.x[y].g==after.x[y].g && early.x[y].rule==I);}
     W late=after;late.x[y].rule=I;late.check();
     W fix=early;
     if(ok){fix.x[y].rule=B;fix.check();}
     cout<<L<<" "<<mode<<" "<<a<<" "<<name<<" "<<delta<<" "<<ok;
     measure(late,u,a,x,y,z,g,b);
     U ref=ok?early.x[y].id:0;
     measure(early,u,a,x,y,z,g,ref);
     if(ok)measure(fix,u,a,x,y,z,g,ref);
     assert(late.r.r==early.r.r && (!ok||fix.r.r==early.r.r));
     cout<<"\n";
   }
 }
 assert(cin.eof());
}
