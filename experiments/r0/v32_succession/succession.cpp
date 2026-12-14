// Read-only provenance replay, using the exact P3 candidate and transition kernel.
#include "groups_core.hpp"
#include <numeric>

void observe(const KineticWorld& parent, Group a, int h,int win,int rep,char arm,ostream& out) {
    KineticWorld w=parent;
    w.law=2;
    w.rng.seed(1531001+16*h+4*win+rep);
    remove_edge(w,a.target);
    remove_edge(w,arm=='R'?a.r0:a.l0);
    remove_edge(w,arm=='R'?a.r1:a.l1);
    // Only the 64 initial labels are needed for the endpoint comparisons.
    vector<int> id(w.N,-1);
    for (int i=0;i<w.N;++i) if (mat(w.g[i])) id[i]=i;
    int next=w.N;
    auto original=[&](int b) {
        auto [i,j,d]=w.edges[b];
        return (id[i]==i && id[j]==j) || (id[j]==i && id[i]==j);
    };
    const auto [x,y,d]=w.edges[a.target];
    vector<int> origin(w.bits.size(),-1);
    for (int b=0;b<int(w.bits.size());++b) if (w.bits[b]) origin[b]=0;
    int t=0;
    const int end[]={4096,32768,65536};
    for (int phase=0;phase<3;phase++) {
        int hits=0;
        array<int,3> with{}, edges{};
        while (t<end[phase]) {
            t++;
            auto e=w.sample();
            if (!e.q) continue;
            int slot=e.key.a;
            if (e.bit>=0) {
                const int b=e.bit;
                assert((origin[b]>=0)==bool(w.bits[b]));
                if (!w.bits[b] && slot==7) {
                    auto [s,v,dir]=w.edges[b];
                    if ((id[s]==x && id[v]==y) || (id[s]==y && id[v]==x)) {
                        hits++;
                        array<int,3> n{};
                        for (int u : {s,v}) for (int q : w.eid[u])
                            if (q>=0 && w.bits[q]) n.at(origin[q])++;
                        assert(n[0]+n[1]+n[2]==w.neighbors(b));
                        for (int l=0;l<3;l++) {
                            edges[l]+=n[l];
                            with[l]+=n[l]>0;
                        }
                    }
                }
                origin[b]=w.bits[b] ? -1 : (slot==6 ? 1 : 2);
            }
            // Infer the material transfer solely from old and new site contents.
            int lost=-1, gained=-1;
            for (int l=0;l<e.site.n;l++) {
                int v=e.site.p[l];
                if (mat(w.g[v]) && !mat(e.site.v[l])) {assert(lost<0);lost=v;}
                if (!mat(w.g[v]) && mat(e.site.v[l])) {assert(gained<0);gained=v;}
            }
            if (gained>=0) {
                assert(id[gained]<0);
                id[gained]=lost<0 ? next++ : id[lost];
            }
            if (lost>=0) {assert(id[lost]>=0); id[lost]=-1;}
            w.apply_rel(e,t,nullptr);
        }
        w.check();
        for (int v=0;v<w.N;v++) assert(mat(w.g[v])==(id[v]>=0));
        int alive=count(id.begin(),id.end(),x) && count(id.begin(),id.end(),y);
        array<int,5> occ{};
        for (int q : {a.l0,a.l1}) if (w.bits[q]) {
            if (origin[q]==0) {assert(original(q));occ[0]++;}
            else occ.at(2*origin[q]-original(q))++;
        }
        int local=accumulate(occ.begin(),occ.end(),0);
        out<<h<<','<<win<<','<<rep<<','<<arm<<','<<phase<<','<<w.relation_hash<<','
           <<alive<<','<<(hits>0)<<','<<local;
        for (int v : occ) out<<','<<v;
        out<<','<<hits;
        for (auto& group : {with,edges}) for (int q : {1,2,0}) out<<','<<group[q];
        out<<'\n';
    }
}
int main(int argc,char** argv) {
    if (argc!=4) return 2;
    ofstream out(argv[3]); out<<setprecision(17); assert(out);
    for (int h=stoi(argv[1]);h<stoi(argv[2]);h++) {
        KineticWorld w(8,0,h/256,139001+h);
        array<bool,4> done{};
        for (int t=1;t<=1000000;t++) {
            auto e=w.sample();
            if (e.q) w.apply_rel(e,t,nullptr);
            if (t<200000 || !e.q || e.key.a!=7 || !w.bits[e.bit]) continue;
            int win=min(3,t/200000-1);
            Group a{};
            if (done[win] || !select_group(w,e.bit,a)) continue;
            done[win]=true;
            w.check();
            for (int rep=0;rep<4;rep++) for (char arm : {'L','R'})
                observe(w,a,h,win,rep,arm,out);
        }
        w.check();
    }
    out.close(); assert(out);
}
