#include <cassert>
#include <iostream>
#define main other_main
#include "raw/context.cpp"
#undef main
void cut(W&v,int j,U t){
 auto &s=v.x[j];int k=2;
 assert(s.v[k]>0&&v.provenance[j][k].back()[4]==t);
 s.f[k]++;s.v[k]--;v.provenance[j][k].pop_back();v.tags[j][k].pop_back();v.heat++;v.check();
}
string desc(Site s){string r=to_string(s.g)+"/"+to_string(s.e)+"/";for(auto k:s.f)r+=to_string(k);r+="/";for(auto k:s.v)r+=to_string(k);return r;}
int main(){
 logf0.open("/dev/null");events.open("/dev/null");fluxlog.open("/dev/null");
 W o(64,16,261600,2,4);o.run(4194304);o.mode=3;o.run(5456287-o.t);o.check();
 for(auto pair:vector<pair<U,U>>{{5456287,5588996},{5463017,5588996},{5775961,5822480}}){
 W a=o;a.run(pair.first-a.t);W b=a;
 while(a.t<=pair.second){
 auto r=a.r;U t=a.t;int i=r.next()%4096,j=a.nb(i,r.next()%4),k=r.next()%4,e=r.next()%64,c=r.next()%2;
 auto s=a.x[i],q=a.x[j],s2=b.x[i],q2=b.x[j];
 a.run(1);b.run(1);
 if(t==pair.first)cut(b,j,t);
 bool move1=(s.f!=a.x[i].f || s.v!=a.x[i].v || s.g!=a.x[i].g ||q.f!=a.x[j].f || q.v!=a.x[j].v ||q.g!=a.x[j].g);
 bool move2=(s2.f!=b.x[i].f || s2.v!=b.x[i].v || s2.g!=b.x[i].g ||q2.f!=b.x[j].f || q2.v!=b.x[j].v ||q2.g!=b.x[j].g);
 bool changed=move1!=move2;
 for(int f=0;f<4;f++){if(s.f[f]-s2.f[f]!=a.x[i].f[f]-b.x[i].f[f]||q.f[f]-q2.f[f]!=a.x[j].f[f]-b.x[j].f[f]||s.v[f]-s2.v[f]!=a.x[i].v[f]-b.x[i].v[f]||q.v[f]-q2.v[f]!=a.x[j].v[f]-b.x[j].v[f])changed=true;}
 if(changed||t==pair.second){
 cout<<pair.first<<" "<<t<<" "<<i<<" "<<j<<" "<<k<<" "<<e<<" "<<c<<" "<<s.id<<" "<<s2.id<<" "<<desc(s)<<" "<<desc(s2)<<" "<<desc(q)<<" "<<desc(q2)<<" "<<desc(a.x[i])<<" "<<desc(b.x[i])<<" "<<desc(a.x[j])<<" "<<desc(b.x[j])<<"\n";
 }
 }
 a.check();b.check();
 }
}
