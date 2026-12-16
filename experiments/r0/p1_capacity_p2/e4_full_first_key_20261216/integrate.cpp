#include "events6.hpp"
#include <array>
#include <cassert>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <string>
using namespace lhidden;
int hx(char c){ if(c>='0'&&c<='9')return c-'0';assert(c>='a'&&c<='f');return c-'a'+10;}
MicroState decode(const Lattice& l,const std::string& h){
 assert(int(h.size())==l.N+int(l.edges.size()));MicroState s;
 for(int i=0;i<l.N;i++)s.material.push_back(hx(h[i]));
 s.edge_slots.resize(l.edges.size());
 for(int i=0;i<int(l.edges.size());i++){int k=hx(h[l.N+i]);if(k){assert(k<=9);s.edge_slots[i]=SitePair{(k-1)/3,(k-1)%3};}}
 assert(valid_state(l,s,Model::A));return s;
}
int main(){
 Lattice l(8); int tick,e,j,i,o,u;std::string pre,post;
 assert(bool(std::cin>>tick>>e>>j>>i>>o>>u>>pre>>post));
 assert(tick==381133&&e==59&&j==39&&i==47);
 auto A=decode(l,pre), observed=decode(l,post);
 const auto E=l.edges.at(e);const bool left=E.i==j;
 assert(left||E.j==j);const auto ports=A.edge_slots[e].value();
 assert((left?ports.at_i:ports.at_j)==2);
 auto q=[&](const MicroState& m,Key06 k){return propose(l,Model::A,m,k);};
 const Key06 fuel{3,i,o,u};auto f=q(A,fuel);assert(f.valid&&same_state(f.target,observed));
 const int fe=l.edge_at[i][o];assert(fe>=0);const auto bound=l.edges[fe];const int k=(bound.i==i?bound.j:bound.i);
 const auto drop=q(A,{6,E.i,E.direction,3*ports.at_i+ports.at_j});assert(drop.valid);
 const auto repl=q(drop.target,{6,E.i,E.direction,3*(left?1:ports.at_i)+(left?ports.at_j:1)});
 assert(repl.valid);auto B=repl.target;
 assert(B.material==A.material&&total_energy(l,B)==total_energy(l,A)&&eligible_count(l,B)==eligible_count(l,A));
 for(int a=0;a<int(l.edges.size());a++)if(a!=e)assert(A.edge_slots[a]==B.edge_slots[a]);
 assert(same_state(q(B,repl.reverse).target,drop.target));
 auto accept=[&](const MicroState& s,const Event06& v){
  return v.valid?std::exp(-std::max(0.0,z06(s,v,Bath25::DRIVE))):0.;
 };
 // For this positive slot-3 event, one first key cannot replace an initially occupied P or F
 // with a different instance of the same type at that cell. Retaining both types retains the pair.
 auto response=[&](const MicroState& s){
   const bool present=is_material(s.material[i])&&!is_active(s.material[i])&&s.material[k]==9;
   return std::pair<double,double>{present?accept(s,q(s,fuel)):0.,present?1.:0.};
 };
 auto a0=response(A), b0=response(B);assert(a0==b0&&a0.first==1&&a0.second==1);
 long double pa=0,pb=0,availA=0,availB=0,guard=0,other=0,expected=0;
 std::array<long double,8> dslot{}; int keys=0,sig=0,nother=0,nguard=0;long long mass=0;
 std::cout<<std::setprecision(17);
 each_key06(l,[&](Key06 v){
   ++keys; const long long weight=v.slot==7?756:weights06[v.slot];mass+=weight;
   const long double w=(long double)weight/denominator06(l);
   auto ea=q(A,v),eb=q(B,v); if(ea.valid)assert(ea.proposal_weight==weight);if(eb.valid)assert(eb.proposal_weight==weight);
   const double aa=accept(A,ea),bb=accept(B,eb);
   auto ar=ea.valid?response(ea.target):a0,br=eb.valid?response(eb.target):b0;
   const long double ga=w*aa*(ar.first-a0.first),gb=w*bb*(br.first-b0.first),d=ga-gb;
   pa+=ga;pb+=gb;availA+=w*aa*(ar.second-a0.second);availB+=w*bb*(br.second-b0.second);dslot[v.slot]+=d;
   const bool reverse=!ea.valid&&eb.valid&&v.anchor==j&&(v.slot==2||v.slot==3)&&is_material(eb.target.material[j])&&!is_active(eb.target.material[j]);
   if(reverse){
     ++nguard;guard+=d;
     if(br.second==1.)expected+=w*bb*(1-std::exp(-.4));
   }else{other+=d;if(std::abs(d)>1e-14)++nother;}
   if(std::abs(d)>1e-14){++sig;std::cout<<"difference "<<v.slot<<" "<<v.anchor<<" "<<v.direction<<" "<<v.u<<" pA1 "<<aa<<" pB1 "<<bb<<" gA "<<ar.first<<" gB "<<br.first<<" delta "<<d<<" guard "<<reverse<<"\n";}
 });
 assert(keys==4416&&mass==denominator06(l));
 std::cout<<"keys "<<keys<<" weight_sum "<<mass<<" different_contributions "<<sig<<" guard_keys "<<nguard<<" other_nonzero_keys "<<nother<<"\n";
 std::cout<<"forced_second_A "<<1+pa<<" forced_second_B "<<1+pb<<" delta "<<pa-pb<<"\n";
 std::cout<<"pair_present_A "<<1+availA<<" pair_present_B "<<1+availB<<"\n";
 std::cout<<"guard "<<guard<<" other "<<other<<" analytic_guard_prediction "<<expected<<"\n";
 std::cout<<"slot_delta";for(auto v:dslot)std::cout<<" "<<v;std::cout<<"\n";
 const bool agrees=(std::abs(other)<1e-12&&std::abs((pa-pb)-expected)<1e-12&&nother==0);
 std::cout<<"pure_guard_null "<<(agrees?"MATCH":"DIFF")<<"\n";
}
