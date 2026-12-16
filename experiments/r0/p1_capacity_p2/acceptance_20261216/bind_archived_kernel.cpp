// Deterministic post-hoc evidence binding only. Input = previously exported native
// records and archived state/quotient catalogs. No sampler entry point or RNG.
#ifdef NDEBUG
#error assertions required
#endif
#include "static_contract.hpp"
#include <sstream>
#include <limits>
#include <cstring>
#include <numeric>
#include <tuple>
#include <cmath>
#include <cstddef>
using u32=uint32_t;
using u16=uint16_t;
struct Record {
    u32 x,y; u16 key,inv,w;
    int8_t de,dk,dm,df,dw,da,db,h0,h1,toggle;
    double a0,a1,p0,p1;
};
static_assert(sizeof(Record)==56 && offsetof(Record,a0)==24);
template<class T> vector<T> readbin(const string& p){
    ifstream f(p,ios::binary|ios::ate); assert(f);
    size_t n=f.tellg(); assert(n%sizeof(T)==0);
    vector<T> d(n/sizeof(T)); f.seekg(0); f.read((char*)d.data(),n); assert(f); return d;
}
template<class T> void put(const string& p,const vector<T>& d){
    ofstream f(p,ios::binary); f.write((const char*)d.data(),d.size()*sizeof(T)); f.close(); assert(f);
}
S decode(u32 w){
    S x; for(int i=0;i<4;i++){x.s[i]=(w>>(4*i))&15; x.b[i]=int((w>>(16+4*i))&15)-1;}
    return x;
}
u16 label(Key k){return (k.i<<11)|(k.a<<8)|(k.o<<4)|k.u;}
using Row=array<int,7>;
Row stat(const Info& v){return {v.e,v.k,v.M,v.F,v.W,v.A,v.B};}
struct Ref {
    int n=0; Row r{};
    bool operator==(const Ref& o)const{return n==o.n&&r==o.r;}
};
using Channel=array<int,3>;
using Rows=unordered_map<int,Ref>;
void check_catalog(const string& path,const Rows& rows){
    ifstream f(path);assert(f); Rows old; int i,n;
    while(f>>i>>n){Ref r; r.n=n; for(int& v:r.r) f>>v; assert(f && old.emplace(i,r).second);}
    assert(f.eof() && rows==old);
}
int main(int argc,char** argv){
    assert(argc==5); init(); ios::sync_with_stdio(false); cin.tie(nullptr);
    const int m=stoi(argv[1]); assert(0<=m && m<3);
    const string base=to_string(m), eq=string(argv[2])+"/"+base, cal=string(argv[3])+"/"+base, nat=argv[4];
    const auto keys=readbin<u32>(cal+".keys"); const auto logw=readbin<double>(cal+".logw");
    const auto native=readbin<u32>(nat+".states"); const auto rawkeys=readbin<u16>(nat+".keys");
    const int n=keys.size(); assert(n>0 && int(logw.size())==n && int(native.size())==n);
    vector<Key> menu; every_key([&](Key k){menu.push_back(k);});
    assert(menu.size()==276 && rawkeys.size()==menu.size());
    for(int k=0;k<276;k++)assert(rawkeys[k]==label(menu[k]) && (!k || rawkeys[k]>rawkeys[k-1]));
    vector<int> orbit(n); unordered_map<u32,int> group,index; index.reserve(n*2);
    Rows orbits,macros; unordered_map<U,int> projection;
    auto count=[](Ref& r,const Row& vals){if(!r.n)r.r=vals;assert(vals==r.r);++r.n;};
    for(int h=0;h<n;h++){
        u32 w=keys[h]; assert(index.emplace(w,h).second); S x=decode(w);
        assert(valid(x,m) && pack(x)==w);
        auto [it,add]=group.emplace(canon(x,m),group.size()); int a=it->second; orbit[h]=a;
        auto z=info(x); double ell=(-z.e-20*z.M+6*z.F+6*z.W)/20.-z.k*log(2.);
        assert(ell==logw[h]); int grid=0,bits=0;
        for(int j=3;j>=0;j--){grid=grid*11+x.s[j]; bits|=(x.b[j]>=0)<<j;}
        int b=16*grid+bits; ++projection[(U(a)<<32)|b];
        count(orbits[a],stat(z)); count(macros[b],stat(z));
    }
    check_catalog(eq+".states",orbits); check_catalog(eq+".macro",macros);
    assert(macros.size()==43553 && group.size()==orbits.size());
    auto intersections=projection.size();
    {ifstream f(eq+".projection"); assert(f); int a,b,c;
     while(f>>a>>b>>c){U item=(U(a)<<32)|b; assert(projection.at(item)==c);projection.erase(item);}
     assert(f.eof()&&projection.empty());}
    vector<vector<Channel>> rows(group.size()); long long reps=0;
    {ifstream f(eq+".events"); assert(f); int i,j,a,w;
     while(f>>i>>j>>a>>w){rows.at(i).push_back({j,a,w});++reps;}assert(f.eof());}
    for(auto& v:rows) sort(v.begin(),v.end());
    vector<int> ptr(n+1,0); long long total=0;
    for(int h=0;h<n;h++){auto& v=rows.at(orbit[h]);total+=v.size();ptr[h+1]=total;}
    vector<int> targets(total);vector<u16> wght(total);
    vector<Channel> seen;seen.reserve(276);
    for(int r=0;r<n;r++){
        u32 s=native[r];assert(!r||native[r-1]<s); int h=index.at(s);S x=decode(s);
        const auto& u=orbits.at(orbit[h]).r;
        seen.clear(); int off=ptr[h]; int mass=0;
        for(Key k:menu){
            S y;if(!propose(x,m,k,y))continue; // stateless archived key semantics only
            Record z;cin.read((char*)&z,sizeof z);assert(cin);
            assert(z.x==s && z.key==label(k) && z.y==pack(y) && z.w==q[k.a]);
            int j=index.at(z.y);auto& v=orbits.at(orbit[j]).r;
            const Row diff={z.de,z.dk,z.dm,z.df,z.dw,z.da,z.db};
            for(int a=0;a<7;a++)assert(v[a]-u[a]==diff[a]);
            for(int t=0;t<2;t++){
                int work=k.a==4 ? -20*z.dm+(t?24:6)*z.df+(t?-12:6)*z.dw : 0;
                assert((t?z.h1:z.h0)==work);
                double acc=exp(-max(0.,(z.de-work)/20.+z.dk*log(2.)));
                assert((t?z.a1:z.a0)==acc && (t?z.p1:z.p0)==z.w/24192.*acc);
            }
            seen.push_back({orbit[j],k.a,z.w}); mass+=z.w;
            assert(off<ptr[h+1]); targets[off]=j;wght[off++]=z.w;
        }
        assert(mass<=24192 && off==ptr[h+1]);sort(seen.begin(),seen.end());assert(seen==rows[orbit[h]]);
    }
    assert(cin.peek()==EOF && cin.eof() && !cin.bad());
    // Reconstruct stored spectral *operator hashes* from native edges, in the
    // original float/order convention. No eigensolver, trajectories or reset.
    vector<int> ip{0},ix; vector<double> val; ix.reserve(n+total);val.reserve(n+total);
    vector<pair<int,int>> dst;dst.reserve(276);
    for(int h=0;h<n;h++){
        dst.clear();for(int j=ptr[h];j<ptr[h+1];j++)dst.emplace_back(targets[j],wght[j]);
        sort(dst.begin(),dst.end());double leave=0.;
        for(size_t j=0;j<dst.size();){
            int i=dst[j].first,W=0;while(j<dst.size()&&dst[j].first==i)W+=dst[j++].second;
            double d=logw[i]-logw[h];leave+=W/24192.*exp(min(0.,d));
            ix.push_back(i);val.push_back(-W/24192.*exp(-abs(d)/2.));
        }
        ix.push_back(h);val.push_back(leave);ip.push_back(ix.size());
    }
    assert(sizeof(int)==4);put(base+".indptr",ip);put(base+".indices",ix);put(base+".values",val);
    cout<<"model="<<m<<" states="<<n<<" keys="<<(276LL*n)<<" legal="<<total
        <<" orbits="<<rows.size()<<" macro="<<macros.size()<<" projection_cells="<<intersections
        <<" representative_channels="<<reps<<" operator_nnz="<<ix.size()<<"\n";
}
