// P2-1 deterministic L2 audit. No sampling, trajectories, seed access or model edits.
// Compile with -Ipath/to/lhidden and run one model per invocation; stdout is binary.
#include "events6.hpp"
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <limits>
#include <string>

using namespace lhidden;
using U32=std::uint32_t;
using U16=std::uint16_t;
using I8=std::int8_t;
using N=std::uint64_t;
using D2=std::array<double,2>;
using I2=std::array<int,2>;
constexpr Bath25 baths[2]={Bath25::EQ,Bath25::DRIVE};
constexpr int D=24192;
constexpr int attempt[8]={189,189,756,189,108,63,21,756}; // slot 7: self only
static U32 current;
static int channel=-1;
#define REQUIRE(expr) do { if(!(expr)) { std::cerr << "FAIL " #expr " x=" << current << " key=" << channel << " line=" << __LINE__ << '\n'; std::exit(2); } } while(0)

// Legal-only records sorted by (x,key). All other keys in *.keys must self-loop.
// Python ABI <IIHHHbbbbbbbbbbdddd on little-endian, binary64.
// dB is net |B|, sign6 independently reads the actual toggled edge at the source.
struct Record {
    U32 x,y;
    U16 key,inv,q;
    I8 dE,dK,dM,dF,dW,dA,dB,workEQ,workDR,sign6;
    double accEQ,accDR,pEQ,pDR;
};
static_assert(sizeof(Record)==56 && offsetof(Record,accEQ)==24 &&
              std::numeric_limits<double>::is_iec559 && sizeof(double)==8);
