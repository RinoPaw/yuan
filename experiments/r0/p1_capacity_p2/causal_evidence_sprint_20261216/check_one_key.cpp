#include "events6.hpp"
#include <cassert>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <string>
using namespace lhidden;
int main() {
    // Four literal microstates, direct deterministic function queries only.
    // No driver, stream, sampler, model iteration, or seed.
    const Lattice l(3);
    constexpr int y=3, x=4, z=5, f=6;
    const int xz=l.edge_at[x][0], yx=l.edge_at[y][0];
    const auto literal = [&](int p, bool live, bool born) {
        MicroState s;
        s.material.assign(9,0); s.edge_slots.resize(l.edges.size());
        s.material[y]=born?6:2;
        s.material[x]=live?6:2;
        s.material[z]=2;
        s.material[f]=born?10:9;
        s.edge_slots[xz]=SitePair{p,0};
        return s;
    };
    const auto c2=literal(2,true,false), c0=literal(0,true,false),
               c0p=literal(0,false,false), c2p=literal(2,false,false);
    MicroState mother=c0;
    mother.edge_slots[xz].reset();
    assert(valid_state(l,mother,Model::A));
    const auto makeC2=propose(l,Model::A,mother,Key06{6,x,0,6});
    const auto makeC0=propose(l,Model::A,mother,Key06{6,x,0,0});
    assert(makeC2.valid && makeC0.valid);
    assert(makeC2.proposal_weight==makeC0.proposal_weight);
    assert(makeC2.delta_energy==0 && makeC0.delta_energy==0);
    assert(makeC2.delta_K==0 && makeC0.delta_K==0);
    assert(makeC2.target.material==c2.material && makeC0.target.material==c0.material);
    assert(makeC2.target.edge_slots==c2.edge_slots && makeC0.target.edge_slots==c0.edge_slots);
    std::cout << "same mother construction: C2=1 C0=1 weight=" << makeC2.proposal_weight << "\n";
    const Key06 loss{2,x,0,0}, produce{3,y,3,0}, use{6,y,0,7};
    const auto eC2=propose(l,Model::A,c2,loss), eC0=propose(l,Model::A,c0,loss);
    assert(valid_state(l,c2,Model::A) && valid_state(l,c0,Model::A));
    assert(valid_state(l,c0p,Model::A) && !valid_state(l,c2p,Model::A));
    assert(!eC2.valid && eC0.valid && eC0.target.material==c0p.material &&
           eC0.target.edge_slots==c0p.edge_slots);
    assert(eC0.delta_energy==-12 && eC0.delta_K==0 && z06(c0,eC0,Bath25::EQ)==-0.6);
    std::cout << "x loss: C2=" << eC2.valid << " C0=" << eC0.valid << "\n";
    double check[3]{};
    int n=0;
    for (const auto& s : {c2,c0,c0p}) {
        auto e=propose(l,Model::A,s,produce);
        assert(e.valid && e.proposal_weight==189 && e.delta_K==0);
        const bool a=is_active(s.material[x]);
        const auto born=literal(s.edge_slots[xz]->at_i,a,true);
        assert(e.target.material==born.material && e.target.edge_slots==born.edge_slots);
        assert(e.delta_energy==(a?-4:8));
        check[n++]=std::exp(-std::max(0.0,z06(s,e,Bath25::EQ)));
        assert(z06(s,e,Bath25::EQ)==z06(s,e,Bath25::DRIVE));
        const auto b=propose(l,Model::A,born,use);
        assert(b.valid && b.delta_energy==0 && b.delta_K==0);
        assert(b.target.edge_slots[yx].value()==(SitePair{2,1}));
        assert(work06(s,e,Bath25::EQ)==0 && work06(s,e,Bath25::DRIVE)==0);
        std::cout << "p=" << s.edge_slots[xz]->at_i << " x=" << s.material[x]
          << " birth_key_weight=" << e.proposal_weight
          << " delta_E=" << e.delta_energy << " delta_K=" << e.delta_K
          << " conditional_accept=" << std::setprecision(12) << check[n-1]
          << " later_use_key_valid=" << b.valid << "\n";
    }
    assert(check[0]==check[1] && check[1]==1.0 && std::abs(check[2]-std::exp(-0.4))<1e-12);
    // Red-team boundary witness: a competing exit, not a new birth key.
    MicroState retained; retained.material.assign(9,0); retained.edge_slots.resize(l.edges.size());
    constexpr int rx=3, ry=4, rf=0, rw=6;
    const int old=l.edge_at[rx][0];
    retained.material[rx]=3; retained.material[ry]=1;
    retained.material[rf]=9; retained.material[rw]=1;
    retained.edge_slots[old]=SitePair{0,0};
    MicroState deleted=retained; deleted.edge_slots[old].reset();
    const Key06 out{4,rx,6,0}, birth{3,rx,1,0}, later{6,rx,3,6};
    assert(valid_state(l,retained,Model::A) && valid_state(l,deleted,Model::A));
    const auto hold=propose(l,Model::A,retained,out);
    const auto leave=propose(l,Model::A,deleted,out);
    assert(!hold.valid && leave.valid && leave.target.material[rx]==0);
    assert(z06(deleted,leave,Bath25::EQ)<0 && z06(deleted,leave,Bath25::DRIVE)<0);
    const auto keptBirth=propose(l,Model::A,retained,birth);
    const auto noExitBirth=propose(l,Model::A,deleted,birth);
    const auto afterExit=propose(l,Model::A,leave.target,birth);
    assert(keptBirth.valid && noExitBirth.valid && !afterExit.valid);
    assert(keptBirth.target.material==noExitBirth.target.material);
    assert(keptBirth.delta_energy==8 && keptBirth.delta_energy==noExitBirth.delta_energy &&
           keptBirth.delta_K==0 && keptBirth.delta_K==noExitBirth.delta_K);
    assert(total_energy(l,deleted)==-34 && total_energy(l,leave.target)==0);
    assert(leave.delta_energy==34 && leave.delta_K==-2);
    assert(std::abs(z06(deleted,leave,Bath25::EQ)-(0.7-2*std::log(2.0)))<1e-12);
    const auto useKept=propose(l,Model::A,keptBirth.target,later);
    const auto useNoExit=propose(l,Model::A,noExitBirth.target,later);
    assert(useKept.valid && useNoExit.valid && useKept.target.material==useNoExit.target.material);
    assert(useKept.target.edge_slots[l.edge_at[rx][3]].value()==(SitePair{2,0}));
    assert(useNoExit.target.edge_slots[l.edge_at[rx][3]].value()==(SitePair{2,0}));
    std::cout << "exit witness: C arm exit=0 deleted arm exit=1; birth before exit in both=1, deleted after exit=0; same later productive-use key before any exit in both=1\n";
}
