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

