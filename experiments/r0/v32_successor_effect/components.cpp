// Read original selection keys. Reconstruct the parents and replay only the main segment.
#include <map>
#define V32_LIBRARY
#include "v32.cpp"

struct Selection {
    int h, win, t, b, d, slot;
    string sites, bits;
};

void measure(KineticWorld w, const Selection& s, int seed, int r, int mode, char arm) {
    w.law=mode;
    w.rng.seed(seed);
    if (arm!='K') {
        int target=arm=='L' ? s.b : s.d;
        auto [i,j,k]=w.edges[target];
        auto q=w.propose_rel(6,i,k);
        assert(q.q && q.bit==target && w.bits[target]);
        w.apply_rel(q,0,nullptr);
    }
    bool excluded[64]{}, ring[64]{};
    for (int edge : {s.b,s.d}) for (int end : {0,1}) {
        int i=w.edges[edge][end];
        excluded[i]=true;
        if (edge==s.b) for (int j:w.nb[i]) if (j>=0) ring[j]=true;
    }
    int total=0, channels[8][2]{};
    for (int t=1;t<=4096;++t) {
        auto event=w.sample();
        if (!event.q) continue;
        int slot=event.key.a;
        if (slot==3 || slot==5 || slot==7) {
            ++total;
            int dw=0;
            bool inside=false, blocked=false;
            auto touch=[&](int i) {
                inside |= ring[i];
                blocked |= excluded[i];
            };
            for (int q=0;q<event.site.n;++q) {
                int i=event.site.p[q];
                touch(i);
                dw+=int(event.site.v[q]==10)-int(w.g[i]==10);
            }
            assert(abs(dw)==1);
            if (slot==7) {
                touch(w.edges[event.bit][0]);
                touch(w.edges[event.bit][1]);
                assert((dw>0)==!w.bits[event.bit]);
            }
            if (inside && !blocked) ++channels[slot][dw<0];
        }
        w.apply_rel(event,t,nullptr);
    }
    w.check();
    cout<<s.h<<','<<s.win<<','<<r<<','<<mode<<','<<arm<<','<<seed;
    for (int a : {3,5,7}) cout<<','<<channels[a][0]<<','<<channels[a][1];
    cout<<','<<total<<','<<w.relation_hash<<'\n';
}

int main(int argc,char** argv) {
    assert(argc==2 && (string(argv[1])=="general" || string(argv[1])=="chemical"));
    bool chem=string(argv[1])=="chemical";
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    map<int,vector<Selection>> groups;
    Selection s;
    while (cin>>s.h>>s.win>>s.t>>s.b>>s.d>>s.slot>>s.sites>>s.bits)
        groups[s.h].push_back(s);
    assert(cin.eof());
    for (auto& [h, states] : groups) {
        KineticWorld parent(8,2,h/(chem?8192:384),(chem?73100000:174001)+h);
        int tick=0;
        for (const auto& a : states) {
            assert(tick<a.t);
            while (tick+1<a.t) parent.advance(++tick);
            auto birth=parent.sample();
            assert(birth.q && birth.key.a==a.slot && birth.bit==a.b && !parent.bits[a.b]);
            parent.apply_rel(birth,++tick,nullptr);
            parent.check();
            assert(parent.config()==a.sites && parent.bitstr()==a.bits && parent.bits[a.d]);
            for (int r=0;r<(chem?32:4);++r) for (int mode : {1,2}) for (char arm : {'K','L','R'}) {
                int seed=(chem ? 76000000+32*h : 1880001+16*h+4*a.win)+r;
                measure(parent,a,seed,r,mode,arm);
            }
        }
    }
}
