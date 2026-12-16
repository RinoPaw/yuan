// C++17. Stand-alone replay of accepted events, not a sampler.
// Uses the specification and the independent Python replay's field conventions.
// No native headers, RNG, transition routine, or precomputed native ledgers.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;
using L = long long;
using V = array<L,4>;
struct State {array<int,64> x{}; array<int,112> bond{};};
int now, model, bath;
string prefix;
void need(bool c,const char* diagnostic) {
    if(!c) throw runtime_error(prefix+" @"+to_string(now)+" "+diagnostic);
}
bool active(int z){return z>=5 && z<=8;}
bool material(int z){return z>=1 && z<=8;}
V inventory(int z){return {material(z),z==9,z==10,active(z)};}
int valence(int z){return !material(z)?0:model==0?2+active(z):1+model;}
bool inner(int i){return i>=8 && i<56 && i%8!=0 && i%8!=7;}
struct Edge {int i,j,d;};
vector<Edge> grid;
int withdir[64][4];
void setup(){
    for(auto& v:withdir) fill(v,v+4,-1);
    for(int i=0;i<64;++i){
        for(int d:{0,3}){
            if((d==0 && i%8==7)||(d==3 && i>=56)) continue;
            int j=i+(d==0?1:8);
            withdir[i][d]=withdir[j][d^2]=int(grid.size());
            grid.push_back({i,j,d});
        }
    }
    need(grid.size()==112,"grid");
}
int other(int i,int dir){
    need(0<=dir && dir<4 && withdir[i][dir]>=0,"neighbor");
    Edge p=grid[withdir[i][dir]];return p.i+p.j-i;
}
bool allowed(int u,int v,int d){
    return material(u)&&material(v)&&(u-1)%4!=d&&(v-1)%4!=(d^2);
}
struct Stats {V all{}, inside{}; int E=0,K=0,B=0,tri=0,legal=0;};
Stats inspect(const State& s){
    Stats w; int used[64]={}; int degree[64]={};
    for(int i=0;i<64;++i){
        int z=s.x[i];need(0<=z&&z<=10,"material");
        auto c=inventory(z);
        for(int q=0;q<4;++q){w.all[q]+=c[q];if(inner(i)) w.inside[q]+=c[q];}
        w.E+=12*active(z)-4*(z==10);
    }
    for(int e=0;e<112;++e){
        auto [i,j,d]=grid[e]; int x=s.x[i],y=s.x[j],b=s.bond[e];
        bool ok=allowed(x,y,d);
        w.K+=ok;
        if(material(x)&&material(y)) w.E-=3+ok*(13+12*(active(x)&&active(y)));
        else if((material(x)&&y>=9)||(material(y)&&x>=9)) w.E-=2;
        if(!b) continue;
        int p=(b-1)/3,q=(b-1)%3;
        need(ok&&b>=1&&b<=9&&p<valence(x)&&q<valence(y),"occupied port");
        need(!(used[i]&(1<<p))&&!(used[j]&(1<<q)),"duplicate port");
        used[i]|=1<<p;used[j]|=1<<q;++degree[i];++degree[j];++w.B;
    }
    int count=0;
    for(int i=0;i<64;++i){
        need(degree[i]<=valence(s.x[i]),"valence");
        count+=degree[i];w.tri+=degree[i]==3;
    }
    need(count==2*w.B&&(!w.tri||model!=1),"degree/trivalent");
    for(int e=0;e<112;++e) if(!s.bond[e]){
        auto [i,j,d]=grid[e];
        if(allowed(s.x[i],s.x[j],d))
            w.legal+=(valence(s.x[i])-degree[i])*(valence(s.x[j])-degree[j]);
    }
    return w;
}
struct Ledger {
    V cross{}, react{}, X{}; L C=0,S=0,work=0,Q=0,DK=0,birth=0,death=0,accepted=0,peak=0;
    array<L,8> slots{};
    uint64_t hash=1469598103934665603ULL;
    void add(uint64_t val){
        // Each input is non-negative and fits in the recorded 64 bits.
        for(int n=0;n<8;++n){hash^=val&255;hash*=1099511628211ULL;val>>=8;}
    }
};
struct Expo {
    L support=0,ticks=0;
    double hi=0,lo=0;
    void dwell(int pnum,int t){
        need(pnum>=0&&pnum<=9216&&t>=0,"support");
        double p=pnum/9216.;
        support+=L(pnum)*t;ticks+=t;
        hi+=t*log1p(p*0.1);lo+=t*log1p(-p/11.);
    }
    double logE(L events)const{
        double a=events*log(1.1)-hi,b=-events*log(1.1)-lo;
        return max(a,b)+log1p(exp(-abs(a-b)))-log(2.);
    }
};
void advance(State& s, Stats& w, Ledger& led, int a,int i,int o,int u){
    need(0<=i&&i<64&&a>=0&&a<=6,"key");
    need(a==6||u==0,"stray port");need(a!=2||o==0,"stray direction");
    State next=s;
    vector<pair<int,int>> carriers;
    int z=s.x[i];
    if(a==0){
        int j=other(i,o);need(z&&s.x[j]==0,"move");
        swap(next.x[i],next.x[j]);carriers={{i,j}};
    }else if(a==1){
        need(material(z)&&0<=o&&o<4&&o!=(z-1)%4,"rotate");
        next.x[i]=z-(z-1)%4+o;
    }else if(a==2){
        need(material(z),"flip");
        next.x[i]=active(z)?z-4:z+4;carriers={{i,i}};
    }else if(a==3){
        int j=other(i,o);
        if(z>=1&&z<=4&&s.x[j]==9){next.x[i]=z+4;next.x[j]=10;}
        else{need(active(z)&&s.x[j]==10,"reaction");next.x[i]=z-4;next.x[j]=9;}
        carriers={{i,i},{j,j}};
    }else if(a==4){
        need(!inner(i)&&o>=0&&o<7,"boundary");
        if(o==6){need((z>=1&&z<=4)||z>=9,"removal");next.x[i]=0;}
        else{need(!z,"insertion");next.x[i]=o<4?o+1:5+o;}
    }else if(a==5){
        need(o>=0&&o<16&&o/4!=o%4,"reaction directions");
        int j=other(i,o/4),k=other(i,o%4);
        if(z>=1&&z<=4){
            need(s.x[j]==9&&!s.x[k],"transfer");
            next.x[i]=10;next.x[j]=0;next.x[k]=z+4;carriers={{i,k},{j,i}};
        }else{
            need(z==10&&!s.x[j]&&active(s.x[k]),"reverse transfer");
            next.x[i]=s.x[k]-4;next.x[j]=9;next.x[k]=0;carriers={{k,i},{i,j}};
        }
    }else{
        int j=other(i,o),e=withdir[i][o];
        need(0<=u&&u<9&&allowed(z,s.x[j],o),"link");
        int code=1+(i<j?u:3*(u%3)+u/3);
        if(s.bond[e]){need(s.bond[e]==code&&w.B>0,"wrong deletion");next.bond[e]=0;}
        else{need(w.legal>0,"birth has zero support");next.bond[e]=code;}
    }
    Stats v=inspect(next);const int db=v.B-w.B;
    need(a==6?abs(db)==1:db==0,"edge delta");
    V dx{},cx{},rx{};
    int c=(a==3||a==5)?(z>=1&&z<=4?1:-1):0;
    int h=a==2?(active(z)?-1:1):0;
    if(a==4) for(int q=0;q<4;++q) dx[q]=inventory(next.x[i])[q]-inventory(z)[q];
    V delta={dx[0],dx[1]-c,dx[2]+c,c+h};
    for(auto [src,dst]:carriers){
        auto before=inventory(s.x[src]),after=inventory(next.x[dst]);
        for(int q=0;q<4;++q){
            cx[q]+=(inner(dst)-inner(src))*(after[q]+before[q]);
            rx[q]+=(inner(dst)+inner(src))*(after[q]-before[q]);
        }
    }
    for(int q=0;q<4;++q){
        need(delta[q]==v.all[q]-w.all[q],"global delta");
        need(cx[q]+rx[q]==2*(v.inside[q]-w.inside[q]),"regional delta");
        led.cross[q]+=cx[q];led.react[q]+=rx[q];led.X[q]+=dx[q];
    }
    L work=-20*dx[0]+(bath?24:6)*dx[1]+(bath?-12:6)*dx[2];
    led.C+=c;led.S+=h;led.work+=work;led.Q+=v.E-w.E-work;led.DK+=v.K-w.K;
    led.birth+=db>0;led.death+=db<0;++led.accepted;++led.slots[a];
    led.peak=max(led.peak,L(v.tri));
    for(int val:{now,a,i,o,u})led.add(val);
    for(int val:next.x)led.add(val);
    for(int val:next.bond)led.add(val);
    s=next;w=v;
}
void snapshot(istream& phys,int t,const State& s,const Stats& w,const Ledger& l){
    string line,encoded,hex;
    need(bool(getline(phys,line)),"missing snapshot");
    istringstream in(line);int time;
    need(bool(in>>time>>encoded)&&time==t,"snapshot time");
    for(int x:s.x) hex+="0123456789abcdef"[x];
    for(int x:s.bond)hex+="0123456789abcdef"[x];
    need(hex==encoded,"packed state");
    auto val=[&](L x){L y;need(bool(in>>y)&&x==y,"checkpoint ledger");};
    val(w.E);val(w.K);val(w.B);
    for(auto v:{w.all,w.inside,l.X})for(L x:v)val(x);
    for(L x:{l.C,l.S,l.work,l.Q,l.DK,l.birth,l.death,l.accepted,l.peak})val(x);
    for(auto v:{l.cross,l.react})for(L x:v)val(x);
    for(L x:l.slots)val(x);
    uint64_t hash;need(bool(in>>hash)&&hash==l.hash,"event fingerprint");
    uint64_t word=0;for(int i=0;i<313;++i)need(bool(in>>word),"RNG snapshot truncated");
    string extra;need(word<=312&&!(in>>extra),"RNG cursor/extra fields");
}
int main(int argc,char**argv)try{
    need(argc==5,"prefix model bath ticks");
    prefix=argv[1];model=stoi(argv[2]);bath=stoi(argv[3]);int n=stoi(argv[4]);
    need(model>=0&&model<=2&&bath>=0&&bath<=1&&(n==100000||n==1000000),"arm");
    setup();
    ifstream tr(prefix+".trace"),phys(prefix+".physical");need(tr&&phys,"files");
    State s;Stats w=inspect(s);Ledger led;Expo add,del;
    int checkpoint=0,prev=0;
    auto emit=[&](int end){
        while(checkpoint<=end){snapshot(phys,checkpoint,s,w,led);checkpoint+=5000;}
    };
    string line;
    while(getline(tr,line)){
        istringstream in(line);int a,i,o,u;string extra;
        need(bool(in>>now>>a>>i>>o>>u)&&!(in>>extra)&&prev<now&&now<=n,"malformed event");
        emit(now-1);
        add.dwell(w.legal,now-prev);del.dwell(w.B,now-prev);
        advance(s,w,led,a,i,o,u);
        prev=now;
    }
    need(tr.eof(),"trace read failure");
    emit(n);need(!getline(phys,line)&&phys.eof(),"physical trailer");
    add.dwell(w.legal,n-prev);del.dwell(w.B,n-prev);
    need(add.ticks==n&&del.ticks==n,"time accounting");
    cout<<prefix<<' '<<n<<' '<<led.accepted<<' '<<n/5000+1<<' '<<led.peak<<' '
        <<led.birth<<' '<<led.death<<' '<<add.support<<' '<<del.support<<' '
        <<setprecision(17)<<add.logE(led.birth)<<' '<<del.logE(led.death)<<' '<<led.hash;
    for(L x:led.slots)cout<<' '<<x;
    cout<<'\n';return 0;
}catch(const exception& x){cerr<<x.what()<<'\n';return 1;}
