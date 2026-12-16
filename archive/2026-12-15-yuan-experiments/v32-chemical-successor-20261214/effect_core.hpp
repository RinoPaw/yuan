// Geometrically shielded response to deleting a naturally replaced contact.
#define V32_LIBRARY
#include "v32.cpp"
#include <tuple>

struct Record {
    int x=-1, y=-1, slot=0, birth=0, broken=0;
};
struct Counts { int births=0, replaced=0, available=0, chosen=0; };

bool adjacent(const KineticWorld& w,int b,int d) {
    const auto& a=w.edges[b];
    const auto& c=w.edges[d];
    return b!=d && (a[0]==c[0] || a[0]==c[1] || a[1]==c[0] || a[1]==c[1]);
}

int distance8(int i,int j) {return abs(i/8-j/8)+abs(i%8-j%8);}

int nready(const KineticWorld& w,int b) {
    // Every other eligible vacant incident edge, including reactions initiated
    // from the endpoint it does not share with b.
    int total=0;
    for (int x : {w.edges[b][0],w.edges[b][1]}) for (int e : w.eid[x]) {
        if (e<0 || e==b || w.bits[e] || !w.eligible(e)) continue;
        auto [u,v,t]=w.edges[e];
        for (int i : {u,v}) if (!act(w.g[i])) {
            int db=i==u ? t : (t+2)%4;
            for (int df=0;df<4;df++) if (w.nb[i][df]>=0 && w.g[w.nb[i][df]]==9) {
                auto q=w.propose_rel(7,i,4*df+db);
                assert(q.q==7 && q.bit==e);
                ++total;
            }
        }
    }
    return total;
}

int layer(const KineticWorld& w,int b) {
    return int(w.inner(w.edges[b][0]))+int(w.inner(w.edges[b][1]));
}

int match(const KineticWorld& w,int b,int ready) {
    auto [x,y,dir]=w.edges[b];
    for (int d=0;d<int(w.bits.size());d++) if (w.bits[d]) {
        auto [s,t,z]=w.edges[d];
        if (min({distance8(x,s),distance8(x,t),distance8(y,s),distance8(y,t)})<3) continue;
        if (layer(w,b)==layer(w,d) && w.neighbors(b)==w.neighbors(d) && nready(w,d)==ready)
            return d;
    }
    return -1;
}

struct Zone {
    int b, d;
    // -1: touches one of the two candidates, 1: first shell, 0: outside.
    array<int,64> loc{};
    vector<int> anchors;
    Zone(const KineticWorld& w, int b_, int d_):b(b_),d(d_) {
        auto [x,y,dir]=w.edges[b];
        auto [s,t,z]=w.edges[d];
        for (int i=0;i<64;++i) {
            int gap=min(distance8(i,x),distance8(i,y));
            loc[i]=(!gap || i==s || i==t) ? -1 : int(gap==1);
            if (loc[i]>=0 && gap<=2) anchors.push_back(i);
        }
    }
    bool accepts(const KineticWorld& w, const RelEvent& e) const {
        bool near=false;
        for (int j=0;j<e.site.n;j++) {
            int a=loc[e.site.p[j]];
            if (a<0) return false;
            near |= a>0;
        }
        if (e.key.a==7) {
            int a=loc[w.nb[e.key.i][e.key.o%4]];
            if (a<0) return false;
            near |= a>0;
        }
        return near;
    }
    double forward(const KineticWorld& w) const {
        // A slot-7 anchor has to be within two hops of the tested edge.
        double p=0;
        for (int i : anchors) {
            if (!(w.g[i]>=1 && w.g[i]<=4)) continue;
            for (int f=0;f<4;f++) {
                int j=w.nb[i][f];
                if (j<0 || w.g[j]!=9 || loc[j]<0) continue;
                for (int k=0;k<4;k++) {
                    int h=w.nb[i][k];
                    if (j==h || h<0 || loc[h]<0 || !(loc[i]+loc[j]+loc[h])) continue;
                    auto e=w.propose_rel(7,i,4*f+k);
                    if (e.q) p+=w.acceptance(e,w.law)/6144.;
                }
            }
        }
        return p;
    }
};

void pulse(KineticWorld& w,int b) {
    auto [i,j,d]=w.edges[b];
    auto e=w.propose_rel(6,i,d);
    assert(e.bit==b && w.bits[b] && e.q==21 && !e.de && !e.dk && !e.w);
    w.apply_rel(e,0,nullptr);
    w.check();
}

