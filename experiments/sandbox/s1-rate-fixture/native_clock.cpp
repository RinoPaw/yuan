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
#include <random>
#include <string_view>
#include <stdexcept>

namespace {
using namespace lhidden;
using Stock = std::array<int,4>;
using Mass = std::array<int,3>;
void need(bool ok, const char* what) { if (!ok) throw std::runtime_error(what); }
struct Ticket { Key06 key; double draw; char expected; };
int spectator(const Lattice& l,const MicroState& x,Key06 k) {
    const int i=k.anchor,j=l.neighbor[i][k.direction];
    for (const int v:{i,j}) for(const int q:l.neighbor[v])
        if (q>=0 && q!=i && q!=j && is_active(x.material[q])) return 1;
    return 0;
}
struct Clock {
    int tick=0, net_conversion=0, gross_in=0, gross_out=0;
    Mass exchange{};
    int enabled=0;
    Stock start;
    explicit Clock(const MicroState& x):start(counts25(x)){}
    char step(const Lattice& l, MicroState& x, Bath25 bath, Ticket t, bool paired=false, bool catalytic=false) {
        ++tick;
        auto e=propose(l,Model::A,x,t.key);
        char observed='I';
        // This sandbox only keeps paired channels P+F/A+W and F entry/exit.
        if (e.valid && t.key.slot==4 && x.material[t.key.anchor]!=0
            && x.material[t.key.anchor]!=9) e.valid=false;
        if (e.valid) {
            const auto r=propose(l,Model::A,e.target,e.reverse);
            need(r.valid && r.reverse==t.key && r.target.material==x.material
                && r.target.edge_slots==x.edge_slots,"inverse write");
            need(e.proposal_weight==r.proposal_weight && e.delta_energy==-r.delta_energy
                && e.delta_K==-r.delta_K && work06(x,e,bath)==-work06(e.target,r,bath),
                "inverse accounts");
            const auto p=probability06(l,x,e,bath), pr=probability06(l,e.target,r,bath);
            need(p>0 && pr>0 && std::abs(std::log(p/pr)+z06(x,e,bath))<1e-12,"LDB");
            const int c=paired && t.key.slot==3?spectator(l,x,t.key):0;
            const int cr=paired && t.key.slot==3?spectator(l,e.target,e.reverse):0;
            need(c==cr,"catalyst reversibility"); enabled+=c;
            const double scale=paired?(catalytic&&c?1.:0.5):1.;
            const double sr=paired?(catalytic&&cr?1.:0.5):1.;
            need(std::abs(std::log((p*scale)/(pr*sr))+z06(x,e,bath))<1e-12,"scaled LDB");
            const auto acceptance=scale*std::exp(-std::max(0.0,z06(x,e,bath)));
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
        need(t.expected==0 || observed==t.expected,"unexpected ticket result");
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

// WATCH-0621 prespecification: --smoke, alpha=0, 32768 tickets per arm,
// 8x8/32x32 x EQ/DRIVE. Native sample_key06, paired RNG streams across arms;
// non-selected slots are identity ticks. Only F entry/exit, any boundary site.
// Seed domain is std::seed_seq multivalue tagged "S1DEV" plus explicit lane,
// not the frozen formal scalar seeds. Shared initial inventory per scale.
// Pass: both dimensions and baths complete, per-step balance/accepted write
// and LDB checks remain in Clock::step; zero accepted of any event is reportable,
// not a gate; no statistical/flux claims. Keep fails; do not tune/resample.
// WATCH-0651 --catalyst: finite-clock, boundary-only paired smoke.
// Native proposal law, two virtual proposals per base interval; same draws and
// exposure for all arms. Below 'ticks' = 256*N = 128 base-equivalent/site.
// C=any active neighbor of either reaction endpoint, excluding both endpoints.
// Alpha ln2: slot3 accepted mass times (1+C)/2 vs control 1/2;
// slot4 both times 1/2. No other changes, no clipping.
// Same prespecified tagged seeds and initial states as WATCH-0621. Main readout
// (net conversion on-off)/N, secondary gross turnover and F exchange by arm.
// Pass engineering checks only: all kappa pairs preserve LDB, all tickets
// balance, same ticket exposure, some C=1 on two scales. No persistence claim.
// No extension/reseed if no consistent positive paired DRIVE net direction.
void smoke(int side,Bath25 bath,bool paired=false,bool catalytic=false) {
    const Lattice l(side);
    MicroState x{};
    x.material.resize(l.N);
    x.edge_slots.resize(l.edges.size());
    for (int row=1;row<side;row+=2) for (int col=0;col+1<side;col+=2) {
        x.material[row*side+col]=3;
        x.material[row*side+col+1]=9;
    }
    std::seed_seq key_seed{0x53314445u,0x56062100u,0u}, accept_seed{0x53314445u,0x56062100u,1u};
    std::mt19937_64 keys(key_seed), accepts(accept_seed);
    std::uniform_real_distribution<double> draw(0.,1.);
    Clock clock(x);
    std::array<int,4> results{}; // skipped, illegal, rejected, accepted
    int reaction=0, exchange=0;
    const int ticks=paired?256*l.N:32768;
    for (int t=0;t<ticks;++t) {
        auto k=sample_key06(l,keys);
        if (k.slot!=3 && (k.slot!=4 || (k.direction!=4 && k.direction!=6))) {
            k.slot=7;
            ++results[0];
        }
        const auto outcome=clock.step(l,x,bath,{k,draw(accepts),0},paired,catalytic);
        if(k.slot==7) need(outcome=='I',"empty tick changed state");
        else if(outcome=='I') ++results[1];
        else if(outcome=='R') ++results[2];
        else {
            ++results[3];
            if (k.slot==3) ++reaction; else ++exchange;
        }
    }
    need(clock.tick==ticks && results[0]+results[1]+results[2]+results[3]==clock.tick
         && reaction+exchange==results[3] && exchange==clock.gross_in+clock.gross_out,"smoke counts");
    std::cout<<side<<"x"<<side<<" "<<(bath==Bath25::EQ?"EQ":"DRIVE")
             <<" paired="<<paired<<" cat="<<catalytic<<" ticks="<<ticks<<" eligible-C1="<<clock.enabled
             <<" skipped="<<results[0]<<" illegal="<<results[1]<<" rejected="<<results[2]
             <<" accepted="<<results[3]<<" reaction="<<reaction<<" F-in="<<clock.gross_in
             <<" F-out="<<clock.gross_out<<" net-conversion="<<clock.net_conversion
             <<" ledger=LDB=PASS\n";
}
}
int main(int argc,char** argv) {
    const bool random=argc==2 && std::string_view(argv[1])=="--smoke";
    const bool paired=argc==2 && std::string_view(argv[1])=="--catalyst";
    need(argc==1 || random || paired,"usage: native_clock [--smoke|--catalyst]");
    for (const auto side:{8,32}) for (auto bath:{lhidden::Bath25::EQ,lhidden::Bath25::DRIVE})
        if (paired) { smoke(side,bath,true,false); smoke(side,bath,true,true); }
        else if (random) smoke(side,bath); else run(side,bath);
}
