// Second observer. No selection or identity code imported from effect.cpp.
#define V32_LIBRARY
#include "v32.cpp"

struct EdgeRecord {int from=0, at=0, lost=0, u=0, v=0;};
struct Flow {int total=0, swap=0, ready=0, matched=0, first=0;};
int md(int a,int b) {return abs(a/8-b/8)+abs(a%8-b%8);}

array<int,3> profile(const KineticWorld& w,int b) {
    auto [x,y,dir]=w.edges[b];
    int n=0,ready=0;
    for (int s : {x,y}) for (int h:w.eid[s]) {
        if (h<0 || h==b) continue;
        if (w.bits[h]) {++n; continue;}
        if (!w.eligible(h)) continue;
        for (int i:{w.edges[h][0],w.edges[h][1]}) {
            if (w.g[i]<1 || w.g[i]>4) continue;
            for (int j:w.nb[i]) ready+=j>=0 && w.g[j]==9;
        }
    }
    return {int(w.inner(x))+int(w.inner(y)),n,ready};
}

int control(const KineticWorld& w,int b,array<int,3> criteria) {
    auto [x,y,dir]=w.edges[b];
    for (unsigned i=0;i<w.bits.size();i++) if (w.bits[i]) {
        auto [s,t,d]=w.edges[i];
        if (md(s,x)>2 && md(s,y)>2 && md(t,x)>2 && md(t,y)>2 && profile(w,i)==criteria)
            return int(i);
    }
    return -1;
}

int main(int argc,char** argv) {
    if (argc!=4) return 2;
    string path=argv[3];
    ofstream counts(path+".counts"),sel(path+".states"),wins(path+".windows"),last(path+".parent");
    for(int h=stoi(argv[1]);h<stoi(argv[2]);h++) {
        KineticWorld w(8,2,h/384,174001+h);
        vector<EdgeRecord> records(w.bits.size());
        array<int,64> tag{};
        int serial=0;
        Flow flow[4][3][2]{}, prefix[4]{};
        for (int t=1;t<=1000000;++t) {
            auto e=w.sample();
            if (!e.q) continue;
            int a=e.key.a;
            auto [i,j,k]=e.site.p;
            if (a==0) swap(tag[i],tag[j]);
            if (a==5) swap(tag[i],tag[k]);
            if (a==4) {
                if (mat(w.g[i])) tag[i]=0;
                if (mat(e.site.v[0])) tag[i]=++serial;
            }
            w.apply_rel(e,t,nullptr);
            if (e.bit<0) continue;
            int b=e.bit;
            auto [x,y,dir]=w.edges[b];
            assert(tag[x] && tag[y]);
            auto old=records[b];
            if (!w.bits[b]) {
                assert(old.u==tag[x] && old.v==tag[y] && old.at && !old.lost);
                records[b].lost=t;
                continue;
            }
            records[b]={a,t,0,tag[x],tag[y]};
            if (t<200000) continue;
            int win=min((t-200000)/200000,3);
            auto& f=flow[win][old.from ? old.from-5 : 0][a-6];
            auto& pre=prefix[win];
            f.total++;
            if (!pre.first) pre.total++;
            if (!old.lost || (tag[x]==old.u && tag[y]==old.v) || (tag[x]==old.v && tag[y]==old.u)) continue;
            f.swap++;
            if (!pre.first) pre.swap++;
            auto criteria=profile(w,b);
            if (!criteria[2]) continue;
            f.ready++;
            if (!pre.first) pre.ready++;
            int d=control(w,b,criteria);
            if (d<0) continue;
            f.matched++;
            if (pre.first) continue;
            f.first++; pre.first++;
            sel<<h<<','<<win<<','<<t<<','<<b<<','<<d<<','<<a<<','<<old.from<<','<<old.at<<','
               <<old.lost<<','<<old.u<<','<<old.v<<','<<tag[x]<<','<<tag[y]<<','
               <<criteria[0]<<','<<criteria[1]<<','<<criteria[2]<<','<<w.E<<','<<w.K<<','<<w.B
               <<','<<w.config()<<','<<w.bitstr()<<'\n';
        }
        w.check();
        last<<h<<' '<<serial<<' ';w.snap(last,1000000);
        last<<w.relation_hash<<' '<<w.hash<<' '<<w.rng<<'\n';
        for(int win=0;win<4;++win) {
            auto p=prefix[win];
            wins<<h<<','<<win<<','<<p.total<<','<<p.swap<<','<<p.ready<<','<<p.first<<'\n';
            for(int u=0;u<3;u++) for(int v=0;v<2;v++) {
                auto f=flow[win][u][v];
                counts<<h<<','<<win<<','<<(u ? u+5 : 0)<<','<<v+6<<','<<f.total<<','<<f.swap
                      <<','<<f.ready<<','<<f.matched<<','<<f.first<<'\n';
            }
        }
    }
    for (auto ptr : {&counts,&sel,&wins,&last}) {ptr->close();assert(*ptr);}
}