struct Obs {
    int direct=0,birth=0,net=0,support=0,slot7=0,gross=0,work=0,abswork=0;
    double prob=0;
};

void simulate(KineticWorld w,const Zone& z,int h,int win,int r,int m,char arm,
              int origin, ostream& out) {
    int seed=76000000+32*h+r;
    w.rng.seed(seed);
    w.law=m;
    auto init=w.W,initial7=w.accepted8[7],total=w.accepted8[3]+w.accepted8[5]+initial7;
    Obs s;
    bool dirty=true;
    double p=0;
    for (int t=1;t<=32768;t++) {
        if (t<=4096) {
            if (dirty) p=z.forward(w);
            s.support+=p>0;
            s.prob+=p;
        }
        auto e=w.sample();
        dirty=e.q!=0;
        if (dirty) {
            int a=e.key.a;
            if (a==3 || a==5 || a==7) {
                bool pos=w.diff(e.site)[2]>0;
                s.gross++;
                s.slot7+=a==7;
                if (a==7 && pos && adjacent(w,z.b,e.bit)) s.direct++;
                if (z.accepts(w,e)) {
                    s.net+=pos ? 1 : -1;
                    if (a==7 && pos) {
                        if (t<=4096) assert(p>0);
                        s.birth++;
                    }
                }
            }
            s.work+=e.w;
            s.abswork+=abs(e.w);
            w.apply_rel(e,t,nullptr);
        }
        if (t==1024 || t==4096 || t==32768) {
            w.check();
            assert(w.W-init==s.work && w.accepted8[7]-initial7==s.slot7);
            assert(w.accepted8[3]+w.accepted8[5]+w.accepted8[7]-total==s.gross);
            int phase=t==1024 ? 0 : t==4096 ? 1 : 2;
            out<<h<<','<<win<<','<<r<<','<<m<<','<<arm<<','<<phase<<','<<seed<<','
               <<origin<<','<<s.direct<<','<<s.birth<<','<<s.net<<','
               <<(phase==1?s.support:-1)<<','<<(phase==1?s.prob:-1)<<','
               <<s.slot7<<','<<s.gross<<','<<s.work<<','<<s.abswork<<','
               <<w.bits[z.b]<<','<<w.relation_hash<<'\n';
            if (t==4096) {
                s=Obs{};
                init=w.W; initial7=w.accepted8[7]; total=w.accepted8[3]+w.accepted8[5]+initial7;
            }
        }
    }
}

void fork_state(const KineticWorld& w,int h,int win,int b,int d,int slot,
                ostream& hazard,ostream& branch) {
    Zone zone(w,b,d);
    array<KineticWorld,3> arms={w,w,w};
    pulse(arms[1],b); pulse(arms[2],d);
    assert(arms[1].B==arms[2].B && arms[1].B==w.B-1);
    for (auto& a:arms) assert(a.g==w.g && a.W==w.W && a.E==w.E && a.K==w.K);
    for (int m : {1,2}) {
        double direct[3]{}, birth[3]{};
        for (auto& a:arms) a.law=m;
        for (int a : {3,5,7}) for (int i=0;i<64;i++) for (int o=0;o<(a==3?4:16);o++) {
            double first=0;
            for (int k=0;k<3;k++) {
                auto& u=arms[k];
                auto e=u.propose_rel(a,i,o);
                double prob=e.q ? u.acceptance(e,m)*e.q/(64.*8*84) : 0;
                bool inside=e.q && zone.accepts(u,e);
                if (!k) first=inside ? prob : 0;
                else assert(first==(inside ? prob : 0));
                if (e.q && a==7 && !u.bits[e.bit]) {
                    if (adjacent(u,b,e.bit)) direct[k]+=prob;
                    if (inside) birth[k]+=prob;
                }
            }
        }
        assert(direct[0]==direct[2] && direct[0]>0);
        assert(m==1 ? direct[0]==direct[1] : direct[0]>direct[1]);
        for (int k=0;k<3;k++) {
            char arm="KLR"[k];
            assert(abs(birth[k]-zone.forward(arms[k]))<1.e-15);
            hazard<<h<<','<<win<<','<<m<<','<<arm<<','<<direct[k]<<','<<birth[k]<<'\n';
            for (int r=0;r<32;r++) simulate(arms[k],zone,h,win,r,m,arm,slot,branch);
        }
    }
}
