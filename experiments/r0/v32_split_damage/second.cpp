// Exact finite sums under the specified proposal weights. No random draws or sampled futures.
#include "zone.hpp"
#include <iomanip>

using Value = array<long double,2>;  // downstream births, downstream net
constexpr int degrees[] = {4,4,1,4,7,16,4,16};

long double weight(const KineticWorld& w,const RelEvent& e) {
    return e.q ? e.q*w.acceptance(e,w.law)/(64.L*8*84) : 0;
}

Value response(const KineticWorld& w,const Zone& z) {
    Value f{};
    for (int i : z.anchors) for (int a : {3,5,7}) for (int o=0;o<degrees[a];++o) {
        auto e=w.propose_rel(a,i,o);
        if (!e.q || !z.accepts(w,e)) continue;
        int sign=w.diff(e.site)[2];
        assert(abs(sign)==1);
        long double p=weight(w,e);
        if (a==7 && sign>0) f[0]+=p;
        f[1]+=sign*p;
    }
    return f;
}

struct Outcome {
    long double p=0;
    Value next{};
    int edge=-1, sign=0;
};

struct Arm {
    Value now{}, second{};
    vector<Outcome> table;
};

Arm evaluate(KineticWorld w,const Zone& z) {
    Arm out;
    out.now=response(w,z);
    assert(fabsl(out.now[0]-z.forward(w))<1e-14L);
    long double stay=1;
    for (int i=0;i<64;++i) for (int a=0;a<8;++a) for (int o=0;o<degrees[a];++o) {
        auto e=w.propose_rel(a,i,o);
        auto& item=out.table.emplace_back();
        if (!e.q) continue;
        item.p=weight(w,e);
        item.edge=e.bit;
        if (a==7) item.sign=w.diff(e.site)[2];
        // The future rate uses only sites, bits, bath and law. Swap in the
        // proposed configuration temporarily, without touching history ledgers.
        auto flip=[&](){
            for (int k=0;k<e.site.n;++k) swap(w.g[e.site.p[k]],e.site.v[k]);
            if (e.bit>=0) w.bits[e.bit]^=1;
        };
        flip();
        item.next=response(w,z);
        flip();
        stay-=item.p;
        for (int k=0;k<2;++k) out.second[k]+=item.p*item.next[k];
    }
    assert(0<=stay && stay<=1);
    for (int k=0;k<2;++k) out.second[k]+=stay*out.now[k];
    return out;
}

void decompose(const KineticWorld& w,int h,int edge,const Arm& kept,const Arm& cut,int sign) {
    // sign=+1 gives K-L. sign=-1 gives R-K. Shared keys cancel even when
    // their individual first-step events can change second-step opportunities.
    array<Value,5> pieces{};
    long double err=0;
    assert(kept.now==cut.now);
    int j=0;
    for (int i=0;i<64;++i) for (int a=0;a<8;++a) for (int o=0;o<degrees[a];++o,++j) {
        const auto& x=kept.table[j];
        const auto& y=cut.table[j];
        if (x.p && y.p) assert(x.next==y.next);
        if (x.p==y.p) continue;
        const auto& event=x.p ? x : y;
        int type=3; // loss of a site-change constraint
        if (a==6) type=4;
        if (a==7) {
            if (event.edge==edge) type=0;
            else {
                assert(adjacent(w,edge,event.edge) && x.p && y.p && x.sign==y.sign);
                type=event.sign>0 ? 1 : 2;
            }
        }
        for (int k=0;k<2;++k)
            pieces[type][k]+=sign*(x.p-y.p)*(event.next[k]-kept.now[k]);
    }
    assert(j==int(kept.table.size()) && j==int(cut.table.size()));
    for (int k=0;k<2;++k) {
        long double sum=0;
        for (auto part:pieces) sum+=part[k];
        auto full=sign*(kept.second[k]-cut.second[k]);
        err=fabsl(full-sum);
        assert(err<=1e-14L && pieces[4][k]==0);
        if (w.law==1) assert(pieces[1][k]==0 && pieces[2][k]==0);
        cout<<h<<','<<w.law<<','<<(sign==1?"KL":"RK")<<','<<(k==0?"birth":"net")
            <<','<<kept.now[k]<<','<<kept.second[k]<<','<<cut.second[k]<<','<<full;
        for (auto part:pieces) cout<<','<<part[k];
        cout<<','<<err<<'\n';
    }
}

int main() {
    cout<<setprecision(19);
    int h,b,d;
    string sites,bits;
    while (cin>>h>>b>>d>>sites>>bits) {
        // The constructor initializes the geometry. The RNG is never used.
        KineticWorld w(8,2,h>=8192,85000000+h);
        assert(sites.size()==64 && bits.size()==w.bits.size());
        for (int i=0;i<64;++i) w.g[i]=sites[i]=='a' ? 10 : sites[i]-'0';
        for (unsigned i=0;i<bits.size();++i) w.bits[i]=bits[i]-'0';
        assert(w.config()==sites && w.bitstr()==bits && w.bits[b] && w.bits[d]);
        Zone zone(w,b,d);
        for (int law : {1,2}) {
            w.law=law;
            auto keep=evaluate(w,zone);
            for (int removed : {b,d}) {
                w.bits[removed]=0;
                auto cut=evaluate(w,zone);
                w.bits[removed]=1;
                decompose(w,h,removed,keep,cut,removed==b ? 1 : -1);
            }
        }
    }
}
