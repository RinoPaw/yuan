// Controlled interventions after a natural R1 birth. All dynamics use v32.cpp.
#define V32_LIBRARY
#include "v32.cpp"

struct Group {
    int target, l0, l1, r0, r1;
};

bool touches(array<int,3> e, int x, int y) {
    return (e[0]==x && e[1]==y) || (e[0]==y && e[1]==x);
}

bool select_group(const KineticWorld& w, int b, Group& group) {
    auto [x,y,d]=w.edges[b];
    vector<int> near, far;
    auto dist=[&](int i,int j) {return abs(i%w.L-j%w.L)+abs(i/w.L-j/w.L);};
    for (int k=0;k<int(w.bits.size());++k) {
        if (!w.bits[k] || k==b) continue;
        auto [u,v,dir]=w.edges[k];
        int gap=min({dist(u,x),dist(u,y),dist(v,x),dist(v,y)});
        if (!gap) near.push_back(k);
        if (gap>=2) far.push_back(k);
    }
    if (near.size()<2 || far.size()<2) return false;
    group={b,near[0],near[1],far[0],far[1]};
    return true;
}

void remove_edge(KineticWorld& w,int b) {
    auto [i,j,d]=w.edges[b];
    auto e=w.propose_rel(6,i,d);
    assert(e.q==21 && e.bit==b && w.bits[b] && !e.de && !e.dk && !e.w);
    w.apply_rel(e,0,nullptr);
}

// Check both endpoint orientations. No dependence on the other occupied bits.
bool ready(const KineticWorld& w,int b) {
    for (int i : {w.edges[b][0],w.edges[b][1]}) for (int o=0;o<16;o++) {
        auto e=w.propose_rel(7,i,o);
        if (e.q && e.bit==b && !w.bits[b]) return true;
    }
    return false;
}

void follow(int& x,const KineticWorld& w,const RelEvent& e) {
    if (x<0) return;
    auto [i,j,k]=e.site.p;
    if (e.key.a==0 && x==i) x=j;
    else if (e.key.a==4 && x==i) {
        assert(!e.site.v[0]);
        x=-1;
    } else if (e.key.a==5) {
        int source=mat(w.g[i]) ? i : k;
        if (x==source) x=(source==i ? k : i);
    }
}

void branch(const KineticWorld& parent,Group a,int h,int window,int rep,int m,char arm,
            bool support,ostream& out) {
    KineticWorld w=parent;
    w.law=m;
    int seed=1531001+16*h+4*window+rep;
    w.rng.seed(seed);
    auto [x,y,d]=w.edges[a.target];
    remove_edge(w,a.target);
    if (arm=='L') {remove_edge(w,a.l0); remove_edge(w,a.l1);}
    if (arm=='R') {remove_edge(w,a.r0); remove_edge(w,a.r1);}
    w.check();
    assert(w.B==parent.B-(arm=='T'?1:3) && w.K==parent.K && w.E==parent.E &&
           w.W==parent.W && w.g==parent.g && ready(w,a.target)==support);
    const int ends[]={4096,32768,65536};
    int t=0;
    for (int phase=0;phase<3;phase++) {
        bool chem=false,passive=false,spatial=false;
        I other=0,tagged=0,direct2=0,abswork=0;
        auto initial=w.accepted8;
        I W=w.W, B=w.cbirth, start2=w.ichem2[2];
        while (t<ends[phase]) {
            ++t;
            auto e=w.sample();
            if (!e.q) continue;
            if (e.bit>=0) {
                bool pair=touches(w.edges[e.bit],x,y);
                if (!w.bits[e.bit]) {
                    spatial |= e.bit==a.target;
                    if (e.key.a==6) passive |= pair;
                    if (e.key.a==7) {
                        chem |= pair;
                        tagged+=pair;
                        other+=!pair;
                    }
                }
                if (e.key.a==7 && pair) direct2+=w.regional(e.site).second[2];
            }
            follow(x,w,e);
            follow(y,w,e);
            abswork+=abs(e.w);
            w.apply_rel(e,t,nullptr);
            assert((x<0 || mat(w.g[x])) && (y<0 || mat(w.g[y])) && (x<0 || x!=y));
        }
        w.check();
        assert(other+tagged==w.cbirth-B);
        I slot7=w.accepted8[7]-initial[7];
        I gross=slot7+w.accepted8[3]-initial[3]+w.accepted8[5]-initial[5];
        out<<h<<','<<window<<','<<rep<<','<<m<<','<<arm<<','<<phase<<','<<seed<<','
           <<support<<','<<chem<<','<<passive<<','<<spatial<<','<<(x>=0 && y>=0)<<','
           <<other<<','<<w.bits[a.l0]+w.bits[a.l1]<<','<<w.ichem2[2]-start2-direct2<<','
           <<slot7<<','<<w.W-W<<','<<abswork<<','<<gross<<','<<w.relation_hash<<'\n';
    }
}

int main(int argc,char** argv) {
    if (argc!=4) return 2;
    int first=stoi(argv[1]), last=stoi(argv[2]);
    assert(0<=first && first<last && last<=512);
    string prefix=argv[3];
    ofstream selected(prefix+".selected"), obs(prefix+".branches"), parents(prefix+".parents");
    assert(selected && obs && parents);
    for (int h=first;h<last;h++) {
        KineticWorld w(8,0,h/256,139001+h);
        array<bool,4> used{};
        for (int t=1;t<=1000000;t++) {
            auto e=w.sample();
            if (e.q) w.apply_rel(e,t,nullptr);
            if (t%5000==0) w.check();
            if (t<200000 || !e.q || e.key.a!=7 || !w.bits[e.bit]) continue;
            int window=min(3,t/200000-1);
            Group a{};
            if (used[window] || !select_group(w,e.bit,a)) continue;
            used[window]=true;
            w.check();
            auto damaged=w;
            remove_edge(damaged,e.bit);
            bool support=ready(damaged,e.bit);
            selected<<h<<','<<window<<','<<t<<','<<e.bit<<','<<a.l0<<','<<a.l1<<','
                    <<a.r0<<','<<a.r1<<','<<support<<','<<w.E<<','<<w.K<<','<<w.B
                    <<','<<w.config()<<','<<w.bitstr()<<'\n';
            for (int rep=0;rep<4;rep++) for (int m=0;m<3;m++) for (char arm : {'T','L','R'})
                branch(w,a,h,window,rep,m,arm,support,obs);
        }
        parents<<h<<' '<<139001+h<<' ';
        w.snap(parents,1000000);
        parents<<w.relation_hash<<' '<<w.hash<<' '<<w.rng<<'\n';
    }
    selected.close(); obs.close(); parents.close();
    assert(selected && obs && parents);
}
