#include <cassert>
#include <iostream>
#define main original_main
#include "raw/context.cpp"
#undef main
struct R{int i,j,k,ev;
 R(W &w){auto r=w.r;i=r.next()%4096;j=w.nb(i,r.next()%4);k=r.next()%4;ev=r.next()%64;}};
int main(){
 logf0.open("/dev/null");events.open("/dev/null");fluxlog.open("/dev/null");
 W init(64,16,261600,2,4);init.run(4194304);init.mode=3;init.run(5456287-init.t);init.check();
 cout<<"cut,arm,Y,Z,total,occupant_at_Y,first_block,producer,source_cell,g,transfer\n";
 for(U cut:{0,5456287,5463017,5775961})for(string arm:{"as_is","hold_move","hold_one","hold_competition","hold_other_move"}){
   if((!cut||cut==5775961)&&arm!="as_is")continue;
   W w=init;int first=0,src=0,srcpos=0,Y=0,Z=0,total=0,g=-1,occupied=0,moved=0;
   while(w.t<7080004){
      U t=w.t,prev=w.birth,act=w.act;R d(w);
      if(t==5588996)occupied=w.x[1135].id;
      int hold=-1,site=-1;
      if(t==5494357 && (arm=="hold_move"||arm=="hold_other_move")){
        assert(d.i==1136&&d.j==1135&&d.ev<16&&d.k==2);
        hold=arm=="hold_move"?2:0;site=d.i;assert(w.x[site].f[hold]);w.x[site].f[hold]--;
      }
      if(d.j==1135&&d.ev>=40 && t<5588996 && (arm=="hold_competition"||(arm=="hold_one"&&t==5498569)) && w.x[d.j].f[2]){
        site=d.j;hold=2;w.x[site].f[hold]--;
      }
      int before=w.x[1135].f[2],who=w.x[d.i].id;
      w.run(1);
      if(hold>=0)w.x[site].f[hold]++;
      if(t==5494357)moved=w.x[1135].f[2]-before;
      if(t==cut){
        assert(act+1==w.act&&w.provenance[d.j][2].back()[4]==t);
        w.x[d.j].f[2]++;w.x[d.j].v[2]--;w.provenance[d.j][2].pop_back();w.tags[d.j][2].pop_back();w.heat++;
      }
      if(t>5494357&&t<5588996&&prev<w.birth&&d.j==1135&&!first){
        first=t;src=who;srcpos=d.i;g=w.x[d.j].g;
      }
      if(t==5588996)Y=prev!=w.birth;
      if(t==5822480)Z=prev!=w.birth;
      if(prev<w.birth&&who==27406)++total;
      if(hold>=0||t==cut||w.t%65536==0)w.check();
   }
   assert(w.x[1136].id==27406);w.check();
   cout<<cut<<","<<arm<<","<<Y<<","<<Z<<","<<total<<","<<occupied<<","<<first<<","<<src<<","<<srcpos<<","<<g<<","<<moved<<"\n";
 }
}
