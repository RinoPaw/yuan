// Offline first-proposal C1 hazard. Never samples or runs a trajectory.
#include "lhidden/events6.hpp"
#include <array>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <iterator>
#include <numeric>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;
namespace n = lhidden;
using Weights=array<double,8>;
using Ints=array<long long,4>;
const n::Lattice grid(8);
const char hex_digit[]="0123456789abcdef";
int arm, rep, stamp;
void need(bool yes,const char* msg) {
    if(!yes)throw runtime_error(to_string(arm)+"/"+to_string(rep)+
        " t="+to_string(stamp)+": "+msg);
}
bool mat(int x){return x>=1&&x<=8;}
bool act(int x){return x>=5&&x<=8;}
bool geo(int x,int y,int d){return mat(x)&&mat(y)&&(x-1)%4!=d&&(y-1)%4!=(d^2);}
int Es[11], Ep[11][11][4], Kp[11][11][4];
double aLUT[1025][33];
uint64_t affected[64];
void prepare(){
    for(int i=0;i<64;++i)
        for(int j=0;j<64;++j)
            if(abs(i/8-j/8)+abs(i%8-j%8)<=2) affected[i]|=uint64_t(1)<<j;
    for(int x=0;x<=10;++x){
        Es[x]=12*act(x)-4*(x==10);
        for(int y=0;y<=10;++y)for(int d=0;d<4;++d){
            int k=geo(x,y,d); Kp[x][y][d]=k;
            Ep[x][y][d]=mat(x)&&mat(y)?-3-k*(13+12*(act(x)&&act(y))):
                       ((mat(x)&&y>=9)||(mat(y)&&x>=9)?-2:0);
        }
    }
    for(int e=-512;e<=512;++e)for(int k=-16;k<=16;++k)
        aLUT[e+512][k+16]=exp(-max(0.,e/20.+k*log(2.)));
}
struct State {
    array<int,64> s{}, degree{}, mask{};
    array<int,112> b{};
    n::MicroState native(bool empty)const{
        n::MicroState a;
        a.material.assign(s.begin(),s.end()); a.edge_slots.resize(112);
        if(!empty)for(int e=0;e<112;++e) if(b[e])
            a.edge_slots[e]=n::SitePair{(b[e]-1)/3,(b[e]-1)%3};
        return a;
    }
    double move_p(int i,int j,int k,int ns,int nj,int nk) const {
        const int ids[3]={i,j,k}, vs[3]={ns,nj,nk};
        int E=0,K=0;
        for(int a=0;a<3;++a){
            const int at=ids[a], prev=s[at], upd=vs[a];
            E+=Es[upd]-Es[prev];
            for(int d=0;d<4;++d){
                int z=grid.neighbor[at][d];
                if(z<0) continue;
                int l=0;while(l<3 && ids[l]!=z)++l;
                if(l<a)continue;
                int before=s[z], after=l<3?vs[l]:before;
                E+=Ep[upd][after][d]-Ep[prev][before][d];
                K+=Kp[upd][after][d]-Kp[prev][before][d];
            }
        }
        need(abs(E)<=512&&abs(K)<=16,"reaction delta table");
        return aLUT[E+512][K+16];
    }
    Weights node(int i) const {
        Weights h{};
        const int a=s[i];
        if(!mat(a)&&a!=10)return h;
        const auto& nb=grid.neighbor[i];
        if(mat(a)){
            int nx=0,nf=0,nw=0;
            for(int d=0;d<4;++d) if(nb[d]>=0){
                int x=s[nb[d]];
                nx+=act(x)&&geo(a,x,d);
                nf+=x==9;nw+=x==10;
            }
            if(a<=4){
                h[0]=nf*aLUT[512+8-12*nx][16]/2048.;
            }else{
                h[1]=nw*aLUT[512-8+12*nx][16]/2048.;
                if(arm/2==0 && (mask[i]&4))h[5]=h[1];
            }
        }
        if(a<=4)for(int j:nb)if(j>=0&&s[j]==9)for(int k:nb)if(k>=0&&s[k]==0){
            const double p=move_p(i,j,k,10,0,a+4)/6144.;
            h[2]+=p; if(degree[i])h[6]+=p;
        }
        if(a==10)for(int j:nb)if(j>=0&&s[j]==0)for(int k:nb)if(k>=0&&act(s[k])){
            const double p=move_p(i,j,k,s[k]-4,9,0)/6144.;
            h[3]+=p; if(degree[k])h[7]+=p;
        }
        return h;
    }
    int classify(int slot,int i) const {
        if(slot==3)return s[i]<=4?0:1;
        if(slot==5)return s[i]<=4?2:3;
        return -1;
    }
    uint64_t step(int slot,int i,int d,int u) {
        need(i>=0&&i<64&&slot>=0&&slot<=6,"key");
        int j=(d>=0&&d<4)?grid.neighbor[i][d]:-1, x=s[i];
        uint64_t m=affected[i];
        if(slot==0){need(x&&j>=0&&s[j]==0&&!degree[i],"move");swap(s[i],s[j]);m|=affected[j];}
        if(slot==1){need(mat(x)&&d>=0&&d<4,"rotate");s[i]=x-(x-1)%4+d;}
        if(slot==2){need(mat(x)&&d==0&&!(act(x)&&arm/2==0&&(mask[i]&4)),"flip");s[i]=act(x)?x-4:x+4;}
        if(slot==3){
            need(j>=0&&mat(x),"conversion anchor");
            if(act(x)){
                need(s[j]==10 && !(arm/2==0&&(mask[i]&4)),"conversion reverse");
                s[i]=x-4;s[j]=9;
            }else{need(s[j]==9,"conversion forward");s[i]=x+4;s[j]=10;}
            m|=affected[j];
        }
        if(slot==4){
            need(d>=0&&d<=6&&n::boundary25(grid,i),"exchange");
            if(d==6){need(x&&!act(x)&&!degree[i],"exchange out");s[i]=0;}
            else{need(!x,"exchange in");s[i]=d<4?d+1:d+5;}
        }
        if(slot==5){
            need(d>=0&&d<16&&d/4!=d%4,"transfer key");
            j=grid.neighbor[i][d/4];int k=grid.neighbor[i][d%4];
            need(j>=0&&k>=0,"transfer neighbor");m|=affected[j]|affected[k];
            if(x==10){
                need(s[j]==0&&act(s[k])&&!degree[k],"transfer reverse");
                s[i]=s[k]-4;s[j]=9;s[k]=0;
            }else{need(mat(x)&&!act(x)&&s[j]==9&&s[k]==0&&!degree[i],"transfer forward");
                s[i]=10;s[j]=0;s[k]=x+4;}
        }
        if(slot==6){
            need(j>=0&&u>=0&&u<9&&geo(x,s[j],d),"port key");
            int e=grid.edge_at[i][d], p=u/3, q=u%3;
            int val=1+(i<j?3*p+q:3*q+p);
            need(p<n::capacity(x,n::Model(arm/2)) && q<n::capacity(s[j],n::Model(arm/2)),"capacity");
            if(b[e]){
                need(b[e]==val && (mask[i]&(1<<p)) && (mask[j]&(1<<q)),"port deletion");
                b[e]=0;--degree[i];--degree[j];
            }else{
                need(!(mask[i]&(1<<p)) && !(mask[j]&(1<<q)),"port collision");
                b[e]=val;++degree[i];++degree[j];
            }
            mask[i]^=1<<p;mask[j]^=1<<q;m|=affected[j];
        }
        return m;
    }
    void native_check(const Weights& w)const{
        const auto o=native(false), e=native(true);
        auto m=n::Model(arm/2);
        need(n::legal25(grid,m,o)&&n::legal25(grid,m,e),"native legal");
        Weights measured{};
        for(int i=0;i<64;++i)for(int k:{3,5})for(int d=0;d<(k==3?4:16);++d){
            const int c=classify(k,i);
            n::Key06 key{k,i,d,0};
            auto a=n::propose(grid,m,o,key), b=n::propose(grid,m,e,key);
            need(!a.valid || b.valid,"native inequality");
            if(b.valid){
                auto v=n::probability06(grid,e,b,n::Bath25(arm%2));
                measured[c]+=v;
                if(!a.valid)measured[c+4]+=v;
                else need(n::probability06(grid,o,a,n::Bath25(arm%2))==v,"native surviving rate");
            }
        }
        for(int j=0;j<8;++j)need(abs(measured[j]-w[j])<=2e-13,"native hazard checker");
    }
};
int main(int argc,char** argv) try {
    if(argc!=4)throw runtime_error("usage: ROOT ARM REP");
    arm=stoi(argv[2]);rep=stoi(argv[3]);
    need(0<=arm&&arm<6&&0<=rep&&rep<8,"arm/rep");
    string base=string(argv[1])+"/e4/a"+to_string(arm)+"_"+to_string(rep);
    ifstream trace(base+".trace"),phys(base+".physical");
    need(bool(trace)&&bool(phys),"input");
    prepare();
    State x;array<Weights,64> per{};Weights sums{};
    array<long double,8> tot{};
    Ints obs{};
    int t,slot,i,d,u,last=0,cp=0,count=0,native=0;
    auto check=[&](){
        string line,pattern;need(bool(getline(phys,line)),"checkpoint EOF");
        istringstream str(line);long long col[44];int pos;need(bool(str>>pos>>pattern)&&pos==cp,"checkpoint time");
        string encoded;
        for(int v:x.s)encoded+=hex_digit[v];
        for(int v:x.b)encoded+=hex_digit[v];
        need(pattern==encoded,"checkpoint state");
        for(int z=2;z<=39;++z)need(bool(str>>col[z]),"checkpoint ledger");
        need(col[17]==obs[0]-obs[1]+obs[2]-obs[3]&&col[24]==count,"checkpoint C and accepted");
        need(col[37]==obs[0]+obs[1]&&col[39]==obs[2]+obs[3],"checkpoint gross");
        Weights restart{};
        for(int i=0;i<64;++i){
            auto local=x.node(i);
            for(int j=0;j<8;++j){
                need(abs(local[j]-per[i][j])<=2e-15,"local cache");
                restart[j]+=local[j];
            }
        }
        for(int j=0;j<8;++j)need(abs(restart[j]-sums[j])<=2e-11,"sum cache");
        sums=restart;
        if(cp==5000||cp%100000==0){x.native_check(sums);++native;}
    };
    while(trace>>t>>slot>>i>>d>>u){
        stamp=t;need(last<t&&t<=1000000&&i>=0&&i<64,"order");
        while(cp<t){check();cp+=5000;}
        for(int j=0;j<8;++j)tot[j]+=static_cast<long double>(sums[j])*(t-last);
        int c=x.classify(slot,i);if(c>=0)++obs[c];
        uint64_t m=x.step(slot,i,d,u);
        while(m){
            int z=__builtin_ctzll(m); m&=(m-1);
            auto new_w=x.node(z);
            for(int j=0;j<8;++j)sums[j]+=new_w[j]-per[z][j];
            per[z]=new_w;
        }
        last=t;++count;
    }
    need(trace.eof(),"trace syntax");for(int j=0;j<8;++j)tot[j]+=static_cast<long double>(sums[j])*(1000000-last);
    while(cp<=1000000){check();cp+=5000;}
    string tail;need(!getline(phys,tail)&&phys.eof(),"physical trailer");
    need(abs(tot[4])<=1e-10&&(arm/2==0||abs(tot[5])<=1e-10),"blocked invariants");
    for(int j=4;j<8;++j)need(tot[j]>=-1e-10,"negative blocking");
    cout<<arm<<' '<<rep<<' '<<cp/5000<<' '<<native;
    for(auto v:obs)cout<<' '<<v;
    cout<<fixed<<setprecision(9);
    for(int j=0;j<4;++j)cout<<' '<<tot[j]-tot[j+4];
    for(int j=0;j<4;++j)cout<<' '<<tot[j];
    for(int j=4;j<8;++j)cout<<' '<<tot[j];
    cout<<'\n';return 0;
} catch(exception& e){cerr<<e.what()<<'\n';return 1;}
