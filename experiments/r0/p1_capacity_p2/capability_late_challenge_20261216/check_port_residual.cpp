#include "events6.hpp"
#include <cassert>
#include <cmath>
#include <iomanip>
#include <iostream>
using namespace lhidden;
int main(){
  const Lattice l(3);
  constexpr int y=3,x=4,z=5;
  MicroState parent;
  parent.material.assign(9,0);
  parent.edge_slots.resize(l.edges.size());
  parent.material[y]=2; parent.material[x]=6; parent.material[z]=2;
  const auto make=[&](const MicroState &s,Key06 key){
     const auto r=propose(l,Model::A,s,key);
     assert(r.valid && r.proposal_weight==21 && r.delta_energy==0 && r.delta_K==0);
     return r.target;
  };
  const auto left=make(make(parent,{6,y,0,2}),{6,x,0,0});
  const auto right=make(make(parent,{6,y,0,0}),{6,x,0,6});
  const auto postL=make(left,{6,y,0,2}), postR=make(right,{6,y,0,0});
  const auto offL=propose(l,Model::A,postL,{2,x,0,0}),offR=propose(l,Model::A,postR,{2,x,0,0});
  assert(offL.valid && offL.proposal_weight==756 && offL.delta_energy==-12 && offL.delta_K==0 && !offR.valid);
  assert(!propose(l,Model::A,left,{2,x,0,0}).valid && !propose(l,Model::A,right,{2,x,0,0}).valid);
  // Count (not sample) the two native anchors of the only first visible event.
  for(const auto& s:{left,right}){
     long long count=0;
     each_key06(l,[&](Key06 k){
       const auto v=propose(l,Model::A,s,k);
       if(v.valid && v.target.material==s.material &&
          v.target.edge_slots[l.edge_at[y][0]]==std::nullopt &&
          v.target.edge_slots[l.edge_at[x][0]]==s.edge_slots[l.edge_at[x][0]]){
         assert(v.delta_energy==0 && v.delta_K==0);
         count+=v.proposal_weight;
       }
     });
     assert(count==42);
  }
  long long D=denominator06(l);
  assert(D==54432 && D*D/(42*756)==93312 && D*D%(42*756)==0);

  // Smaller one-bond case: static sums over ideal keys test the exact
  // diagonal (no visible change) hazard; no calls to sample_key06.
  parent.material[z]=0;
  const auto fb=make(parent,{6,y,0,0}), sb=make(parent,{6,y,0,2});
  const auto close=[](long double a,long double b){assert(std::abs(a-b)<1e-12L);};
  for(auto bath:{Bath25::EQ,Bath25::DRIVE}){
     long double bq=0,fq=0;
     each_key06(l,[&](Key06 k){
        const auto v=propose(l,Model::A,parent,k);
        if(v.valid && v.target.material==parent.material &&
           v.target.edge_slots[l.edge_at[y][0]]){
          const auto q=v.proposal_weight*std::exp(-std::max(0.0,z06(parent,v,bath)));
          if(v.target.edge_slots[l.edge_at[y][0]]->at_j==2)bq+=q;
          else fq+=q;
        }
     });
     close(bq/(bq+fq),1.L/3);
     const auto stay=[&](const MicroState &s){
       long double p=1;
       each_key06(l,[&](Key06 k){
          const auto v=propose(l,Model::A,s,k);
          if(v.valid) {
            assert(v.target.material!=s.material || v.target.edge_slots!=s.edge_slots);
            p-=v.proposal_weight*std::exp(-std::max(0.0,z06(s,v,bath)))/D;
          }
       });
       return p;
     };
     const auto sf=stay(fb), ss=stay(sb);
     close(ss-sf,1.L/72);
     assert(sf>0 && ss<1);
     const auto h=[&](int k){
       const auto r=std::pow(ss/sf,k);
       return 2/(2+r)/72;
     };
     assert(h(0)>h(1) && h(1)>h(9));
     std::cout<<std::setprecision(14)<<"sf="<<sf<<" sb="<<ss<<" H(0,1,9)="<<h(0)<<","<<h(1)<<","<<h(9)<<"\n";
  }
  // A prescribed equal multiset of proposals, not a naturally sampled path.
  const Lattice m(2);
  MicroState t;
  t.material={6,2,0,0}; t.edge_slots.resize(m.edges.size());
  const auto xa=propose(m,Model::A,t,{6,0,0,0}), ya=propose(m,Model::A,t,{6,0,0,6});
  assert(xa.valid && ya.valid);
  for(auto bath:{Bath25::EQ,Bath25::DRIVE}){
    const auto prob=[&](const MicroState& s,const Event06& e){
      return e.valid?std::exp(-std::max(0.0,z06(s,e,bath))):0.0;
    };
    const auto initial=[&](MicroState s){
      for(auto k:{Key06{2,0,0,0},Key06{6,0,0,0},Key06{6,0,0,6}}){
        auto e=propose(m,Model::A,s,k);
        const auto a=prob(s,e); assert(a==0||a==1); if(a==1)s=e.target;
      }
      assert(!s.edge_slots[m.edge_at[0][0]]); return s;
    };
    const auto xf=initial(xa.target),yf=initial(ya.target);
    assert(xf.material[0]==2&&yf.material[0]==6);
    const auto tail=[&](const MicroState& s,int i,int j){
      long double out=0;
      const auto e=propose(m,Model::A,s,{2,i,0,0});
      const auto p=prob(s,e);
      for(int a=0;a<2;++a){
         const auto m1=a?p:1-p;if(m1==0)continue;
         const auto &x1=a?e.target:s;
         const auto e2=propose(m,Model::A,x1,{2,j,0,0});
         const auto q=prob(x1,e2);
         out+=m1*((1-q)*is_active(x1.material[1])+
              (q==0?0:q*is_active(e2.target.material[1])));
      }
      return out;
    };
    const long double r=std::exp(-0.6L);
    assert(std::abs(tail(yf,0,1)-tail(xf,0,1)+r*(1-r))<1e-12);
    assert(std::abs(tail(yf,1,0)-tail(xf,1,0)-(1-r))<1e-12);
    std::cout<<"same proposal multiset, conditional signed order effects "
      <<tail(yf,0,1)-tail(xf,0,1)<<" "<<tail(yf,1,0)-tail(xf,1,0)<<"\n";
  }
  std::cout<<"static left-edge-drop then center-off probability 1/93312 vs zero\n";
}
