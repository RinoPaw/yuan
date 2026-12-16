// Deterministic static support witness. No sampling, seed or generated trajectory.
#include <bits/stdc++.h>
#include "lhidden/events6.hpp"
namespace replay {
#include "replay.cpp"
}
namespace tape {
#ifndef RELAY_FILE
#define RELAY_FILE "relay.cpp"
#endif
#include RELAY_FILE
}
namespace n = lhidden;
using namespace std;
using namespace tape;

static const Key fixed_keys[] = {
    {4,0,1},{2,0,0},{4,1,4},{0,1,3},{4,1,1},{3,1,3},
    {2,0,0},{4,0,6},{4,2,4},{0,2,3},{4,2,1},{3,2,3}
};
static const n::Lattice lattice(8);
static n::MicroState lift(const State& x) {
    n::MicroState z;
    z.material.assign(x.s.begin(),x.s.end());
    z.edge_slots.resize(112);
    for(auto b:x.b)check(b==0,"nonempty bond");
    return z;
}
static void verify_model(int m) {
    lane=m?"A2":"A";
    State x; auto s=scan(x,m); Relay t{m,1};
    replay::model=m; replay::bath=1; replay::prefix=lane;
    replay::State a;auto stats=replay::inspect(a);replay::Ledger ledger;
    auto compare=[&](const State& p,const Scan& f,Key k,double u,bool want) {
        auto v=propose(p,f,m,k);
        auto y=lift(p);
        auto e=n::propose(lattice,n::Model(m),y,{k.slot,k.i,k.o,k.u});
        check(v && e.valid && e.proposal_weight>0 && e.proposal_weight==v->q,"invalid key");
        check(v->after.B==0 && n::same_state(lift(v->y),e.target),"target mismatch");
        auto d=sub(v->after.whole,f.whole);
        int work=k.slot==4?-20*d[0]+24*d[1]-12*d[2]:0;
        double xr=(v->after.E-f.E-work)/20.+(v->after.K-f.K)*log(2.);
        double xn=n::z06(y,e,n::Bath25::DRIVE);
        check(xn==xr && ((u<exp(-max(0.,xn)))==want),"accept mismatch");
        return *v;
    };
    tick=CUT-2;t.identity(x);
    for(auto k:fixed_keys) {
        ++tick;
        double coin=k.slot==3?.75:.0625;
        auto v=compare(x,s,k,coin,true);
        if(k.slot==3) {
            check(t.qualifying_key(x,k),"first with unique neighbor");
            int j=t.unique(x,k.i);
            check(j==k.i-1 && s.B==0,"donor");
            auto off=compare(x,s,Key{2,j,0},.0625,true);
            auto no=compare(off.y,off.after,k,coin,false);
            check(no.after.E-off.after.E==8 && v.after.E-s.E==-4,"energy");
            ++t.c.cand_prop;++t.c.cand_acc;
        }
        t.tally(x,s,v,k,coin);x=v.y;s=v.after;t.identity(x);
        replay::now=tick;replay::advance(a,stats,ledger,k.slot,k.i,k.o,k.u);
        check(equal(a.x.begin(),a.x.end(),x.s.begin()) && stats.E==s.E &&
            stats.K==s.K && stats.B==0 && ledger.birth==0,"standalone replay");
    }
    t.finish();
    check(t.c.entry==2&&t.c.old_exit_same_spell==1&&t.c.relays==1&&t.c.relays_dep==1&&
          t.c.z_postexit==1&&t.c.both_fresh==1&&ledger.C==2&&ledger.accepted==12,"relay");
    cout<<lane<<" PASS keys=12 B=0 K="<<s.K<<" net_F_to_W="<<ledger.C<<'\n';
}
int main()try{replay::setup();verify_model(1);verify_model(0);return 0;}
catch(const exception& e){cerr<<e.what()<<'\n';return 1;}
