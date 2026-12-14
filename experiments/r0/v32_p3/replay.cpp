// Reproduce the pinned histories, then emit only consecutive accepted states.
// No selection, carrier observer, event counters or replay code from groups.cpp.
#define V32_LIBRARY
#include "v32.cpp"

int main() {
    ios::sync_with_stdio(false);
    int h,seed,t,target,l0,l1,r0,r1;
    string sites,bits;
    while (cin>>h>>seed>>t>>target>>l0>>l1>>r0>>r1>>sites>>bits) {
        assert(0<=h && h<512 && 0<=seed-(1531001+16*h) && seed-(1531001+16*h)<16);
        KineticWorld parent(8,0,h/256,139001+h);
        for (int s=1;s<t;s++) parent.advance(s);
        auto last=parent.sample();
        assert(last.q && last.key.a==7 && last.bit==target && !parent.bits[target]);
        parent.apply_rel(last,t,nullptr);
        parent.check();
        assert(parent.config()==sites && parent.bitstr()==bits);
        for (int m=0;m<3;m++) for (char arm : {'L','R'}) {
            auto w=parent;
            w.law=m;
            w.rng.seed(seed);
            for (int b : {target,arm=='L'?l0:r0,arm=='L'?l1:r1}) {
                auto [i,j,d]=w.edges[b];
                auto rm=w.propose_rel(6,i,d);
                assert(rm.q && rm.bit==b && w.bits[b]);
                w.apply_rel(rm,0,nullptr);
            }
            w.check();
            cout<<"begin "<<h<<' '<<m<<' '<<arm<<' '<<w.config()<<' '<<w.bitstr()<<'\n';
            for (int s=1;s<=65536;s++) {
                auto event=w.sample();
                if (event.q) {
                    w.apply_rel(event,s,nullptr);
                    cout<<w.config()<<' '<<w.bitstr()<<'\n';
                }
                if (s==4096 || s==32768 || s==65536) {
                    w.check();
                    cout<<"end "<<w.relation_hash<<'\n';
                }
            }
        }
    }
    return 0;
}
