#include <cassert>
#include <iostream>
#include <tuple>
#include <sstream>
#include <algorithm>
#define main original_main
#include "raw/context.cpp"
#undef main
static const int N=64;
static const U b=5456287,c=5463017,y=5588996,d=5775961,z=5822480;
struct D{
 int i,j,p,ev,death;
 D(W &w){
   RNG r=w.r;i=r.next()%4096;int a=r.next()%4;j=w.nb(i,a);p=w.nb(i,a^1);
   r.next();ev=r.next()%64;r.next();r.next();death=(r.next()%128==0);
 }
};
void move_until(W&m,U target){
 assert(m.t<=target);
 while(m.t<target){U p=16*4096;m.run(min(target-m.t,p-m.t%p));m.check();}
}
void erase_one(W &m,int j){
 auto &x=m.x[j];
 assert(x.v[2] && m.provenance[j][2].back()[4]+1==m.t);
 x.f[2]++;x.v[2]--;m.provenance[j][2].pop_back();m.tags[j][2].pop_back();m.heat++;m.check();
}
void sendactive(W &m,int i,int j){
 assert(m.x[i].v[2]);
 m.x[i].v[2]--;m.x[j].v[2]++;
 auto &a=m.tags[i][2];m.tags[j][2].push_back(a.back());a.pop_back();
 auto &q=m.provenance[i][2];m.provenance[j][2].push_back(q.back());q.pop_back();
}
int distance1(int i,int j){int h=abs(i%64-j%64),v=abs(i/64-j/64);return min(h,64-h)+min(v,64-v);}
struct Ref{int count;int src;};
Ref donor(W v,int target,U stop){
 vector<int> cand;
 for(int u=0;u<4096;u++)if(v.x[u].v[2])cand.push_back(u);
 vector<D> log;
 while(v.t<stop){log.emplace_back(v);v.run(1);}v.check();
 D final(v);assert(final.i==1136 && final.ev>=40);
 vector<int> dep(4096,0);dep[final.i]=dep[final.j]=dep[final.p]=1;
 for(auto a=log.rbegin();a!=log.rend();++a)if(dep[a->j] && (a->ev<24 || !a->death)){
    dep[a->i]=dep[a->j]=1;if(a->ev>=40)dep[a->p]=1;
 }
 int pos=-1;
 for(int n:cand)if(!dep[n]&&(pos<0||distance1(n,target)>distance1(pos,target)))pos=n;
 return {int(count(dep.begin(),dep.end(),0)),pos};
}
void finish(W m,U prior,U cut,U stop,int j,Ref p,string what,int competitor=-1){
 int f=m.x[j].f[2],v=m.x[j].v[2],e=m.x[j].e;
 move_until(m,stop);D q(m);
 assert(q.i==1136 && m.x[1136].id==27406 && q.j==(stop==y?1135:1072));
 auto old=m.birth;auto h=m.x[q.j];m.run(1);m.check();
 assert((m.birth!=old)==bool(h.g<0&&h.v[3]&&h.f[1]));
 cout<<prior<<","<<cut<<","<<stop<<","<<what<<","<<j<<","<<p.count<<","<<p.src<<","<<f<<","<<v<<","<<e<<","<<competitor<<","<<(h.g<0)<<","<<h.v[3]<<","<<h.f[1]<<","<<(m.birth>old)<<"\n";
}
void check(W orig,U prior,U cut){
 U stop=cut==d?z:y;
 if(prior){
   move_until(orig,prior);D r(orig);orig.run(1);erase_one(orig,r.j);
   move_until(orig,y);U u=orig.birth;orig.run(1);assert(orig.birth==u);
 }
 move_until(orig,cut);
 D t(orig);int j=t.j;U n0=orig.act;assert(j==(cut==d?1071:1136));
 orig.run(1);orig.check();
 Ref empty={0,-1};
 finish(orig,prior,cut,stop,j,empty,"as_is");
 if(prior){
    assert(n0==orig.act);
    auto &s=orig.x[j];assert(s.e && s.f[2]);
    W standin=orig;
    standin.x[j].e--;standin.x[j].f[2]--;standin.x[j].v[2]++;
    standin.tags[j][2].push_back(0);standin.provenance[j][2].push_back({0,0,0,0,cut});standin.check();
    finish(standin,prior,cut,stop,j,empty,"external");
    s.e--;orig.heat++;orig.check();
 }else{assert(n0+1==orig.act);erase_one(orig,j);}
 Ref p=donor(orig,j,stop);
 for(int mask=0;mask<4;mask++){
   if(mask && p.src<0)continue;
   W w=orig;
   if(mask&1){assert(w.x[j].f[2]);w.x[j].f[2]--;w.x[p.src].f[2]++;}
   if(mask&2)sendactive(w,p.src,j);
   w.check();
   finish(w,prior,cut,stop,j,p,vector<string>{"none","free_out","active_in","both"}[mask]);
 }
 U clash=(cut==d?5777607:5498569);move_until(orig,clash);D r(orig);
 assert(r.j==(cut==d?1071:1135) && r.ev>=40);
 for(int how=0;how<3;how++){
   W w=orig;auto &s=w.x[r.j];assert(s.f[2]==1 && s.g<0);
   int other=-1;int need=cut==d?0:3;
   for(int f=0;f<4;f++)if(f!=need&&s.v[f]){other=f;break;}
   if(how==1)s.f[2]--;
   if(how==2){if(other<0)continue;s.v[other]--;}
   U pre=w.birth;w.run(1);
   if(how==1)s.f[2]++;
   if(how==2)s.v[other]++;
   w.check();
   assert(bool(w.birth-pre)==(how!=1));
   finish(w,prior,cut,stop,j,empty,vector<string>{"allow","hold_2","hold_other"}[how],w.birth!=pre);
 }
}
int main(){
 logf0.open("/dev/null");events.open("/dev/null");fluxlog.open("/dev/null");
 W m(64,16,261600,2,4);move_until(m,4194304);m.mode=3;move_until(m,b);
 cout<<"prior,cut,end,arm,cell,unreachable,reservoir,free2,active2,energy,competitor,empty,active3,free1,success\n";
 check(m,0,b);check(m,0,c);check(m,0,d);check(m,b,d);check(m,c,d);
}
