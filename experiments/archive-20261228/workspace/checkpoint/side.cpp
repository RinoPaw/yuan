#include <cassert>
#include <iostream>
#define main context_archive_main
#include "raw/context.cpp"
#undef main
int main(){
 logf0.open("/dev/null");events.open("/dev/null");fluxlog.open("/dev/null");
 W init(64,16,261600,2,4);init.run(4194304);init.mode=3;init.run(6062126-4194304);init.check();
 int site=2768;U pid=31820,actor=28215,ended=7086864;
 auto original=init.x[site].rule;assert(original==9272641 && init.x[site].id==pid);
 U planned[3]={6178902,6274798,6392085};
 cout<<"variant,mask,actual,other,at,empty,active,free,total,from_B,via_A,via_left,via_right\n";
 for(string s:{"10567234","14567302","50167234"}){
   G V=0;for(int i=0;i<8;i++)V|=G(s[i]-'0')<<(3*i);
   for(int mask=0;mask<8;mask++){
     W m=init;m.x[site].rule=V;m.check();int hits=0,extra=0,tot=0;U source=0;G products[3]={0,0,0};
     while(m.t<=ended){
       RNG r=m.r;int i=r.next()%4096,d=r.next()%4,j=m.nb(i,d),opp=m.nb(i,d^1);r.next();int e=r.next()%64;
       bool reading=e>=40 && opp==site && m.x[site].id==pid;
       U before=m.birth,who=m.x[i].id;int which=-1;
       for(int h=0;h<3;h++)if(m.t==planned[h])which=h;
       if(which!=-1)assert(reading && who==(which?32688:28215));
       if(which!=-1 && (mask&(1<<which)))m.x[site].rule=original;
       int empty=m.x[j].g<0,v=m.x[j].v[1],f=m.x[j].f[2];
       if(m.t==ended){assert(i==2767 && j==2703 && who==actor && e>=40);if(v)source=m.provenance[j][1].back()[0];}
       m.run(1);
       if(which!=-1)m.x[site].rule=V;
       if(m.t%(16ULL*4096)==0)m.check();
       if(m.birth!=before){
         tot+=who==actor && m.t>planned[0]+1;
         if(reading){if(which!=-1){hits|=1<<which;products[which]=m.x[j].rule;}else extra++;}
       }
       if(m.t==ended+1){
         m.check();assert(m.x[2766].id==32384);
         cout<<s<<","<<mask<<","<<hits<<","<<extra<<","<<(m.birth>before)<<","<<empty<<","<<v<<","<<f<<","<<tot<<","<<(source==32384 && m.birth>before);
         for(G g:products)cout<<","<<g;
         cout<<"\n";
       }
     }
   }
 }
}
