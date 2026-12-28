#include <cassert>
#include <iostream>
#include <vector>
#include <algorithm>
#define main original_main
#include "raw/context.cpp"
#undef main
struct Endpoint {int y=0,z=0,n=0; vector<U> where;};
G swap_first(G a,int hue){
 if(int(a%4)==hue)return a;
 G r=0;
 for(int i=0;i<8;++i){int c=eval(a,i);if(c==eval(a,0))c=hue;else if(c==hue)c=eval(a,0);r|=c<<(3*i);}
 assert(int(r%4)==hue);return r;
}
void step_branch(W &w,int i,int j,int type,bool selected,bool allow,Endpoint&o){
 U old=w.x[i].id;G rule=w.x[i].rule;U tick=w.t,act=w.act,build=w.birth;
 int free0=w.x[j].f[type];
 if(selected){
    w.x[i].rule=swap_first(rule,type);
    if(!allow)w.x[j].f[type]=0;
 }
 w.run(1);
 if(selected){
    if(!allow)w.x[j].f[type]=free0;
    if(w.x[i].id==old)w.x[i].rule=rule;
    if(w.act!=act){o.where.push_back(tick);assert(allow);}
 }
 if(w.birth!=build&&old==38256){
   o.n++;
   if(tick==7689271)o.y=1;
   if(tick==8377605)o.z=1;
 }
 if(w.t%65536==0)w.check();
}
string times(const vector<U>&v){string s;for(U t:v)s+=(s.empty()?"":" ")+to_string(t);return s;}
int main(){
 logf0.open("/dev/null");events.open("/dev/null");fluxlog.open("/dev/null");
 W root(64,16,261600,2,4);
 cout<<"id,orig,alt,cap,paid_each,Yorig,Yalt,Zorig,Zalt,count_orig,count_alt,clock_orig,clock_alt\n";
 for(int id:{38376,40117}){
   root.run((id==38376?7328980:7689272)-root.t);root.check();
   assert(root.x[3685].id==U(id));int k=root.x[3685].rule%4;
   for(int alt=0;alt<4;++alt)if(k!=alt){
     int limit=(id==38376?(alt==3?0:1):(alt==1?3:alt==2?6:1));
     for(int cap=0;cap<=limit;cap++){
       W a=root,b=root;Endpoint x,y;
       if(id==40117)x.y=y.y=1;
       while(a.t<8388608){
         assert(a.r.r==b.r.r);
         auto rng=a.r;int i=rng.next()%4096,j=a.nb(i,rng.next()%4);rng.next();int e=rng.next()%64;
         rng.next();rng.next();bool dead=rng.next()%128==0;
         bool sel=!dead&&e>=24&&e<40&&a.x[i].id==U(id);
         assert(sel==(!dead&&e>=24&&e<40&&b.x[i].id==U(id)));
         bool both=sel&&a.x[j].e>0&&b.x[j].e>0&&a.x[j].f[k]>0&&b.x[j].f[alt]>0;
         step_branch(a,i,j,k,sel,cap?int(x.where.size())<cap:both,x);
         step_branch(b,i,j,alt,sel,cap?int(y.where.size())<cap:both,y);
       }
       a.check();b.check();assert(x.where.size()==y.where.size());assert(a.x[3749].id==38256&&b.x[3749].id==38256);
       if(cap)assert(int(x.where.size())==cap);else assert(x.where==y.where);
       cout<<id<<","<<k<<","<<alt<<","<<cap<<","<<x.where.size()<<","<<x.y<<","<<y.y<<","<<x.z<<","<<y.z<<","<<x.n<<","<<y.n<<","<<times(x.where)<<","<<times(y.where)<<"\n";
     }
   }
 }
}
