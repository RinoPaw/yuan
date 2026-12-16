#include "zone.hpp"

struct Obs {
    int direct=0,birth=0,net=0,support=0,slot7=0,gross=0,work=0,abswork=0;
    double prob=0;
};

void simulate(KineticWorld w,const Zone& z,int h,int win,int r,int m,char arm,
              int origin, ostream& out) {
    int seed=90000000+256*h+r;
    w.rng.seed(seed);
    w.law=m;
    auto init=w.W,initial7=w.accepted8[7],total=w.accepted8[3]+w.accepted8[5]+initial7;
    Obs s;
    int event[8][2]{};
    bool dirty=true;
    double p=0;
    for (int t=1;t<=4096;t++) {
        if (dirty) p=z.forward(w);
        s.support+=p>0;
        s.prob+=p;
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
                    ++event[a][!pos];
                    if (a==7 && pos) {
                        assert(p>0);
                        s.birth++;
                    }
                }
            }
            s.work+=e.w;
            s.abswork+=abs(e.w);
            w.apply_rel(e,t,nullptr);
        }
    }
    w.check();
    assert(w.W-init==s.work && w.accepted8[7]-initial7==s.slot7);
    assert(w.accepted8[3]+w.accepted8[5]+w.accepted8[7]-total==s.gross);
    assert(s.birth==event[7][0]);
    out<<h<<','<<win<<','<<r<<','<<m<<','<<arm<<",1,"<<seed<<','
       <<origin<<','<<s.direct<<','<<s.birth<<','<<s.net<<','
       <<s.support<<','<<s.prob<<','<<s.slot7<<','<<s.gross<<','
       <<s.work<<','<<s.abswork<<','<<w.bits[z.b]<<','<<w.relation_hash;
    for (int k : {3,5,7}) out<<','<<event[k][0]<<','<<event[k][1];
    out<<'\n';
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
            for (int r=0;r<256;r++) simulate(arms[k],zone,h,win,r,m,arm,slot,branch);
        }
    }
}

// Same eligibility and identity logic as v32_chemical_successor.
int main(int argc,char** argv) {
    if (argc!=4) return 2;
    int start=stoi(argv[1]),end=stoi(argv[2]);string path=argv[3];
    assert(0<=start && start<end && end<=32768);
    ofstream sel(path+".selected"),win(path+".windows"),haz(path+".hazards"),
             out(path+".branches"),par(path+".parents");
    assert(sel && win && haz && out && par);
    haz<<setprecision(17); out<<setprecision(17);
    for (int h=start;h<end;h++) {
        KineticWorld w(8,2,int(h>=8192),85000000+h);
        vector<Record> rec(w.bits.size());
        array<int,64> id{};
        Counts c;
        int serial=0;
        for (int t=1;t<=1000000;t++) {
            auto e=w.sample();
            if (e.q) {
                auto [i,j,k]=e.site.p;
                int a=e.key.a;
                if (a==0) swap(id[i],id[j]);
                if (a==5) swap(id[i],id[k]);
                if (a==4) id[i]=mat(e.site.v[0]) ? ++serial : 0;
                w.apply_rel(e,t,nullptr);
                if (e.bit>=0 && !c.chosen) {
                    int b=e.bit;
                    auto [x,y,dir]=w.edges[b];
                    assert(id[x] && id[y] && id[x]!=id[y]);
                    Record prev=rec[b];
                    if (!w.bits[b]) {
                        assert(prev.x==id[x] && prev.y==id[y] && !prev.broken);
                        rec[b].broken=t;
                    } else {
                        rec[b]={id[x],id[y],a,t,0};
                        assert(!prev.slot || prev.broken);
                        if (t>=200000 && prev.slot==7 && a==7) {
                            c.births++;
                            if (minmax(id[x],id[y])!=minmax(prev.x,prev.y)) {
                                c.replaced++;
                                int ready=nready(w,b);
                                if (ready) {
                                    c.available++;
                                    int d=match(w,b,ready);
                                    if (d>=0) {
                                        c.chosen=1; w.check();
                                        sel<<h<<",0,"<<t<<','<<b<<','<<d<<','<<a<<','<<prev.slot
                                           <<','<<prev.birth<<','<<prev.broken<<','<<prev.x<<','<<prev.y
                                           <<','<<id[x]<<','<<id[y]<<','<<layer(w,b)<<','<<w.neighbors(b)
                                           <<','<<ready<<','<<w.E<<','<<w.K<<','<<w.B
                                           <<','<<w.config()<<','<<w.bitstr()<<'\n';
                                        fork_state(w,h,0,b,d,a,haz,out);
                                    }
                                }
                            }
                        }
                    }
                }
            }
            if (t%5000==0) w.check();
        }
        win<<h<<",0,"<<c.births<<','<<c.replaced<<','<<c.available<<','<<c.chosen<<'\n';
        par<<h<<' '<<serial<<' ';w.snap(par,1000000);
        par<<w.relation_hash<<' '<<w.hash<<'\n';
    }
    for (auto f : {&sel,&win,&haz,&out,&par}) {f->close();assert(*f);}
}