static I8 small(int t) { REQUIRE(t>=-128 && t<=127); return I8(t); }
static U16 id(Key06 k) {
    REQUIRE(k.anchor>=0 && k.anchor<4 && k.slot>=0 && k.slot<8 &&
            k.direction>=0 && k.direction<16 && k.u>=0 && k.u<9);
    return U16((k.anchor<<11)|(k.slot<<8)|(k.direction<<4)|k.u);
}
static U32 encode(const MicroState& x) {
    U32 w=0;
    for(int i=0;i<4;++i) {
        w |= U32(x.material[i])<<(4*i);
        if(const auto p=x.edge_slots[i]) w |= U32(1+3*p->at_i+p->at_j)<<(16+4*i);
    }
    return w;
}
static void decode(U32 w,MicroState& x) {
    for(int i=0;i<4;++i) {
        x.material[i]=(w>>(4*i))&15;
        int c=(w>>(16+4*i))&15;
        if(c) x.edge_slots[i]=SitePair{(c-1)/3,(c-1)%3};
        else x.edge_slots[i].reset();
    }
}
static int bonds(const MicroState& x) {
    int n=0;
    for(auto& p:x.edge_slots) n+=bool(p);
    return n;
}
// Try every absent/pair nibble; illegal prefixes cannot be repaired by adding edges.
static void suffix(const Lattice& l,Model m,MicroState& x,int i,
                   std::vector<U32>& states,std::array<bool,16>& masks,int mask) {
    if(i==4) { states.push_back(encode(x)); masks[mask]=true; return; }
    REQUIRE(!x.edge_slots[i]);
    suffix(l,m,x,i+1,states,masks,mask);
    for(int u=0;u<9;++u) {
        x.edge_slots[i]=SitePair{u/3,u%3};
        if(legal25(l,m,x)) suffix(l,m,x,i+1,states,masks,mask|(1<<i));
    }
    x.edge_slots[i].reset();
}
template<class T> static void save(const std::string& path,const std::vector<T>& data) {
    std::ofstream f(path,std::ios::binary);
    f.write(reinterpret_cast<const char*>(data.data()),std::streamsize(data.size()*sizeof(T)));
    f.close(); REQUIRE(f.good());
}
// A rooted spanning tree in the undirected multigraph. Each step strictly
// decreases the encoded state: drop first bond from canonical i, else deactivate
// first A, else remove first occupant at boundary. Parallel anchor is a chord.
static Key06 parent(const Lattice& l,const MicroState& x) {
    for(auto b:l.edges) if(auto p=x.edge_slots[b.id])
        return {6,b.i,b.direction,3*p->at_i+p->at_j};
    for(int i=0;i<4;++i) if(is_active(x.material[i])) return {2,i,0,0};
    for(int i=0;i<4;++i) if(x.material[i]) return {4,i,6,0};
    return {7,0,0,0};
}
struct Path { D2 log{}; I2 work{}; int length=0; };
int main(int argc,char** argv) {
    std::ios::sync_with_stdio(false);
    U32 one=1; REQUIRE(*reinterpret_cast<unsigned char*>(&one)==1);
    REQUIRE(argc==2);
    const std::string tag=argv[1];
    REQUIRE(tag=="A" || tag=="A2" || tag=="A3");
    const Model m=tag=="A"?Model::A:(tag=="A2"?Model::A2:Model::A3);
    const Lattice l(2);
    REQUIRE(l.N==4 && l.edges.size()==4 && denominator06(l)==D);
    const int edge_ids[]={1,2,13,23};
    for(auto b:l.edges) REQUIRE(10*b.i+b.j==edge_ids[b.id]);
    std::vector<Key06> keys;
    each_key06(l,[&](Key06 k){keys.push_back(k);});
    std::sort(keys.begin(),keys.end(),[](Key06 a,Key06 b){return id(a)<id(b);});
    std::vector<U16> ids;
    int qtotal=0;
    for(auto k:keys) {
        REQUIRE(ids.empty() || ids.back()<id(k));
        ids.push_back(id(k)); qtotal+=attempt[k.slot];
    }
    REQUIRE(ids.size()==276 && qtotal==D);
    save(tag+".keys",ids);
    MicroState x; x.material.resize(4); x.edge_slots.resize(4);
    std::vector<U32> states;
    int macro=0;
    for(int grid=0;grid<14641;++grid) {
        int t=grid;
        for(int& s:x.material) { s=t%11; t/=11; }
        std::array<bool,16> masks{};
        suffix(l,m,x,0,states,masks,0);
        macro+=int(std::count(masks.begin(),masks.end(),true));
    }
    std::sort(states.begin(),states.end());
    REQUIRE(states.front()==0 && std::adjacent_find(states.begin(),states.end())==states.end());
    REQUIRE(macro==43553 && states.size()==(tag=="A"?679127u:(tag=="A2"?217457u:1801825u)));
    save(tag+".states",states);
    // Compact direct directory by upper 16 bits, then binary search within a slice.
    std::vector<std::size_t> start(65537);
    for(auto w:states) ++start[1+(w>>16)];
    for(std::size_t j=1;j<start.size();++j) start[j]+=start[j-1];
    auto index=[&](U32 w) {
        auto h=w>>16;
        auto last=states.begin()+start[h+1];
        auto it=std::lower_bound(states.begin()+start[h],last,w);
        REQUIRE(it!=last && *it==w);
        return std::size_t(it-states.begin());
    };
    std::vector<Path> tree(states.size());
    std::array<N,8> slots{};
    N valid=0,invalid=0,parents=0,chords=0,unit_cycles=0,birth=0,death=0;
    D2 ldb{},row{},aff{},minself{1.,1.};
    int qmax=0,depth=0;
    for(std::size_t j=0;j<states.size();++j) {
        current=states[j]; channel=-1; decode(current,x);
        REQUIRE(legal25(l,m,x) && encode(x)==current);
        const auto cx=counts25(x);
        const int E=total_energy(l,x),K=eligible_count(l,x),B=bonds(x);
        auto pk=parent(l,x);
        if(j) {
            auto e=propose(l,m,x,pk);
            REQUIRE(e.valid && e.key==pk);
            auto p=index(encode(e.target)); REQUIRE(p<j);
            auto r=propose(l,m,e.target,e.reverse);
            REQUIRE(r.valid && same_state(r.target,x) && r.reverse==pk);
            auto& path=tree[j]; path.length=1+tree[p].length;
            depth=std::max(depth,path.length); REQUIRE(depth<=12);
            for(int t=0;t<2;++t) {
                path.log[t]=tree[p].log[t]+(std::log(probability06(l,x,e,baths[t]))-
                                             std::log(probability06(l,e.target,r,baths[t])));
                path.work[t]=tree[p].work[t]+work06(x,e,baths[t]);
            }
        }
        D2 self{},leave{};
        int qsum=0,illegal=0;
        bool hit=false;
        for(auto k:keys) {
            channel=id(k);
            auto e=propose(l,m,x,k);
            if(!e.valid) {
                ++invalid; illegal+=attempt[k.slot];
                REQUIRE(probability06(l,x,e,baths[0])==0 && probability06(l,x,e,baths[1])==0);
                continue;
            }
            ++valid; ++slots[k.slot];
            REQUIRE(e.key==k && k.slot<7 && e.proposal_weight==attempt[k.slot]);
            qsum+=e.proposal_weight;
            const auto& y=e.target;
            REQUIRE(legal25(l,m,y));
            U32 w=encode(y); auto h=index(w);
            REQUIRE(w!=current && e.delta_energy==total_energy(l,y)-E && e.delta_K==eligible_count(l,y)-K);
            REQUIRE(std::binary_search(ids.begin(),ids.end(),id(e.reverse)));
            auto r=propose(l,m,y,e.reverse);
            REQUIRE(r.valid && r.key==e.reverse && r.reverse==k && same_state(r.target,x));
            REQUIRE(r.proposal_weight==e.proposal_weight && r.delta_energy==-e.delta_energy && r.delta_K==-e.delta_K);
            int sign6=0;
            if(k.slot==6) {
                int b=l.edge_at[k.anchor][k.direction]; REQUIRE(b>=0);
                sign6=x.edge_slots[b]?-1:1;
                birth+=sign6>0; death+=sign6<0;
                REQUIRE(x.material==y.material && e.reverse==k);
                for(int a=0;a<4;++a) if(a!=b) REQUIRE(x.edge_slots[a]==y.edge_slots[a]);
                const auto& occupied=(sign6>0?y:x).edge_slots[b];
                REQUIRE(occupied);
                auto pair=*occupied; if(l.edges[b].i!=k.anchor) std::swap(pair.at_i,pair.at_j);
                REQUIRE(3*pair.at_i+pair.at_j==k.u);
            } else REQUIRE(x.edge_slots==y.edge_slots);
            int dB=bonds(y)-B; REQUIRE(dB==sign6);
            auto ds=counts25(y);
            for(int a=0;a<4;++a) ds[a]-=cx[a];
            int C=k.slot==3 || k.slot==5 ? (x.material[k.anchor]<=4?1:-1) : 0;
            int S=k.slot==2 ? (is_active(x.material[k.anchor])?-1:1) : 0;
            auto X=k.slot==4?ds:Counts25{};
            REQUIRE(ds[0]==X[0] && ds[1]==X[1]-C && ds[2]==X[2]+C && ds[3]==C+S);
            if(k.slot==4) REQUIRE(std::abs(ds[0])+std::abs(ds[1])+std::abs(ds[2])==1);
            bool chord=h<j && !(k==pk);
            if(k==pk) { REQUIRE(h<j && !hit); hit=true; ++parents; }
            if(chord) ++chords;
            I2 work{}; D2 acc{},p{};
            for(int t=0;t<2;++t) {
                auto bath=baths[t];
                work[t]=work06(x,e,bath);
                REQUIRE(work[t]==-work06(y,r,bath) && work[t]==-20*X[0]+(t?24:6)*X[1]+(t?-12:6)*X[2]);
                acc[t]=std::exp(-std::max(0.,z06(x,e,bath)));
                p[t]=probability06(l,x,e,bath);
                double pr=probability06(l,y,r,bath),q=double(e.proposal_weight)/D;
                REQUIRE(p[t]>0 && pr>0 && acc[t]>0 && acc[t]<=1 && p[t]==q*acc[t]);
                leave[t]+=p[t]; self[t]+=q*(1-acc[t]);
                double ratio=std::log(p[t])-std::log(pr);
                double err=std::abs(ratio+(e.delta_energy-work[t])/20.+e.delta_K*std::log(2.));
                REQUIRE(err<=1e-12); ldb[t]=std::max(ldb[t],err);
                if(chord) {
                    // gamma = j -> h -> root -> j. h<j selects each non-tree pair once.
                    int W=work[t]+tree[h].work[t]-tree[j].work[t];
                    REQUIRE(t ? W%36==0 : W==0);
                    if(t && std::abs(W)==36) ++unit_cycles;
                    double aerr=std::abs(ratio+tree[h].log[t]-tree[j].log[t]-W/20.);
                    REQUIRE(aerr<=1e-9); aff[t]=std::max(aff[t],aerr);
                }
            }
            Record rec{current,w,id(k),id(e.reverse),U16(e.proposal_weight),
                       small(e.delta_energy),small(e.delta_K),small(ds[0]),small(ds[1]),small(ds[2]),
                       small(ds[3]),small(dB),small(work[0]),small(work[1]),small(sign6),
                       acc[0],acc[1],p[0],p[1]};
            std::cout.write(reinterpret_cast<const char*>(&rec),sizeof rec);
        }
        REQUIRE(hit==(j!=0) && qsum+illegal==D && qsum<=D);
        qmax=std::max(qmax,qsum);
        for(int t=0;t<2;++t) {
            self[t]+=double(illegal)/D;
            minself[t]=std::min(minself[t],self[t]);
            double err=std::abs(self[t]+leave[t]-1.);
            REQUIRE(self[t]>=0 && self[t]<=1 && err<=1e-12); row[t]=std::max(row[t],err);
        }
    }
    std::cout.flush(); REQUIRE(std::cout.good());
    REQUIRE(valid+invalid==states.size()*keys.size() && slots[7]==0 && birth==death);
    REQUIRE(qmax==(tag=="A"?6804:(tag=="A2"?6396:7236)));
    REQUIRE(parents+1==states.size() && 2*(parents+chords)==valid && unit_cycles>0);
    std::cerr << std::setprecision(17) << "model=" << tag << " macro=" << macro
              << " micro=" << states.size() << " keys=" << valid+invalid
              << " legal=" << valid << " illegal_or_disabled=" << invalid
              << " qmax=" << qmax << "/" << D << " birth=" << birth << " death=" << death
              << " slots=";
    for(int i=0;i<8;++i) std::cerr << (i?",":"") << slots[i];
    std::cerr << "\ntree_edges=" << parents << " depth=" << depth << " cycles=" << chords
              << " abs_DRIVE_affinity_1.8_cycles=" << unit_cycles << '\n';
    for(int t=0;t<2;++t) std::cerr << (t?"DRIVE":"EQ") << " max_ldb=" << ldb[t]
        << " max_row=" << row[t] << " min_self=" << minself[t] << " max_cycle=" << aff[t] << '\n';
    std::cerr << "NATIVE_INTERNAL_PASS\n";
}
