// WATCH-0601 predeclared engineering smoke; no seed or random sampling.
// Build: g++ -std=c++17 -O2 -Wall -Wextra experiments/sandbox/s1-rate-fixture/native_clock.cpp -o /tmp/yuan-s1-clock
// Run: /tmp/yuan-s1-clock . Scope: 8x8 and 32x32 x EQ and DRIVE.
// Original slot 3 and one slot 4 exchange pair (F in/out), alpha=0.
// One clock tick per supplied proposal including illegal/rejected proposals.
// Fixture: common tape of eight keys and fixed acceptance draws, not measured dynamics.
// Pass: exact I/R/A statuses as specified in tape, each accepted move's
// LDB ratio and reverse state, each step's exchange/reaction ledger, one F
// in and out, and final restoration. No P2/G1/A1 evidence.
#include "../../r0/p1_capacity_p2/lhidden/events6.hpp"
#include <array>
#include <cmath>
#include <iostream>
#include <stdexcept>

namespace {
using namespace lhidden;
using Stock = std::array<int,4>;
using Mass = std::array<int,3>;
void need(bool ok, const char* what) { if (!ok) throw std::runtime_error(what); }
struct Ticket { Key06 key; double draw; char expected; };
struct Clock {
    int tick=0, net_conversion=0, gross_in=0, gross_out=0;
    Mass exchange{};
    Stock start;
    explicit Clock(const MicroState& x):start(counts25(x)){}
    char step(const Lattice& l, MicroState& x, Bath25 bath, Ticket t) {
        ++tick;
        auto e=propose(l,Model::A,x,t.key);
        char observed='I';
        if (e.valid) {
            const auto r=propose(l,Model::A,e.target,e.reverse);
            need(r.valid && r.reverse==t.key && r.target.material==x.material
                && r.target.edge_slots==x.edge_slots,"inverse write");
            need(e.proposal_weight==r.proposal_weight && e.delta_energy==-r.delta_energy
                && e.delta_K==-r.delta_K && work06(x,e,bath)==-work06(e.target,r,bath),
                "inverse accounts");
            const auto p=probability06(l,x,e,bath), pr=probability06(l,e.target,r,bath);
            need(p>0 && pr>0 && std::abs(std::log(p/pr)+z06(x,e,bath))<1e-12,"LDB");
            const auto acceptance=std::exp(-std::max(0.0,z06(x,e,bath)));
            observed=t.draw<acceptance?'A':'R'; // Given this ticket was proposed.
            if (observed=='A') {
                const int from=x.material[t.key.anchor], to=e.target.material[t.key.anchor];
                if (t.key.slot==3) net_conversion+=is_active(from)?-1:1;
                else {
                    need(t.key.slot==4 && ((from==0 && to==9)||(from==9 && to==0)),
                         "non-F exchange");
                    const int d=from==0?1:-1;
                    exchange[1]+=d;
                    gross_in+=d>0;
                    gross_out+=d<0;
                }
                x=std::move(e.target);
            }
        }
        need(observed==t.expected,"unexpected ticket result");
        const auto now=counts25(x);
        const Stock expected{start[0]+exchange[0], start[1]+exchange[1]-net_conversion,
            start[2]+exchange[2]+net_conversion, start[3]+net_conversion};
        need(now==expected,"per-ticket material ledger");
        return observed;
    }
};
void run(int side,Bath25 bath) {
    const Lattice l(side);
    const int i=side+1,j=l.neighbor[i][1];
    need(j>=0 && boundary25(l,j),"fixture boundary");
    MicroState x{};
    x.material.resize(l.N);
    x.edge_slots.resize(l.edges.size());
    x.material[i]=3;
    const auto initial=x;
    const Key06 f{3,i,1,0}, feed{4,j,4,0}, out{4,j,6,0}, wrong{4,i,4,0};
    const std::array<Ticket,8> tape{{
        {wrong,0,'I'}, {feed,0,'A'}, {feed,0,'I'}, {f,.99,'R'},
        {f,0,'A'}, {f,0,'A'}, {out,0,'A'}, {f,0,'I'}
    }};
    Clock clock(x);
    std::cout<<side<<"x"<<side<<" "<<(bath==Bath25::EQ?"EQ":"DRIVE")<<" statuses=";
    for (const auto& t:tape) std::cout<<clock.step(l,x,bath,t);
    need(clock.tick==8 && clock.gross_in==1 && clock.gross_out==1
        && clock.net_conversion==0 && clock.exchange==Mass{},"end ledger");
    need(x.material==initial.material && x.edge_slots==initial.edge_slots,"end state");
    std::cout<<" ticks="<<clock.tick<<" F-in="<<clock.gross_in
             <<" F-out="<<clock.gross_out<<" net-F="<<clock.exchange[1]
             <<" ledger=LDB=PASS\n";
}
}
int main() {
    for (const auto side:{8,32}) for (auto bath:{lhidden::Bath25::EQ,lhidden::Bath25::DRIVE})
        run(side,bath);
}
