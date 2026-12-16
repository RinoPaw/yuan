// Emit only native proposal keys, accepted configurations, and hash checkpoints.
#define V32_LIBRARY
#include "v32.cpp"

void emit(KineticWorld& world, const RelEvent& event, int tick) {
    world.apply_rel(event, tick, nullptr);
    cout << tick << ' ' << event.key.a << ' ' << event.key.i << ' ' << event.key.o
         << ' ' << world.config() << ' ' << world.bitstr() << '\n';
}

int main() {
    ios::sync_with_stdio(false);
    int h, t, b, d;
    string sites, bits;
    while (cin >> h >> t >> b >> d >> sites >> bits) {
        assert(h >= 0 && h < 32768 && t >= 200000 && t <= 1000000);
        KineticWorld parent(8, 2, int(h >= 8192), 85000000+h);
        for (int step=1; step<t; ++step) parent.advance(step);
        auto event=parent.sample();
        assert(event.q && event.key.a==7 && event.bit==b && !parent.bits.at(b));
        parent.apply_rel(event, t, nullptr);
        parent.check();
        assert(parent.config()==sites && parent.bitstr()==bits && parent.bits.at(d));
        for (int m : {1,2}) for (char arm : {'K','L','R'}) {
            KineticWorld w=parent;
            w.law=m;
            w.rng.seed(90000000+256*h);
            cout << "begin " << h << ' ' << m << ' ' << arm << ' ' << w.relation_hash << '\n';
            if (arm!='K') {
                int removed=arm=='L' ? b : d;
                auto [i,j,dir]=w.edges.at(removed);
                auto pulse=w.propose_rel(6,i,dir);
                assert(pulse.q==21 && pulse.bit==removed && w.bits.at(removed));
                emit(w,pulse,0);
                assert(w.g==parent.g && w.E==parent.E && w.K==parent.K &&
                       w.W==parent.W && w.B==parent.B-1);
                w.check();
            }
            for (int step=1; step<=4096; ++step) {
                auto e=w.sample();
                if (e.q) emit(w,e,step);
            }
            w.check();
            cout << "check 4096 " << w.relation_hash << '\n';
        }
    }
}
