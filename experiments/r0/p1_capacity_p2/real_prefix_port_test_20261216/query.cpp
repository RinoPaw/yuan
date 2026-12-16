#include "events6.hpp"
#include <cassert>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <string>
using namespace lhidden;
int fromhex(char c){ if(c>='0'&&c<='9') return c-'0';assert(c>='a'&&c<='f');return c-'a'+10;}
MicroState decode(const Lattice& l,const std::string& h){
 assert(int(h.size())==l.N+int(l.edges.size())); MicroState s;
 for(int i=0;i<l.N;i++)s.material.push_back(fromhex(h[i]));
 s.edge_slots.resize(l.edges.size());
 for(int i=0;i<int(l.edges.size());i++){int k=fromhex(h[l.N+i]);if(k){assert(k<=9);s.edge_slots[i]=SitePair{(k-1)/3,(k-1)%3};}}
 assert(valid_state(l,s,Model::A));return s;
}
bool pair_is(const MicroState& s,int e,SitePair a){return s.edge_slots[e] && s.edge_slots[e].value()==a;}
int main(){
 Lattice l(8);int t,sl,i,o,u;std::string pre,post;int n=0;
 const int e=l.edge_at[58][0];assert(e==107&&l.edges[e].i==58&&l.edges[e].j==59);
 const auto P=[&](const MicroState& s,Key06 k){return propose(l,Model::A,s,k);};
 const auto bath=Bath25::DRIVE;
 const auto rate=[&](const MicroState& s,const Event06& k){assert(k.valid);return std::exp(-std::max(0.,z06(s,k,bath)));};
 const auto keyline=[&](const char* label,const MicroState& s,Key06 k){
  const auto x=P(s,k);std::cout<<" "<<label<<"=";
  if(!x.valid){std::cout<<"illegal";return x;}
  std::cout<<x.proposal_weight<<","<<x.delta_energy<<","<<x.delta_K<<","<<work06(s,x,bath)<<","<<rate(s,x);
  return x;
 };
 std::cout<<std::setprecision(15);
 while(std::cin>>t>>sl>>i>>o>>u>>pre>>post) {
  ++n;auto s=decode(l,pre), after=decode(l,post);
  const Key06 observed{sl,i,o,u}, fuel{3,50,0,0}, loss{2,58,0,0};
  auto k=P(s,observed);assert(k.valid&&same_state(k.target,after));
  assert((t==170094&&sl==6&&pair_is(after,e,{2,1}))||(t==172356&&observed==fuel&&pair_is(s,e,{2,1})));
  auto bound=t==170094?after:s;
  const auto remove=P(bound,{6,58,0,7});
  assert(remove.valid&&!remove.target.edge_slots[e]);
  const auto mother=remove.target;
  if(t==170094)assert(same_state(mother,s));
  const auto a2=P(mother,{6,58,0,7});
  assert(a2.valid&&same_state(a2.target,bound));
  std::cout<<"tick="<<t;
  keyline("observed",s,observed);
  const auto baseLoss=keyline("third_reverse",bound,loss);
  const auto baseFuel=keyline("third_fuel",bound,fuel);
  assert(!baseLoss.valid);
  int valid=0;
  for(int port:{0,1}){
   auto ordinary=P(mother,{6,58,0,3*port+1});
   if(!ordinary.valid){std::cout<<" ordinary"<<port<<"=NA";continue;}
   valid++;
   const auto v=ordinary.target;
   assert(v.material==bound.material&&pair_is(v,e,{port,1}));
   for(int j=0;j<int(l.edges.size());j++)if(j!=e)assert(v.edge_slots[j]==bound.edge_slots[j]);
   assert(total_energy(l,v)==total_energy(l,bound)&&eligible_count(l,v)==eligible_count(l,bound));
   const auto inverse=P(v,ordinary.reverse);assert(inverse.valid&&same_state(inverse.target,mother));
   std::cout<<" ordinary"<<port<<"=legal";
   const auto ol=keyline("ordinary_reverse",v,loss), f=keyline("ordinary_fuel",v,fuel);
   if(f.valid!=baseFuel.valid)std::cout<<" DIRECT_SUPPORT_DIFFERENT";
   if(f.valid&&baseFuel.valid){
    assert(f.target.material==baseFuel.target.material);
    std::cout<<" direct_delta="<<rate(v,f)-rate(bound,baseFuel);
   }
   if(ol.valid)keyline("fuel_after_ordinary_reverse",ol.target,fuel);
  }
  std::cout<<" legal_alternates="<<valid<<"\n";
 }
 assert(n==2);
}
