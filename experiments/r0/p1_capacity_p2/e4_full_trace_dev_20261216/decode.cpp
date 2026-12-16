// Read-only consistency audit on the preserved E4 batch. No native emitter.
// Reuses the E3 reference guard (not independent physics) and standard MT.
// Uses own bounded draws, key decoding and whole-state acceptance calculation.
#include "l8_reference.hpp"
#include <fstream>
#include <random>
#include <sstream>
#include <stdexcept>
#include <string>

using namespace lh8;
using U64=uint64_t;
static string lane;
static int tick;
static void check(bool ok, const char* msg) {
    if(!ok)throw runtime_error(lane+" t="+to_string(tick)+" "+msg);
}
struct Words {
    mt19937_64 mt;
    U64 count=0, extra=0;
    explicit Words(U64 seed):mt(seed){}
    U64 next(){++count;return mt();}
    int bounded(U64 size){
        // Uniform high product of a raw word and size, rejecting the low sliver.
        U64 low_skip=(U64(0)-size)%size;
        for(;;) {
            __uint128_t product=__uint128_t(next())*size;
            if(U64(product)>=low_skip)return int(product>>64);
            ++extra;
        }
    }
    Key decode(){
        int anchor=bounded(64),slot=bounded(8);
        Key k{slot,anchor};
        if(slot==4) k.o=bounded(7);
        else if(slot==5){
            // Enumerate 12 ordered distinct directions, not 16.
            int index=bounded(12);
            for(int a=0;a<4;++a)
                for(int b=0;b<4;++b)
                    if(a!=b&&index--==0){k.o=4*a+b;return k;}
            throw runtime_error("slot5");
        }else if(slot!=2&&slot!=7){
            k.o=bounded(4);
            if(slot==6)k.u=bounded(9);
        }
        return k;
    }
};

static void snapshot(ifstream& in,const State& s,const Words& w){
    string line,hex,record;int t;
    check(bool(getline(in,line)),"missing checkpoint");
    istringstream f(line);
    check(bool(f>>t>>record)&&t==tick,"checkpoint time");
    for(auto a:s.s)hex+="0123456789abcdef"[a];
    for(auto a:s.b)hex+="0123456789abcdef"[a];
    check(hex==record,"state");
    // Ledger and FNV already independently checked by replay.cpp.
    string skip;for(int j=0;j<41;++j)check(bool(f>>skip),"short ledger");
    ostringstream out;out<<w.mt;
    istringstream rebuilt(out.str());
    U64 x,y;
    for(int j=0;j<313;++j)
        check(bool(f>>x)&&bool(rebuilt>>y)&&x==y,"random state/cursor");
    check(!(f>>skip)&&!(rebuilt>>skip),"state trailer");
}

static void audit(int a,int k){
    lane="e4/a"+to_string(a)+"_"+to_string(k);
    U64 seed=2026121625ULL+8*a+k;
    int m=a/2,d=a%2;
    Words r(seed);
    ifstream phys(lane+".physical"),tr(lane+".trace");
    check(phys&&tr,"files");
    State x;
    auto s=scan(x,m);
    int bad=0,rejected=0,accepted=0,checkpoints=1;
    tick=0;snapshot(phys,x,r);
    for(tick=1;tick<=1000000;++tick){
        auto key=r.decode();
        auto event=propose(x,s,m,key);
        if(!event)++bad;
        else{
            auto& after=event->after;
            const auto delta=sub(after.whole,s.whole);
            int work=key.slot==4?-20*delta[0]+(d?24:6)*delta[1]+(d?-12:6)*delta[2]:0;
            double exponent=(after.E-s.E-work)/20.0+(after.K-s.K)*log(2.);
            double coin=(r.next()>>11)*0x1p-53;
            if(coin<exp(-max(0.,exponent))){
                string line,extra;
                int t,b,i,o,u;
                check(bool(getline(tr,line)),"missing accept");
                istringstream row(line);
                check(bool(row>>t>>b>>i>>o>>u)&&!(row>>extra)
                    &&t==tick&&b==key.slot&&i==key.i&&o==key.o&&u==key.u,"accept tuple");
                x=event->y;s=after;++accepted;
            }else ++rejected;
        }
        if(tick%5000==0){snapshot(phys,x,r);++checkpoints;}
    }
    string extra;
    check(!getline(phys,extra)&&phys.eof()&&!getline(tr,extra)&&tr.eof(),"file trailer");
    check(bad+rejected+accepted==1000000&&checkpoints==201,"coverage");
    cout<<lane<<' '<<seed<<' '<<bad<<' '<<rejected<<' '<<accepted<<' '<<checkpoints
        <<' '<<r.count<<' '<<r.extra<<endl;
}
int main()try{
    cout<<"chain seed invalid legal_rejected accepted checkpoints raw_words extra_bounded_words"<<endl;
    for(int a=0;a<6;++a)for(int k=0;k<8;++k)audit(a,k);
    return 0;
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
