#include "events6.hpp"
#include <cmath>
#include <cstdint>
#include <functional>
#include <iostream>
using namespace lhidden;
using U=std::uint64_t;
int cap_ref(int m,int s) {return s<1||s>8?0:m==1?2:m==2?3:2+(s>=5);}
int ori_ref(int s) {return (s-1)%4;}
struct Counts {
 U legal=0,illegal=0,keys=0,pos[7]{},d2free=0,d2busy=0,d3A=0,d3P_invalid=0;
 double ldb=0;
};
Counts audit(int L,int where,int m) {
 Lattice l(L);
 const int center=where==0?0:where==1?1:L+1;
 const auto model=static_cast<Model>(m);
 Counts stats;
 MicroState x{std::vector<int>(l.N),std::vector<std::optional<SitePair>>(l.edges.size())};
 std::vector<int> dirs;
 for(int d=0;d<4;++d)if(l.neighbor[center][d]>=0)dirs.push_back(d);
 std::array<int,4> a,b; a.fill(-1);b.fill(-1);
 auto check=[&](Key06 k,int expected){
  auto e=propose(l,model,x,k);
  ++stats.keys;
  if(expected>=0)assert(e.valid==bool(expected));
  if(!e.valid)return e;
  ++stats.pos[k.slot];
  auto r=propose(l,model,e.target,e.reverse);
  assert(r.valid&&r.reverse==k&&same_state(r.target,x)&&r.proposal_weight==e.proposal_weight);
  assert(r.delta_energy==-e.delta_energy&&r.delta_K==-e.delta_K);
  for(auto bath:{Bath25::EQ,Bath25::DRIVE}){
   double err=std::abs(std::log(probability06(l,x,e,bath)/probability06(l,e.target,r,bath))+z06(x,e,bath));
   assert(err<1e-12);stats.ldb=std::max(stats.ldb,err);
  }
  if(k.slot<6)assert(e.target.edge_slots==x.edge_slots);
  return e;
 };
 auto inspect=[&]{
  const int s=x.material[center];int used=0,degrees=0;bool ok=true;
  for(int d:dirs)if(a[d]>=0){
   int j=l.neighbor[center][d],v=x.material[j];
   ++degrees;
   ok=ok&&a[d]<cap_ref(m,s)&&b[d]<cap_ref(m,v)&&!(used&(1<<a[d]));
   used|=1<<a[d];
  }
  assert(valid_state(l,x,model)==ok);
  if(!ok){++stats.illegal;if(m==0&&s<=4&&degrees==3)++stats.d3P_invalid;return;}
  ++stats.legal;
  bool flip=!(m==0&&s>=5&&(used&4));
  auto f=check({2,center,0,0},flip);
  if(f.valid)assert(f.target.material[center]==(s>=5?s-4:s+4));
  if(m==0&&s>=5&&degrees==2){if(used&4)++stats.d2busy;else ++stats.d2free;}
  if(m==0&&s>=5&&degrees==3){assert(!flip);++stats.d3A;}
  for(int d:dirs){
   int j=l.neighbor[center][d],opp=(d+2)%4,v=x.material[j],id=l.edge_at[center][d];
   auto f3=check({3,center,d,0},flip&&((s<5&&v==9)||(s>=5&&v==10)));
   if(f3.valid)assert(f3.target.material[j]==(s<5?10:9));
   bool contact_ref=cap_ref(m,v)&&ori_ref(s)!=d&&ori_ref(v)!=opp;
   for(int p=0;p<3;++p)for(int q=0;q<3;++q){
    bool expected=contact_ref&&p<cap_ref(m,s)&&q<cap_ref(m,v)&&
     (a[d]>=0?(a[d]==p&&b[d]==q):!(used&(1<<p)));
    auto lhs=check({6,center,d,3*p+q},expected);
    auto rhs=check({6,j,opp,3*q+p},expected);
    if(expected){
     assert(same_state(lhs.target,rhs.target));
     if(a[d]<0) {auto pr=lhs.target.edge_slots[id];assert(pr);
      const bool start=l.edges[id].i==center;
      assert(pr->at_i==(start?p:q)&&pr->at_j==(start?q:p));
     }else assert(!lhs.target.edge_slots[id]);
    }
   }
   check({0,center,d,0},-1);
   check({1,center,d,0},-1);
   for(int dd:dirs)if(d!=dd)check({5,center,4*d+dd,0},-1);
  }
  check({4,center,6,0},-1);
 };
 std::function<void(unsigned)> build=[&](unsigned k){
  if(k==dirs.size()){inspect();return;}
  int d=dirs[k],j=l.neighbor[center][d],id=l.edge_at[center][d];
  const int legal_orientation=d; // never the facing direction (d+2)%4
  const int blocked_orientation=(d+2)%4;
  for(int s:{0,9,10,1+legal_orientation,5+legal_orientation,1+blocked_orientation,5+blocked_orientation}){
   x.material[j]=s;a[d]=b[d]=-1;x.edge_slots[id].reset();build(k+1);
   if(s>=1&&s<=8&&ori_ref(s)!=blocked_orientation&&ori_ref(x.material[center])!=d)
    for(a[d]=0;a[d]<3;++a[d])for(b[d]=0;b[d]<3;++b[d]){
     const bool start=l.edges[id].i==center;
     x.edge_slots[id]=start?SitePair{a[d],b[d]}:SitePair{b[d],a[d]};
     build(k+1);
    }
  }
  a[d]=b[d]=-1;x.edge_slots[id].reset();x.material[j]=0;
 };
 for(int s=1;s<=8;++s){x.material[center]=s;build(0);}
 if(m==0&&where!=0){assert(stats.d2free&&stats.d2busy&&stats.d3A&&stats.d3P_invalid);}
 return stats;
}
int main(){
 std::cout<<"L,where,model,legal,illegal,keys,slot0,slot1,slot2,slot3,slot4,slot5,slot6,d2free,d2busy,d3A,d3P_invalid,maxLDB\n";
 for(int L:{3,8})for(int w=0;w<3;++w)for(int m=0;m<3;++m){
  auto c=audit(L,w,m);
  std::cout<<L<<','<<w<<','<<m<<','<<c.legal<<','<<c.illegal<<','<<c.keys;
  for(U n:c.pos)std::cout<<','<<n;
  std::cout<<','<<c.d2free<<','<<c.d2busy<<','<<c.d3A<<','<<c.d3P_invalid<<','<<c.ldb<<'\n'<<std::flush;
 }
}
