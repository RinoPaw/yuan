// Analysis harness, uses unmodified native W event code. Each branch is transient.
#include <iostream>
#include <cassert>
#include <map>
#define main native_archived_main
#include "raw/context.cpp"
#undef main
struct pulse{U t,source;int target,k;};
void discharge(W&v,const pulse &p){
 auto &q=v.x[p.target];int k=p.k;
 auto &top=v.provenance[p.target][k];
 assert(!top.empty() && top.back()[4]==p.t && top.back()[0]==p.source);
 assert(q.v[k]>0);
 q.f[k]++;q.v[k]--;top.pop_back();v.tags[p.target][k].pop_back();v.heat++;
}
void go(W&m,U dest){
 U step=16ULL*m.L*m.L;
 while(m.t<dest){m.run(min(dest-m.t,step-m.t%step));m.check();}
}
int main(){
 logf0.open("/dev/null");events.open("/dev/null");fluxlog.open("/dev/null");
 string key;int n,mode,site,d1,d2,g1,g2,count;U aid,start,t1,t2,stop;
 while(cin>>key>>n>>mode>>aid>>site>>start>>t1>>d1>>g1>>t2>>d2>>g2>>stop>>count){
  W head(n,16,261600,2,4);go(head,1024ULL*n*n);head.mode=mode;go(head,start+1);U ref=0;
  assert(head.x[site].id==aid && start<t1 && t1<t2 && t2<stop);
  for(int branch=0;branch<count;branch++){
   int steps;string arm;cin>>arm>>steps;
   vector<pulse> plan(steps);for(auto &p:plan)cin>>p.t>>p.source>>p.target>>p.k;
   int applied=0;W w=head;U Aroot=w.x[site].rule;vector<U> ts;vector<int> gs;
   cout<<key<<" "<<aid<<" "<<arm;
   while(w.t<stop){
    auto r=w.r;int i=r.next()%w.x.size();
    U t=w.t;bool hit=t==t1||t==t2;bool intervene=applied<steps && plan[applied].t==t;
    auto nold=w.birth;auto acts=w.act;
    int j=-1,k=-1,z=-1,nv=-1,nf=-1,empty=-1;U source=0;
    if(i==site){
      int d=r.next()%4;j=w.nb(i,d);r.next();int ev=r.next()%64,c=r.next()%2;
      k=eval(Aroot,c?1:3)%4;z=k*4+eval(Aroot,c?2:4)%4;
      auto &q=w.x[j];empty=(q.g<0);nv=q.v[k];nf=q.f[z%4];
      if(nv)source=w.provenance[j][k].back()[0];
      if(hit){assert(ev>=40 && j==(t==t1?d1:d2) && z==(t==t1?g1:g2));}
    }
    w.run(1);
    if(intervene){
      assert(w.act==acts+1);discharge(w,plan[applied++]);w.check();
    }
    if(w.t%(16ULL*n*n)==0)w.check();
    bool birth=i==site && w.birth>nold;
    if(hit){assert(i==site && birth==bool(empty && nv && nf));cout<<" "<<birth<<" "<<empty<<" "<<nv<<" "<<nf<<" "<<(birth?source:0);}
    if(birth){ts.push_back(t);gs.push_back(z);}
   }
   w.check();assert(applied==steps && w.x[site].id==aid && w.x[site].rule==Aroot);
   if(!branch)ref=w.r.r;
   assert(ref==w.r.r);
   if(stop<2048ULL*n*n){auto r=w.r;assert(r.next()%w.x.size()==U(site));for(int j=0;j<5;j++)r.next();assert(r.next()%128==0);}
   cout<<" "<<applied<<" "<<ts.size()<<" "<<w.r.r<<" ";
   if(ts.empty())cout<<"-";
   for(size_t i=0;i<ts.size();i++)cout<<(i?",":"")<<ts[i]<<":"<<gs[i];
   cout<<"\n";
  }
 }
 assert(cin.eof());
}
