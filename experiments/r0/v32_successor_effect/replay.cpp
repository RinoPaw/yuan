// Emit accepted configurations and keys. No measurement routines from effect.cpp.
#define V32_LIBRARY
#include "v32.cpp"

void emit(KineticWorld& w, const RelEvent& e, int tick) {
    w.apply_rel(e,tick,nullptr);
    cout << tick << ' ' << e.key.a << ' ' << e.key.i << ' ' << e.key.o
         << ' ' << w.config() << ' ' << w.bitstr() << '\n';
}

int main(int argc, char **argv) {
    bool chemical=(argc==2 && string(argv[1])=="chemical");
    ios::sync_with_stdio(false);
    int h,win,t,b,d,seed,origin;
    string sites,bits;
    while (cin>>h>>win>>t>>b>>d>>seed>>origin>>sites>>bits) {
        if (chemical) {
            assert(h>=0 && h<16384 && seed==76000000+32*h && win==0 && origin==7);
        } else {
            assert(h>=0 && h<768 && seed==1880001+16*h+4*win);
        }
        KineticWorld parent(8,2,h/(chemical?8192:384),(chemical?73100000:174001)+h);
        for(int s=1;s<t;s++) parent.advance(s);
        auto birth=parent.sample();
        assert(birth.q && birth.key.a==origin && birth.bit==b && !parent.bits[b]);
        parent.apply_rel(birth,t,nullptr);
        parent.check();
        assert(parent.config()==sites && parent.bitstr()==bits && parent.bits[d]);
        for(int m : {1,2}) for(char arm : {'K','L','R'}) {
            KineticWorld w=parent;
            w.law=m;
            w.rng.seed(seed);
            cout<<"begin "<<h<<' '<<win<<' '<<m<<' '<<arm<<' '<<w.relation_hash<<'\n';
            if (arm!='K') {
                int edge=arm=='L'?b:d;
                auto [i,j,dir]=w.edges[edge];
                auto e=w.propose_rel(6,i,dir);
                assert(e.q==21 && e.bit==edge && w.bits[edge]);
                emit(w,e,0);
                assert(w.g==parent.g && w.B==parent.B-1 && w.E==parent.E &&
                       w.W==parent.W && w.K==parent.K);
            }
            w.check();
            for(int tick=1;tick<=32768;tick++) {
                auto e=w.sample();
                if(e.q) emit(w,e,tick);
                if(tick==1024 || tick==4096 || tick==32768) {
                    w.check();
                    cout<<"check "<<tick<<' '<<w.relation_hash<<'\n';
                }
            }
        }
    }
}
