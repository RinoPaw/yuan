// Replay existing parent seeds without forking. No effect.cpp or split.cpp routines.
#include "observer.hpp"
#include <set>

int main() {
    ios::sync_with_stdio(false);
    int h;
    while (cin >> h) {
        assert(0<=h && h<32768);
        KineticWorld w(8,2,h>=8192,85000000+h);
        vector<EdgeRecord> edge(w.bits.size());
        array<int,64> tag{};
        int serial=0;
        Flow pre;
        for (int t=1;t<=1000000;++t) {
            auto e=w.sample();
            if (!e.q) continue;
            int a=e.key.a;
            // Track the moved carrier from occupied sites before and after the event.
            int from=-1, to=-1;
            for (int j=0;j<e.site.n;++j) {
                int i=e.site.p[j];
                bool before=mat(w.g[i]), after=mat(e.site.v[j]);
                assert(before==(tag[i]!=0));
                if (before && !after) {assert(from<0); from=i;}
                if (after && !before) {assert(to<0); to=i;}
            }
            if (a==4) {
                if (from>=0) tag[from]=0;
                if (to>=0) tag[to]=++serial;
            } else if (from>=0 || to>=0) {
                assert(from>=0 && to>=0 && (a==0 || a==5));
                tag[to]=tag[from];
                tag[from]=0;
            }
            w.apply_rel(e,t,nullptr);
            if (e.bit<0 || pre.first) continue;
            int b=e.bit;
            auto [x,y,k]=w.edges[b];
            auto& row=edge[b];
            assert(tag[x] && tag[y] && tag[x]!=tag[y]);
            if (!w.bits[b]) {
                assert(row.at && !row.lost && row.u==tag[x] && row.v==tag[y]);
                row.lost=t;
                continue;
            }
            auto old=row;
            row={a,t,0,tag[x],tag[y]};
            if (t<200000 || a!=7 || old.from!=7) continue;
            assert(old.lost);
            ++pre.total;
            if (set<int>{tag[x],tag[y]}==set<int>{old.u,old.v}) continue;
            ++pre.swap;
            auto sig=profile(w,b);
            if (!sig[2]) continue;
            ++pre.ready;
            int d=control(w,b,sig);
            if (d<0) continue;
            pre.first=1;
            cout<<"S "<<h<<",0,"<<t<<','<<b<<','<<d<<",7,7,"<<old.at<<','<<old.lost
                <<','<<old.u<<','<<old.v<<','<<tag[x]<<','<<tag[y]<<','<<sig[0]<<','<<sig[1]
                <<','<<sig[2]<<','<<w.E<<','<<w.K<<','<<w.B<<','<<w.config()<<','<<w.bitstr()<<'\n';
        }
        w.check();
        cout<<"W "<<h<<",0,"<<pre.total<<','<<pre.swap<<','<<pre.ready<<','<<pre.first<<'\n';
        cout<<"P "<<h<<' '<<serial<<' ';w.snap(cout,1000000);
        cout<<"H "<<h<<' '<<w.relation_hash<<' '<<w.hash<<'\n';
    }
}
