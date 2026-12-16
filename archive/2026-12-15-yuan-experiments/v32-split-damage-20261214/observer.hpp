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

