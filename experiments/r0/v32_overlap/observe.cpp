// Replay identical R1 histories and P3 context branches. Read states before proposals.
#include "groups_core.hpp"
#include <iomanip>

struct Exposure {
    int persistent=0, ready_now=0, overlap=0;
    double p=0, uniform=0, original=0;
};

Exposure inspect(const KineticWorld& w, Group a, int x, int y, bool u, bool v) {
    Exposure z;
    z.persistent=u+v;
    if (x<0 || y<0) return z;
    int d=0;
    while (d<4 && w.nb[x][d]!=y) ++d;
    if (d==4) return z;
    int b=w.eid[x][d];
    if (w.bits[b] || !w.eligible(b)) return z;
    int n=w.neighbors(b), k=0;
    for (int h : {u ? a.l0 : -1, v ? a.l1 : -1}) if (h>=0) {
        auto [s,t,dir]=w.edges[h];
        assert(w.bits[h]);
        if (s==x || t==x || s==y || t==y) ++k;
    }
    assert(k<=n);
    for (int i : {x,y}) {
        if (act(w.g[i])) continue;
        int db=i==x ? d : (d+2)%4;
        for (int df=0;df<4;df++) {
            if (df==db || w.nb[i][df]<0 || w.g[w.nb[i][df]]!=9) continue;
            auto e=w.propose_rel(7,i,4*df+db);
            if (!e.q) continue;
            assert(e.bit==b && e.q==7);
            z.p+=w.acceptance(e,2)/6144.;
            z.uniform+=w.acceptance(e,1)/6144.;
            z.original+=w.acceptance(e,0)*k/(5.*6144.);
            z.ready_now=1;
            z.overlap=k>0;
        }
    }
    assert(z.p>=z.original && z.p<=6./6144.);
    return z;
}

void observe(const KineticWorld& parent,Group a,int h,int win,int rep,char arm,ostream& out) {
    KineticWorld w=parent;
    w.law=2;
    w.rng.seed(1531001+16*h+4*win+rep);
    auto [x,y,dir]=w.edges[a.target];
    remove_edge(w,a.target);
    bool u=arm=='R',v=u;
    remove_edge(w,u?a.r0:a.l0);
    remove_edge(w,u?a.r1:a.l1);
    int end[]={4096,32768,65536}, t=0;
    bool changed=true;
    Exposure z;
    for (int phase=0;phase<3;phase++) {
        int live=0, support=0, both=0, count=0, coincident=0;
        double p=0, control=0, from_old=0, first=0, part=0;
        while (t<end[phase]) {
            if (changed) z=inspect(w,a,x,y,u,v);
            live+=z.persistent;
            support+=z.ready_now;
            both+=z.overlap;
            p+=z.p;
            control+=z.uniform;
            from_old+=z.original;
            if (!count) {first+=z.p; part+=z.original;}
            ++t;
            auto e=w.sample();
            changed=e.q!=0;
            if (!changed) continue;
            if (e.key.a==7 && !w.bits[e.bit] && touches(w.edges[e.bit],x,y)) {
                assert(z.ready_now);
                ++count;
                coincident+=z.overlap;
            }
            if (e.bit==a.l0) u=false;
            if (e.bit==a.l1) v=false;
            follow(x,w,e);
            follow(y,w,e);
            w.apply_rel(e,t,nullptr);
        }
        w.check();
        out<<h<<','<<win<<','<<rep<<','<<arm<<','<<phase<<','<<w.relation_hash<<','
           <<(x>=0 && y>=0)<<','<<(count>0)<<','<<count<<','<<coincident<<','<<live
           <<','<<int(u+v)<<','<<support<<','<<both<<','<<p<<','<<control<<','
           <<from_old<<','<<first<<','<<part<<'\n';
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
