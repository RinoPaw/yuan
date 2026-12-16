#include "events6.hpp"
#include <cassert>
#include <cmath>
#include <iomanip>
#include <iostream>
using namespace lhidden;

int main() {
    const Lattice l(3);
    constexpr int y=3,x=4,z=5,w=0,f=6;
    const int yx=l.edge_at[y][0], xz=l.edge_at[x][0], yw=l.edge_at[y][1];
    MicroState mother;
    mother.material.assign(9,0); mother.edge_slots.resize(l.edges.size());
    mother.material[y]=3; mother.material[x]=6; mother.material[z]=2;
    mother.material[w]=1; mother.material[f]=9;
    assert(valid_state(l,mother,Model::A));
    const auto make=[&](const Key06 &k,int edge,SitePair pair){
        auto e=propose(l,Model::A,mother,k);
        assert(e.valid && e.proposal_weight==21 && e.delta_energy==0 && e.delta_K==0);
        assert(e.target.material==mother.material && e.target.edge_slots[edge].value()==pair);
        return e.target;
    };
    const auto far=make({6,x,0,0},xz,{0,0}),
               c0=make({6,y,0,0},yx,{0,0}),
               c2=make({6,y,0,2},yx,{0,2});
    const Key06 out{4,y,6,0}, loss{2,x,0,0}, birth{3,y,3,0}, use{6,y,1,6};
    const double b=std::exp(-.4);
    const auto same=[](double a,double v){assert(std::abs(a-v)<1e-12);};
    for(auto bath:{Bath25::EQ,Bath25::DRIVE}){
        const auto acceptance=[&](const MicroState &s,const Event06 &e){
            assert(e.valid);
            return std::exp(-std::max(0.0,z06(s,e,bath)));
        };
        for (int a=0;a<4;++a){
            const auto &s = a==0?mother:a==1?far:a==2?c0:c2;
            assert(valid_state(l,s,Model::A));
            auto v=propose(l,Model::A,s,out), d=propose(l,Model::A,s,loss);
            assert(v.valid==(a<2) && d.valid==(a<3));
            if(v.valid){
                assert(v.delta_energy==34 && v.delta_K==-2 && v.target.material[y]==0);
                assert(work06(s,v,bath)==20);
                same(acceptance(s,v),1);
                assert(!propose(l,Model::A,v.target,birth).valid);
            }
            if(d.valid){
                assert(d.delta_energy==-12 && d.delta_K==0 && d.target.material[x]==2);
                assert(work06(s,d,bath)==0);
                same(acceptance(s,d),1);
            }
            for(bool inactive:{false,true}){
                if(inactive && !d.valid) continue;
                const auto &p=inactive?d.target:s;
                auto g=propose(l,Model::A,p,birth);
                assert(g.valid && g.proposal_weight==189 && g.delta_K==0);
                assert(g.delta_energy==(inactive?8:-4) && work06(p,g,bath)==0);
                assert(g.target.material[y]==7 && g.target.material[f]==10);
                same(acceptance(p,g),inactive?b:1);
                auto h=propose(l,Model::A,g.target,use);
                assert(h.valid && h.proposal_weight==21 && h.delta_energy==0 && h.delta_K==0);
                assert(work06(g.target,h,bath)==0);
                assert(h.target.edge_slots[yw].value()==(SitePair{0,2}));
                same(acceptance(g.target,h),1);
            }
        }
        const Key06 preempt{6,y,1,0};
        const auto occupied=propose(l,Model::A,far,preempt);
        assert(occupied.valid && !propose(l,Model::A,c0,preempt).valid);
        same(acceptance(far,occupied),1);
        const auto same_birth=propose(l,Model::A,occupied.target,birth);
        same(acceptance(occupied.target,same_birth),1);
        assert(!propose(l,Model::A,same_birth.target,use).valid);
        // Two stipulated lists of named queries. No drawn or generated keys.
        const auto suffix=[&](const MicroState &s){
            const auto p=propose(l,Model::A,s,birth);
            if(!p.valid) return 0.0;
            return acceptance(s,p)*acceptance(p.target,propose(l,Model::A,p.target,use));
        };
        for(bool exit_first:{false,true}){
            const Key06 first=exit_first?out:loss, second=exit_first?loss:out;
            const auto next=[&](const MicroState &s,const Key06 &k){
                const auto e=propose(l,Model::A,s,k);
                if(!e.valid) return s;
                same(acceptance(s,e),1);
                return e.target;
            };
            const auto a=next(far,first), d=next(c0,first), q=next(c2,first);
            if(exit_first) {
                assert(a.material[y]==0 && d.material[y]==3 && q.material[y]==3);
            } else {
                assert(a.material[x]==2 && d.material[x]==2 && q.material[x]==6);
            }
            same(suffix(next(a,second)),0);
            same(suffix(next(d,second)),b);
            same(suffix(next(q,second)),1);
        }
    }
    const double farW=(7*b+7)/15, c0W=(1+7*b+7)/15, c2W=1;
    same(c0W-farW,1./15);
    same(c2W-c0W,7*(1-b)/15);
    std::cout<<std::setprecision(15)<<"EQ/DRIVE exact named-key assertions passed; ideal prescribed-stratum W "
       <<farW<<" "<<c0W<<" "<<c2W<<" contrasts "<<c0W-farW<<" "<<c2W-c0W<<"\n"<<"Both prescribed two-key orders give 0, exp(-0.4), 1 with different first split tags; early ordinary bond can block only later use\n";
}
