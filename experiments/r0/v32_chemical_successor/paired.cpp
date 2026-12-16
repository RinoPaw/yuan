// Eligibility defined by the consecutive formation channels, never by a future result.
#include "effect_core.hpp"
int main(int argc,char** argv) {
    if (argc!=4) return 2;
    int start=stoi(argv[1]),end=stoi(argv[2]);string path=argv[3];
    assert(0<=start && start<end && end<=16384);
    ofstream sel(path+".selected"),win(path+".windows"),haz(path+".hazards"),
             out(path+".branches"),par(path+".parents");
    assert(sel && win && haz && out && par);
    haz<<setprecision(17); out<<setprecision(17);
    for (int h=start;h<end;h++) {
        KineticWorld w(8,2,h/8192,73100000+h);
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
