// Static P2-1B audit. Input: frozen lhidden headers only. No RNG or trajectory.
#ifdef NDEBUG
#error Assertions must stay enabled
#endif
#include "events6.hpp"
#include <iostream>
#include <cstdint>
#include <iomanip>
#include <set>
#include <map>
#include <tuple>
using namespace lhidden;
using std::vector;
using U=std::uint64_t;
int pc(int m){return __builtin_popcount(unsigned(m));}
U powi(int x,int k){U y=1;assert(k>=0);while(k--)y*=x;return y;}
int cap(int m,int s){return s<1||s>8?0:m==1?2:m==2?3:2+(s>=5);}
int face(int s){return (s+3)%4;}
bool mat(int s){return s>0&&s<9;}
int id(int s){return s>4&&s<9;}
int opposite(int d){return d^2;}
int adj(int i,int d,int L){
 int r=i/L,c=i%L;
 if(d==0)return c<L-1?i+1:-1;
 if(d==1)return r?i-L:-1;
 if(d==2)return c?i-1:-1;
 return r<L-1?i+L:-1;
}
bool touch(int a,int b,int d){return mat(a)&&mat(b)&&face(a)!=d&&face(b)!=opposite(d);}
int interaction(int a,int b,int d){
 if(mat(a)&&mat(b))return -3-int(touch(a,b,d))*(13+12*id(a)*id(b));
 return ((mat(a)&&b>=9)||(mat(b)&&a>=9))?-2:0;
}
int mu(int a,int bath){return mat(a)?-20:a==9?(bath?24:6):a==10?(bath?-12:6):0;}
struct Row{
 U core=0,match=0,raw=0,legal=0,yes=0,tried=0,native_yes=0,back=0,exterior=0;
};
struct Run{
 int L,m,H;
 Lattice l;
 Model model;
 MicroState zero;
 Row r[8];
 U single_raw=0,single_ok=0,atom=0,atom_ok=0,star=0,star_ok=0,full=0;
 U p3bad=0,a3=0,a2free=0,a2busy=0,two_sides=0,shared=0,birth=0,death=0;
 double ldb=0;
 Run(int L_, int m_):L(L_),m(m_),H(3*(cap(m,1)+cap(m,5))),l(L),model(Model(m)),
 zero{vector<int>(l.N), vector<std::optional<SitePair>>(l.edges.size())}{}
 void put(MicroState& x,int i,int d,int a,int b){
  int e=l.edge_at[i][d]; assert(e>=0&&!x.edge_slots[e]);
  x.edge_slots[e]=l.edges[e].i==i?SitePair{a,b}:SitePair{b,a};
 }
 // Relative to material changes only: unchanged site/edge terms cancel.
 std::pair<int,int> delta(const MicroState& x,const MicroState& y){
  int E=0,K=0;
  for(int i=0;i<l.N;i++){
   int a=x.material[i],b=y.material[i];
   if(a!=b) E+=12*(id(b)-id(a))-4*((b==10)-(a==10));
   for(int d:{0,3}){
    int j=adj(i,d,L);if(j<0) continue;
    int u=x.material[j],v=y.material[j];if(a==b&&u==v) continue;
    E+=interaction(b,v,d)-interaction(a,u,d);
    K+=touch(b,v,d)-touch(a,u,d);
   }
  }
  return {E,K};
 }
 void check(const MicroState& x,Key06 k,const MicroState* expected=nullptr,Key06 rev={}){
  Row& q=r[k.slot];
  ++q.tried;
  const auto e=propose(l,model,x,k);
  assert(e.key==k && e.valid==(expected!=nullptr));
  if(!e.valid) return;
  ++q.native_yes;
  assert(e.reverse==rev&&same_state(e.target,*expected));
  const auto f=propose(l,model,e.target,rev);
  assert(f.valid&&f.key==rev&&f.reverse==k&&same_state(f.target,x));
  ++q.back;
  static constexpr int weight[]={189,189,756,189,108,63,21};
  assert(e.proposal_weight==weight[k.slot]&&e.proposal_weight==f.proposal_weight);
  auto [E,K]=(k.slot==6?std::make_pair(0,0):delta(x,*expected));
  assert(E==e.delta_energy&&K==e.delta_K&&f.delta_energy==-E&&f.delta_K==-K);
  for(int bath=0;bath<2;bath++){
   Bath25 b=bath?Bath25::DRIVE:Bath25::EQ;
   int w=k.slot==4?mu(expected->material[k.anchor],bath)-mu(x.material[k.anchor],bath):0;
   assert(work06(x,e,b)==w&&work06(*expected,f,b)==-w);
   double z=(E-w)*.05+K*std::log(2.0);
   double p=probability06(l,x,e,b),p2=probability06(l,*expected,f,b);
   assert(p>0&&p2>0);
   double scale=double(weight[k.slot])/(6048*l.N);
   assert(std::abs(p/scale-std::min(1.,std::exp(-z)))<=2e-15);
   ldb=std::max(ldb,std::abs(std::log(p/p2)+z));assert(ldb<=1e-12);
  }
 }
 void primitives(){
  assert(l.N==L*L&&int(l.edges.size())==2*L*(L-1));
  std::set<std::tuple<int,int,int,int>> keys;
  each_key06(l,[&](Key06 k){assert(keys.emplace(k.slot,k.anchor,k.direction,k.u).second);});
  assert(int(keys.size())==69*l.N);
  assert(denominator06(l)==6048*l.N);
  for(int i=0;i<l.N;i++){
   for(int t=0;t<8;t++) for(int d=0;d<(t==2||t==7?1:t==4?7:t==5?16:4);d++){
    if(t==5&&d/4==d%4)continue;
    for(int u=0;u<(t==6?9:1);u++)assert(keys.count({t,i,d,u})==1);
   }
   vector<int> dirs;
   for(int d=0;d<4;d++){
    int j=adj(i,d,L),e=l.edge_at[i][d];
    assert(l.neighbor[i][d]==j&&Lattice::opposite[d]==opposite(d));
    if(j<0){assert(e==-1);continue;}
    dirs.push_back(d);
    assert(e==l.edge_at[j][opposite(d)] && e>=0);
    const auto& b=l.edges[e];
    assert(b.id==e && b.i==std::min(i,j)&& b.j==std::max(i,j)&& b.direction==(std::abs(j-i)==1?0:3));
    if(i>j)continue;
    auto x=zero;
    for(int a=0;a<=10;a++)for(int c=0;c<=10;c++){
     x.material[i]=a;x.material[j]=c;
     assert(contact(a,c,d)==touch(a,c,d)&&pair_energy(a,c,d)==interaction(a,c,d));
     for(int u=0;u<9;u++){
      x.edge_slots[e]=SitePair{u/3,u%3};
      bool ok=touch(a,c,d)&&u/3<cap(m,a)&&u%3<cap(m,c);
      assert(valid_state(l,x,model)==ok);
      ++atom;atom_ok+=ok;
     }
    }
   }
   // Complete one-sided word: digit 0 = absent, 1..3 = local port+1.
   // Partner label 0 on a compatible A is the witness for a nonempty digit.
   const int n=dirs.size();
   for(int s=0;s<=10;s++){
    single_raw+=powi(110,n);
    assert(capacity(s,model)==cap(m,s)&&ports06(model,s)==cap(m,s));
    assert(site_energy(s)==12*id(s)-4*(s==10));
    for(int word=0;word<(1<<(2*n));word++){
     auto x=zero;x.material[i]=s;
     int mask=0,deg=0;bool ok=true;
     for(int h=0;h<n;h++){
      int a=((word>>(2*h))&3)-1,d=dirs[h];if(a<0)continue;
      x.material[adj(i,d,L)]=5+d;
      put(x,i,d,a,0);
      if(d==face(s)||a>=cap(m,s)||(mask>>a&1))ok=false;
      mask|=1<<a;++deg;
     }
     assert(valid_state(l,x,model)==ok);++star;star_ok+=ok;
     if(m==0&&s>=1&&s<=4&&deg==3){assert(!ok);++p3bad;}
     if(!ok)continue;
     U mass=powi(H,deg)*powi(11,n-deg);
     single_ok+=mass;
     assert(bound25(l,x,i)==bool(mask));
     for(int a=0;a<3;a++)assert(free06(l,x,i,a)==!(mask>>a&1));
     if(m==0&&id(s)&&deg==3){assert(mask==7);a3+=mass;}
     if(m==0&&id(s)&&deg==2){if(mask&4)a2busy+=mass;else a2free+=mass;}
    }
   }
  }
 }
 // For one core assignment, a successful syntax check leaves <=1 source
 // material in the core. Other changed cells cannot carry incident edges.
 void one(Key06 k,int j,int v,int a,int b,int c){
  int i=k.anchor,d=k.direction,t=k.slot,p=-1;
  Row& q=r[t];++q.core;
  auto base=zero;base.material[i]=a;
  if(j>=0)base.material[j]=b;
  if(v>=0)base.material[v]=c;
  auto out=base;Key06 rev=k;
  bool match=false;
  if(t==0 && j>=0 && a!=0 && b==0){
   match=true;out.material[i]=0;out.material[j]=a;rev={0,j,opposite(d),0};
  }else if(t==1 && mat(a)&&face(a)!=d){
   match=true;out.material[i]=1+4*id(a)+d;rev.direction=face(a);
  }else if(t==2 && mat(a)){
   match=true;out.material[i]=a+(id(a)?-4:4);
  }else if(t==3 && j>=0 && mat(a)&&b==9+id(a)){
   match=true;out.material[i]=a+(id(a)?-4:4);out.material[j]=19-b;
  }else if(t==4 && (i/L==0||i/L==L-1||i%L==0||i%L==L-1)){
   const int exchange[]={1,2,3,4,9,10};
   if(!a&&d<6){match=true;out.material[i]=exchange[d];rev.direction=6;}
   if(d==6)for(int h=0;h<6;h++)if(a==exchange[h]){
    match=true;out.material[i]=0;rev.direction=h;
   }
  }else if(t==5 && j>=0&&v>=0){
   if(1<=a&&a<=4&&b==9&&c==0){
    match=true;out.material[i]=10;out.material[j]=0;out.material[v]=a+4;
   }else if(a==10&&!b&&id(c)){
    match=true;out.material[i]=c-4;out.material[j]=9;out.material[v]=0;
   }
  }
  if(!match){check(base,k);return;}
  ++q.match;
  vector<int> core{i};if(j>=0)core.push_back(j);if(v>=0)core.push_back(v);
  std::set<int> ext;
  int exterior_arcs=0;
  for(int h:core){
   if(mat(base.material[h])){assert(p<0);p=h;}
   for(int u=0;u<4;u++){
    int z=adj(h,u,L);if(z<0||std::count(core.begin(),core.end(),z))continue;
    ext.insert(z);++exterior_arcs;
   }
  }
  if(exterior_arcs!=int(ext.size())){
   assert(t==5&&opposite(d/4)!=d%4&&exterior_arcs==int(ext.size())+1);++shared;
  }
  // Delta E and K are sums of unary functions over DISTINCT exterior
  // coordinates. Each nonempty color tested at each exterior coordinate.
  for(int z:ext)for(int s=1;s<=10;s++){
   base.material[z]=out.material[z]=s;
   check(base,k,&out,rev);++q.exterior;
   base.material[z]=out.material[z]=0;
  }
  vector<int> dirs;
  if(p>=0)for(int u=0;u<4;u++)if(ext.count(adj(p,u,L)))dirs.push_back(u);
  int n=dirs.size();
  q.raw+=powi(10,n)*powi(11,ext.size());
  for(int word=0;word<(1<<(2*n));word++){
   int used=0,active=0;bool legal=true,yes=true;
   auto x=base,y=out;
   for(int h=0;h<n;h++){
    int port=((word>>(2*h))&3)-1,u=dirs[h];if(port<0)continue;
    assert(p>=0 && adj(p,u,L)>=0);
    if(u==face(base.material[p])||port>=cap(m,base.material[p])||(used>>port&1))legal=false;
    if(u==face(out.material[p])||port>=cap(m,out.material[p]))yes=false;
    active++;used|=1<<port;
    x.material.at(adj(p,u,L))=y.material.at(adj(p,u,L))=5+u;
    put(x,p,u,port,0);put(y,p,u,port,0);
   }
   assert(valid_state(l,x,model)==legal);
   if(!legal)continue;
   U mass=powi(H,active)*powi(11,int(ext.size())-active);
   q.legal+=mass;if(yes)q.yes+=mass;
   if(t==2||t==3){
    assert(yes==!(m==0&&id(a)&&(used&4)));
    if(m==0&&a<=4)assert(yes&&!(used&4)&&cap(m,out.material[i])==3);
    if(m!=0)assert(yes&&cap(m,out.material[i])==cap(m,a));
   }
   if(t==0||t==4||t==5)assert(yes==!used);
   check(x,k,yes?&y:nullptr,rev);
  }
 }
 void cores(){
  for(int i=0;i<l.N;i++){
   for(int t=0;t<=5;t++)for(int d=0;d<(t==2?1:t==4?7:t==5?16:4);d++){
    if(t==5&&d/4==d%4)continue;
    int j=t==0||t==3?adj(i,d,L):t==5?adj(i,d/4,L):-1,v=t==5?adj(i,d%4,L):-1;
    for(int a=0;a<11;a++)for(int b=0;b<(j>=0?11:1);b++)for(int c=0;c<(v>=0?11:1);c++)
     one({t,i,d,0},j,v,a,b,c);
   }
   for(int a=0;a<11;a++){
    auto x=zero;x.material[i]=a;check(x,{7,i,0,0});
    for(int d=0;d<4;d++)if(adj(i,d,L)<0)for(int u=0;u<9;u++){
     ++r[6].core;check(x,{6,i,d,u});
    }
   }
  }
 }
 // Slot 6: enumerate every legal external spoke word BEFORE grouping
 // by its exact 3-bit used-mask. The pivotal edge is handled separately.
 struct Side {int s,mask;U mass;int word;};
 vector<Side> profiles(int i,int avoid) {
  vector<Side> ans;
  for(int s=0;s<=10;s++){
   std::map<int,Side> all;
   for(int w=0;w<256;w++){
    int mask=0;U mass=1;
    for(int d=0;d<4;d++){
     int a=((w>>(2*d))&3)-1;
     if(d==avoid||adj(i,d,L)<0){if(a>=0)mass=0;continue;}
     if(a<0){mass*=11;continue;}
     if(d==face(s)||a>=cap(m,s)||(mask>>a&1))mass=0;
     mask|=1<<a;mass*=H;
    }
    if(!mass)continue;
    auto& v=all.emplace(mask,Side{s,mask,0,w}).first->second;
    v.mass+=mass;
   }
   for(auto h:all)ans.push_back(h.second);
  }
  return ans;
 }
 void make(MicroState& x,int i,Side a){
  x.material[i]=a.s;
  for(int d=0;d<4;d++){
   int p=((a.word>>(2*d))&3)-1;if(p<0)continue;
   int j=adj(i,d,L);assert(j>=0&&x.material[j]==0);
   x.material[j]=5+d;put(x,i,d,p,0);
  }
 }
 void doubles(){
  Row& q=r[6];
  for(auto e:l.edges){
   int i=e.i,j=e.j,d=e.direction,o=opposite(d);
   std::set<int> leaves;
   for(int h:{i,j})for(int u=0;u<4;u++){
    int z=adj(h,u,L);if(z>=0&&z!=i&&z!=j)assert(leaves.insert(z).second);
   }
   q.core+=121*18;q.match+=36*18;
   q.raw+=U(121)*18*10*powi(110,leaves.size());
   auto left=profiles(i,d),right=profiles(j,o);
   for(auto a:left)for(auto b:right){
    bool can=touch(a.s,b.s,d);
    U mass=a.mass*b.mass;
    auto x=zero;make(x,i,a);make(x,j,b);
    for(int f=-1;f<9;f++){
     auto allowed=[&](int h){
      return can&&h/3<cap(m,a.s)&&h%3<cap(m,b.s)
       &&!(a.mask>>(h/3)&1)&&!(b.mask>>(h%3)&1);
     };
     if(f>=0){
      if(!allowed(f))continue;
      x.edge_slots[e.id]=SitePair{f/3,f%3};
     }
     assert(valid_state(l,x,model));
     q.legal+=18*mass;
     ++full;
     if(can&&pc(a.mask)>=2&&pc(b.mask)>=2)++two_sides;
     for(int h=0;h<9;h++){
      Key06 k{6,i,d,h},kr{6,j,o,3*(h%3)+h/3};
      if(f<0?allowed(h):h==f){
       auto y=x;
       if(f<0){y.edge_slots[e.id]=SitePair{h/3,h%3};birth+=2*mass;}
       else{y.edge_slots[e.id].reset();death+=2*mass;}
       q.yes+=2*mass;
       check(x,k,&y,k);check(x,kr,&y,kr);
      }else{
       check(x,k);check(x,kr);
      }
     }
    }
   }
  }
  assert(birth==death&&birth+death==q.yes&&two_sides);
 }
 void report(){
  assert(single_ok<=single_raw&&a2busy==2*a2free&&shared);
  if(m==0)assert(p3bad&&a3&&a2free);
  for(int t=0;t<8;t++){
   auto& q=r[t];
   assert(q.raw>=q.legal&&q.legal>=q.yes&&q.native_yes==q.back);
   std::cout<<L<<' '<<m<<' '<<t<<' '<<q.core<<' '<<q.match<<' '<<q.raw<<' '<<q.legal<<' '
    <<q.raw-q.legal<<' '<<q.yes<<' '<<q.legal-q.yes<<' '<<q.tried<<' '<<q.native_yes<<' '
    <<q.back<<' '<<q.exterior<<'\n';
  }
  std::cout<<"star "<<L<<' '<<m<<' '<<single_raw<<' '<<single_ok<<' '<<single_raw-single_ok<<' '
   <<atom<<' '<<atom_ok<<' '<<star<<' '<<star_ok<<' '<<p3bad<<' '<<a3<<' '<<a2free<<' '
   <<a2busy<<' '<<full<<' '<<two_sides<<' '<<shared<<' '<<birth<<' '<<death<<' '
   <<std::setprecision(17)<<ldb<<std::endl;
 }
};
int main(){
 std::cout<<"# L m slot core syntax raw legal illegal yes no native_calls native_yes reverse exterior\n"
          <<"# star L m raw legal illegal atom atom_ok words words_ok P3_bad_words A3 A2_free A2_busy double_profiles joint_deg2plus shared_cores births deaths max_ldb\n";
 for(int L:{3,8})for(int m=0;m<3;m++){
  Run c(L,m);c.primitives();c.cores();c.doubles();c.report();
 }
}

