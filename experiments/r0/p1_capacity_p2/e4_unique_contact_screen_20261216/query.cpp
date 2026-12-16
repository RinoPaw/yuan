#include "events6.hpp"
#include <cassert>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <set>
#include <string>
using namespace lhidden;
int fromhex(char c){if(c>='0'&&c<='9')return c-'0';assert(c>='a'&&c<='f');return c-'a'+10;}
MicroState decode(const Lattice& l,const std::string& h){
 assert(int(h.size())==l.N+int(l.edges.size()));MicroState s;
 for(int i=0;i<l.N;i++)s.material.push_back(fromhex(h[i]));
 s.edge_slots.resize(l.edges.size());
 for(int i=0;i<int(l.edges.size());i++){int k=fromhex(h[l.N+i]);if(k){assert(k<=9);s.edge_slots[i]=SitePair{(k-1)/3,(k-1)%3};}}
 assert(valid_state(l,s,Model::A));return s;
}
int main(){
 Lattice l(8);int tick,e,j,i,o,u;std::string pre,post;int seen=0,legal=0,mediated=0,surprises=0;std::set<int> distinct;
 const auto P=[&](const MicroState& s,Key06 k){return propose(l,Model::A,s,k);};
 const auto bath=Bath25::DRIVE;
 const auto rate=[&](const MicroState& s,const Event06& k){assert(k.valid);return std::exp(-std::max(0.,z06(s,k,bath)));};
 auto exact=[&](const MicroState&s,const Event06&f){return f.valid?rate(s,f):-1.;};
 std::cout<<std::setprecision(15);
 while(std::cin>>tick>>e>>j>>i>>o>>u>>pre>>post){
  ++seen;auto s=decode(l,pre),after=decode(l,post);
  const Key06 fuel{3,i,o,u},loss{2,j,0,0};
  const auto f=P(s,fuel);assert(f.valid&&same_state(f.target,after));
  const auto ed=l.edges.at(e);
  const bool left=ed.i==j;assert(left||ed.j==j);
  assert(s.edge_slots[e]);const auto ports=s.edge_slots[e].value();
  assert((left?ports.at_i:ports.at_j)==2 && i!=ed.i && i!=ed.j);
  int nc=0,vj=-1;
  for(int d=0;d<4;d++){
   int en=l.edge_at[i][d];if(en<0)continue;
   const auto z=l.edges[en];int k=z.i==i?z.j:z.i;
   if(is_active(s.material[k])&&contact(s.material[i],s.material[k],d)){++nc;vj=k;}
  }
  assert(nc==1&&vj==j);
  const auto drop=P(s,{6,ed.i,ed.direction,3*ports.at_i+ports.at_j});
  assert(drop.valid&&!drop.target.edge_slots[e]);
  const auto back=P(drop.target,drop.reverse);assert(back.valid&&same_state(back.target,s));
  auto oldloss=P(s,loss);
  int valid=0, count=0;
  std::cout<<"tick="<<tick<<" edge="<<e<<" held="<<j<<" target="<<i<<" thirdReverseLegal="<<oldloss.valid<<" baseDE="<<f.delta_energy<<" baseP="<<rate(s,f);
  if(oldloss.valid){++surprises;}
  for(int p:{0,1}){
    const int si=left?p:ports.at_i,sj=left?ports.at_j:p;
    const auto alt=P(drop.target,{6,ed.i,ed.direction,3*si+sj});
    if(!alt.valid){std::cout<<" p"<<p<<"=NA";continue;}
    ++valid;
    const auto& z=alt.target;assert(z.material==s.material&&total_energy(l,z)==total_energy(l,s)&&eligible_count(l,z)==eligible_count(l,s));
    for(int b=0;b<int(l.edges.size());b++)if(b!=e)assert(z.edge_slots[b]==s.edge_slots[b]);
    assert(z.edge_slots[e].value()==(SitePair{si,sj}));
    auto rev=P(z,alt.reverse);assert(rev.valid&&same_state(rev.target,drop.target));
    const auto d=P(z,loss),ff=P(z,fuel);
    if(ff.valid) assert(ff.target.material==f.target.material);
    const double p0=rate(s,f),p1=exact(z,ff);
    std::cout<<" p"<<p<<"=(reverse:"<<exact(z,d)<<",heldFuel:"<<p1;
    bool ok=false;
    if(d.valid){
     auto afterLoss=P(d.target,fuel);
     std::cout<<",lostDE:"<<(afterLoss.valid?std::to_string(afterLoss.delta_energy):"NA")<<",lostFuel:"<<exact(d.target,afterLoss);
     ok=afterLoss.valid&&f.proposal_weight==189&&ff.valid&&ff.proposal_weight==189&&afterLoss.proposal_weight==189&&f.delta_energy==-4&&afterLoss.delta_energy==8&&p0==1&&p1==1&&std::abs(rate(d.target,afterLoss)-std::exp(-.4))<1e-14&&!oldloss.valid;
     if(!ok)++surprises;
    }else ++surprises;
    count+=ok;std::cout<<",signature:"<<ok<<")";
  }
  if(valid)++legal;
  if(count){++mediated;distinct.insert(tick);}
  std::cout<<" legalAlts="<<valid<<"\n";
 }
 std::cout<<"sole_contact="<<seen<<" has_legal_swap="<<legal<<" with_mediated_signature="<<mediated<<" distinct_ticks="<<distinct.size()<<" signature_differences="<<surprises<<"\n";
}
