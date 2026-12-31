// Deterministic native slot-3 wiring smoke; no random draw, clock or bath admission.
// Build from repo root: g++ -std=c++17 -O2 -Wall -Wextra
//   experiments/sandbox/s1-rate-fixture/native_pair.cpp -o /tmp/yuan-s1-pair
// Run /tmp/yuan-s1-pair. Frozen acceptance: both 8x8, 32x32, two bath modes;
// native slot-3 forward and reverse conserve stocks, retain all non-endpoints
// and edges; exact round-trip, stable spectator pool, and native LDB ratio.
// No candidate catalytic multiplier is enabled.
#include "../../r0/p1_capacity_p2/lhidden/events6.hpp"
#include <cmath>
#include <iostream>
#include <set>
#include <stdexcept>

using namespace lhidden;

void require(bool c, const char* why) {
    if (!c) throw std::runtime_error(why);
}

std::array<int,2> inventory(const MicroState& x) {
    std::array<int,2> out{};
    for (const int s : x.material) {
        if (is_material(s)) ++out[0];
        if (s == 9 || s == 10) ++out[1];
    }
    return out;
}

void check(const Lattice& l, Bath25 bath) {
    const int i=l.L+1, d=0, j=l.neighbor[i][d];
    require(j >= 0, "fixture lacks reaction pair");
    const Key06 key{3,i,d,0};
    MicroState world{};
    world.material.resize(l.N);
    world.edge_slots.resize(l.edges.size());
    world.material[i]=3; world.material[j]=9;
    std::set<int> outside;
    for (int k : {i,j}) for (int q : l.neighbor[k])
        if (q>=0 && q!=i && q!=j) outside.insert(q);
    require(outside.size()>=2, "spectator fixture");
    auto q=outside.begin();
    world.material[*q++]=5;  // nonempty spectator
    world.material[*q]=10;   // second distinct nonempty spectator
    const auto before=world;
    const auto f=propose(l,Model::A,world,key);
    require(f.valid && f.reverse==key, "native forward support");
    world=f.target; // wire the native successful proposal into sandbox state
    require(world.material[i]==7 && world.material[j]==10, "forward write");
    int changed=0;
    for (int k=0;k<l.N;++k) if (before.material[k]!=world.material[k]) ++changed;
    require(changed==2, "additional write");
    for (int k : outside) require(before.material[k]==world.material[k], "spectator write");
    require(before.edge_slots==world.edge_slots, "edge write");
    require(inventory(before)==inventory(world), "forward stock");
    const auto r=propose(l,Model::A,world,f.reverse);
    require(r.valid && r.reverse==key, "native reverse support");
    require(f.proposal_weight==r.proposal_weight && f.delta_energy==-r.delta_energy
            && f.delta_K==-r.delta_K && work06(before,f,bath)==0
            && work06(world,r,bath)==0, "reverse accounting");
    const double pf=probability06(l,before,f,bath), pr=probability06(l,world,r,bath);
    require(pf>0 && pr>0 &&
            std::abs(std::log(pf/pr)+z06(before,f,bath))<1e-12,
            "native reversible ratio");
    world=r.target;
    require(world.material==before.material && world.edge_slots==before.edge_slots,
            "reverse did not restore world");
    std::cout<<l.L<<"x"<<l.L<<" "<<(bath==Bath25::EQ?"EQ":"DRIVE")
             <<" changed="<<changed<<" spectators="<<outside.size()
             <<" dE="<<f.delta_energy<<" dK="<<f.delta_K<<" roundtrip=PASS\n";
}

int main() {
    for (int side : {8,32}) for (auto bath : {Bath25::EQ,Bath25::DRIVE})
        check(Lattice(side),bath);
}
