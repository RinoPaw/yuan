#include "l8_reference.hpp"
#include "lhidden/events6.hpp"
#include <fstream>
#include <random>
#include <iomanip>
#include <sstream>
using namespace lh8;
using U=uint64_t;
namespace n = lhidden;
static const n::Lattice native_lattice(L);
static n::MicroState to_native(const State& old) {
  n::MicroState x;
  x.material.assign(old.s.begin(),old.s.end());
  x.edge_slots.resize(NB);
  for(int e=0;e<NB;++e) if(old.b[e]) {
    int k=old.b[e]-1;
    x.edge_slots[e]=n::SitePair{k/3,k%3};
  }
  return x;
}
static State from_native(const n::MicroState& x) {
  State a;
  for(int i=0;i<N;++i) a.s[i]=x.material[i];
  for(int e=0;e<NB;++e) if(x.edge_slots[e]) {
    auto p=*x.edge_slots[e];
    a.b[e]=1+3*p.at_i+p.at_j;
  }
  return a;
}
struct NativeObservation {
 I port=0,pair=0,legal=0,birth=0,ticks=0;
 array<I,8> dport{},dlegal{};
 static array<I,3> metrics(const n::MicroState& x,n::Model m) {
   array<int,N> free{};
   for(int i=0;i<N;++i)free[i]=n::capacity(x.material[i],m);
   for(auto e:native_lattice.edges)if(x.edge_slots[e.id]){--free[e.i];--free[e.j];}
   array<I,3> a{};
   for(auto e:native_lattice.edges)if(!x.edge_slots[e.id]){
     I p=I(free[e.i])*free[e.j];a[0]+=p;a[1]+=p>0;
     if(n::contact(x.material[e.i],x.material[e.j],e.direction)){
       I enumerate=0;
       for(auto ends:{std::pair<int,int>{e.i,e.j},std::pair<int,int>{e.j,e.i}})
         for(int u=0;u<9;++u)
           if(u/3<n::capacity(x.material[ends.first],m)&&u%3<n::capacity(x.material[ends.second],m)
              &&n::free06(native_lattice,x,ends.first,u/3)&&n::free06(native_lattice,x,ends.second,u%3))
             ++enumerate;
       assert(enumerate==2*p);a[2]+=p;
     }
   }
   return a;
 }
 void step(const array<I,3>& a){++ticks;port+=a[0];pair+=a[1];legal+=a[2];}
 void accepted(const array<I,3>& a,const array<I,3>& b,int slot,bool born){
   birth+=born;
   if(slot==2||slot==3||slot==5){dport[slot]+=b[0]-a[0];dlegal[slot]+=b[2]-a[2];}
 }
};
constexpr U START=2026121625ULL, OBS=2026121673ULL;
static U draw(mt19937_64& rng,U n){U t=-n%n,z;do{z=rng();}while(z<t);return z%n;}
static string hexstate(const State& s){string x;const char* h="0123456789abcdef";for(auto v:s.s)x+=h[v];for(auto v:s.b)x+=h[v];return x;}
static void mix(U& h,U v){for(int k=0;k<8;k++){h^=(v>>(8*k))&255;h*=1099511628211ULL;}}
static void snap(ostream& f,I t,const State& x,const Scan& s,const Ledger& b,U hash,const mt19937_64& rng){
 f<<t<<' '<<hexstate(x)<<' '<<s.E<<' '<<s.K<<' '<<s.B;for(I v:s.whole)f<<' '<<v;for(I v:s.inside)f<<' '<<v;
 for(I v:b.X)f<<' '<<v;for(I v:{b.C,b.S,b.W,b.Q,b.K,b.birth,b.death,b.accepted,b.tri_peak})f<<' '<<v;
 for(I v:b.cross2)f<<' '<<v;for(I v:b.reaction2)f<<' '<<v;for(I v:b.slot)f<<' '<<v;
 f<<' '<<hash<<' '<<rng<<'\n';
}
int main(int argc,char**argv){
 // Deliberately guarded: no run under the failed calibration unless separate engineering branch authorized.
 if(argc!=8||string(argv[1])!="--engineering-approved"){cerr<<"Usage: l8_run --engineering-approved model bath seed steps observer prefix\n";return 2;}
 int m=stoi(argv[2]),d=stoi(argv[3]),on=stoi(argv[6]);U seed=stoull(argv[4]);I steps=stoll(argv[5]);string pre=argv[7];
 assert(m>=0&&m<3&&d>=0&&d<=1&&on>=0&&on<=1);
 int arm=2*m+d;
 assert((steps==100000&&seed==OBS+arm)||(steps==1000000&&!on&&seed>=START+8*arm&&seed<START+8*(arm+1)));
 ofstream sf(pre+".physical");assert(sf);ofstream tr,of;if(steps==100000){tr.open(pre+".trace");assert(tr);}if(on){of.open(pre+".observer");assert(of);}
 mt19937_64 rng(seed);State x;auto init=scan(x,m),p=init;Ledger b;NativeObservation ob;
 auto native=to_native(x);auto model=static_cast<n::Model>(m);
 auto bath=d?n::Bath25::DRIVE:n::Bath25::EQ;
 for(int e=0;e<NB;++e){
  auto a=native_lattice.edges[e];assert(a.i==G.edge[e].i&&a.j==G.edge[e].j&&a.direction==G.edge[e].d);
 }
 array<I,3> om{};if(on)om=NativeObservation::metrics(native,model);
 U hash=1469598103934665603ULL;snap(sf,0,x,p,b,hash,rng);
 for(I t=1;t<=steps;t++){
  if(on)ob.step(om);
  const auto nk=n::sample_key06(native_lattice,rng);
  Key k{nk.slot,nk.anchor,nk.direction,nk.u};
  auto ne=n::propose(native_lattice,model,native,nk);
  auto e=propose(x,p,m,k);
  assert(ne.valid==bool(e));
  if(e){
   assert(from_native(ne.target)==e->y && ne.proposal_weight==e->q);
   assert(ne.reverse.slot==e->rev.slot && ne.reverse.anchor==e->rev.i &&
          ne.reverse.direction==e->rev.o && ne.reverse.u==e->rev.u);
   auto dd=sub(e->after.whole,p.whole);
   I w=k.slot==4?-20*dd[0]+(d?24:6)*dd[1]+(d?-12:6)*dd[2]:0;
   auto [de,dk]=local_delta(x,e->y);
   assert(ne.delta_energy==de && ne.delta_K==dk && n::work06(native,ne,bath)==w);
   auto z=n::z06(native,ne,bath);
   double u=(rng()>>11)*0x1.0p-53;
   if(u<exp(-max(0.,z))){
      auto nr=n::propose(native_lattice,model,ne.target,ne.reverse);
      assert(nr.valid&&nr.reverse==nk&&n::same_state(nr.target,native));
      auto rev=propose(e->y,e->after,m,e->rev);assert(rev&&rev->y==x&&rev->q==e->q);
      auto [c,r]=regional(x,e->y,k);auto [cr,rr]=regional(e->y,x,e->rev);
      for(int q=0;q<4;q++)assert(c[q]==-cr[q]&&r[q]==-rr[q]);
      b.update(x,p,*e,k,d);
      if(on){
        auto nm=NativeObservation::metrics(ne.target,model);
        ob.accepted(om,nm,k.slot,e->after.B>p.B); om=nm;
      }
      if(tr.is_open())tr<<t<<' '<<k.slot<<' '<<k.i<<' '<<k.o<<' '<<k.u<<'\n';
      native=std::move(ne.target);x=e->y;p=e->after;
      for(I v:{t,I(k.slot),I(k.i),I(k.o),I(k.u)})mix(hash,v);
      for(auto v:x.s)mix(hash,v);for(auto v:x.b)mix(hash,v);
   }
  }
  if(t%5000==0||t==steps){
    auto now=scan(x,m);assert(now.ok&&now.whole==p.whole&&now.inside==p.inside&&now.B==p.B&&now.E==p.E&&now.K==p.K);
    b.verify(init,now);snap(sf,t,x,now,b,hash,rng);
  }
 }
 if(on){of<<ob.ticks<<' '<<ob.port<<' '<<ob.pair<<' '<<ob.legal<<' '<<ob.birth;for(I v:ob.dport)of<<' '<<v;for(I v:ob.dlegal)of<<' '<<v;of<<'\n';}
 cout<<m<<' '<<d<<' '<<seed<<" accepted "<<b.accepted<<" births "<<b.birth<<" deaths "<<b.death<<" trio_peak "<<b.tri_peak<<" C "<<b.C<<" S "<<b.S<<" W "<<b.W<<" Q "<<b.Q<<" final "<<hexstate(x)<<'\n';
 return 0;
}
