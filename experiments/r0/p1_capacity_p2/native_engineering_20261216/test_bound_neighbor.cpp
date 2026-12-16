#include "lhidden/events6.hpp"
#include <iostream>
using namespace lhidden;
int tried=0,valid=0;
void check(const Lattice& l,Model m,const MicroState& x,Key06 k,bool expected){
    assert(valid_state(l,x,m));
    auto e=propose(l,m,x,k);++tried;
    assert(e.valid==expected);
    if(!e.valid)return;
    ++valid;
    auto r=propose(l,m,e.target,e.reverse);
    assert(r.valid&&r.reverse==k&&same_state(r.target,x));
    for(auto bath:{Bath25::EQ,Bath25::DRIVE})
      assert(std::abs(std::log(probability06(l,x,e,bath)/probability06(l,e.target,r,bath))+z06(x,e,bath))<1e-12);
    if(k.slot!=6)assert(e.target.edge_slots==x.edge_slots);
}
int main(){
 for(int L:{3,8})for(auto m:{Model::A,Model::A2,Model::A3}){
   Lattice l(L);int c=L+1,e=c+1,s=c+L,se=s+1,w=s-1;
   MicroState x{std::vector<int>(l.N),std::vector<std::optional<SitePair>>(l.edges.size())};
   int id=l.edge_at[s][0];
   // Active south neighbour linked to a node outside the centre's star.
   x.material[c]=10;x.material[s]=7;x.material[se]=2;
   check(l,m,x,{5,c,3,0},true); // (W,0,A), east=F position and south=material position
   check(l,m,x,{0,s,2,0},true);
   check(l,m,x,{1,s,0,0},true);
   x.edge_slots[id]=SitePair{0,0};
   check(l,m,x,{5,c,3,0},false);
   check(l,m,x,{0,s,2,0},false);
   check(l,m,x,{1,s,0,0},false);
   check(l,m,x,{1,s,3,0},true);
   // Third-site identity is tested at degree one; it need not be a trivalent node.
   x.material[c]=10;
   check(l,m,x,{3,s,1,0},true);
   if(m!=Model::A2){
     x.edge_slots[id]=SitePair{2,0};
     check(l,m,x,{2,s,0,0},m==Model::A3);
     check(l,m,x,{3,s,1,0},m==Model::A3);
   }
   // Same interaction material, geometry, and key, with edge toggled.
   x.edge_slots[id]=SitePair{0,0};x.material[s]=3;x.material[c]=9;
   auto bonded=propose(l,m,x,{3,s,1,0});
   check(l,m,x,{3,s,1,0},true);
   x.edge_slots[id].reset();
   auto free=propose(l,m,x,{3,s,1,0});
   check(l,m,x,{3,s,1,0},true);
   assert(bonded.delta_energy==free.delta_energy&&bonded.delta_K==free.delta_K);
   // This material-bearing P may instead react/move to its west vacancy in slot 5.
   check(l,m,x,{5,s,4*1+2,0},true);
   x.edge_slots[id]=SitePair{0,0};
   check(l,m,x,{5,s,4*1+2,0},false);
   // Test both anchors and all nine numbered site pairs on a new edge.
   x.material[c]=5;x.material[s]=7;
   for(int used=0;used<capacity(7,m);++used){
    x.edge_slots[id]=SitePair{used,0};
    for(int a=0;a<3;++a)for(int b=0;b<3;++b){
      bool expect=a<capacity(5,m)&&b<capacity(7,m)&&b!=used;
      check(l,m,x,{6,c,3,a*3+b},expect);
      check(l,m,x,{6,s,1,b*3+a},expect);
    }
   }
   assert(x.material[e]==0&&x.material[w]==0);
 }
 std::cout<<"linked_neighbour candidates="<<tried<<" legal="<<valid<<" PASS\n";
}
