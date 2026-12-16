// Build via experiments/r0/v32_p2/build.py to reuse the pinned V3.1 core.
#include "v31_core.hpp"
#include <iomanip>
#ifdef NDEBUG
#error The research executable requires runtime assertions.
#endif

struct KineticWorld : RelationWorld {
    // 0 = original R1, 1 = uniform, 2 = context. Keep arm=3 in all three.
    static constexpr double c = 0.3958472145555219;
    int law;
    KineticWorld(int l, int mode, int bath_id, U seed)
        : RelationWorld(l, 3, bath_id, seed), law(mode) { assert(0 <= law && law <= 2); }

    int neighbors(int b) const {
        auto [i,j,d] = edges[b];
        int count = 0;
        for (int x : {i,j})
            for (int h : eid[x])
                if (h >= 0 && h != b) count += bits[h];
        assert(count <= 4);
        return count;
    }

    double acceptance(const RelEvent& e, int m) const {
        assert(e.q);
        const double p = exp(min(0., (e.w-e.de)/20. - e.dk*log(2.)));
        if (e.key.a != 7 || m == 0) return p;
        return p * (m == 1 ? c : (1+neighbors(e.bit))/5.);
    }

    // Keep the V3.1 random draw order, including one draw per legal event.
    RelEvent sample() {
        int i=draw(N), a=draw(8), o=0;
        if (a==0 || a==1 || a==3 || a==6) o=draw(4);
        else if (a==4) o=draw(7);
        else if (a==5 || a==7) {
            int df=draw(4), dv=draw(3);
            if (dv>=df) ++dv;
            o=4*df+dv;
        }
        auto e=propose_rel(a,i,o);
        if (e.q && generate_canonical<double,53>(rng) >= acceptance(e,law)) e.q=0;
        return e;
    }
    void advance(I t, ostream* trace=nullptr) {
        auto e=sample();
        if (e.q) apply_rel(e,t,trace);
    }
};

#ifndef V32_LIBRARY
void enumerate_l2(int bath) {
    KineticWorld w(2,0,bath,0);
    cout << setprecision(17);
    constexpr int degrees[] = {4,4,1,4,7,16,4,16};
    for (int n=0; n<14641; n++) {
        int v=n;
        for (int i=3; i>=0; --i) {w.g[i]=v%11; v/=11;}
        int legal=0;
        for (int b=0;b<4;b++) if (w.eligible(b)) legal|=1<<b;
        for (int mask=0;mask<16;mask++) if (!(mask & ~legal)) {
            for (int b=0;b<4;b++) w.bits[b]=(mask>>b)&1;
            for (int a=0;a<8;a++) for (int i=0;i<4;i++) for (int o=0;o<degrees[a];o++) {
                auto e=w.propose_rel(a,i,o);
                if (!e.q) continue;
                int target=0;
                for (int j=0;j<4;j++) target=11*target+w.value(e.site,j);
                int next=mask^(e.bit>=0 ? 1<<e.bit : 0);
                for (int k : {n,mask,a,i,o,target,next,e.rev.a,e.rev.i,e.rev.o,e.q,
                              e.de,e.dk,e.w,a==7 ? w.neighbors(e.bit) : 0}) cout<<k<<' ';
                cout << w.acceptance(e,1) << ' ' << w.acceptance(e,2) << '\n';
            }
        }
    }
    cout.flush(); assert(cout);
}

// Place fuel west, target east and two potentially bound edges north/south
// of each endpoint. Acceptance of the reverse must use the same factor.
void neighborhoods() {
    for (int L : {3,8}) for (int mask=0;mask<16;mask++) {
        KineticWorld w(L,2,1,0);
        int i=L+1, j=i+1;
        w.g[i]=3; w.g[j]=1; w.g[i-1]=9;
        int n=0,h=0;
        for (int x : {i,j}) for (int d : {1,3}) {
            int b=w.eid[x][d];
            w.g[w.nb[x][d]]=1;
            assert(w.eligible(b));
            n+=w.bits[b]=(mask>>h++)&1;
        }
        const int b=w.eid[i][0];
        for (int reverse : {0,1}) {
            auto e=w.propose_rel(7,i,8);
            assert(e.q==7 && e.bit==b && w.bits[b]==reverse && w.neighbors(b)==n);
            const double p=w.acceptance(e,0);
            assert(abs(w.acceptance(e,2)/p-(1+n)/5.)<1e-14);
            assert(abs(w.acceptance(e,1)/p-KineticWorld::c)<1e-14);
            for (int k=0;k<e.site.n;k++) w.g[e.site.p[k]]=e.site.v[k];
            w.bits[b]^=1;
        }
        assert(w.g[i]==3 && w.g[i-1]==9 && !w.bits[b]);
        cout << L << ' ' << mask << ' ' << n << '\n';
    }
}

int main(int argc,char** argv) {
    ios::sync_with_stdio(false);
    if (argc==3 && string(argv[1])=="enumerate") {enumerate_l2(stoi(argv[2]));return 0;}
    if (argc==2 && string(argv[1])=="neighbors") {neighborhoods();return 0;}
    if (argc!=9 || string(argv[1])!="run") return 2;
    KineticWorld w(stoi(argv[2]),stoi(argv[3]),stoi(argv[4]),stoull(argv[5]));
    I steps=stoll(argv[6]); int obs=stoi(argv[7]); string path=argv[8];
    ofstream out,trace;
    if (obs) {out.open(path+".snap"); assert(out);}
    if (obs==2) {trace.open(path+".trace"); assert(trace);}
    for (I t=1;t<=steps;t++) {
        w.advance(t,obs==2 ? &trace : nullptr);
        if (t%5000==0 || t==steps) {w.check(); if (obs) w.snap(out,t);}
    }
    if (obs) {out.close();assert(out);}
    if (obs==2) {trace.close();assert(trace);}
    ofstream f(path+".final");
    w.snap(f,steps); f<<w.relation_hash<<'\n'<<w.hash<<'\n'<<w.rng<<'\n';
    f.close(); assert(f);
}
#endif
