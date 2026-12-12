#define main v3_legacy_main
#include "v3.cpp"
#undef main
// V3.1 h=0, E/20 + K log(2). Base World owns site-level and regional-v2 ledgers.
struct RelEvent {Event site; Key key,rev; int q=0,bit=-1; int de=0,dk=0,w=0;};
struct RelationWorld:World {
 int arm; vector<array<int,4>> eid; vector<array<int,3>> edges; vector<int> bits;
 I K=0,QK=0,B=0,birth=0,death=0,cbirth=0,cdeath=0,attempts=0;array<I,8> accepted8{},forward8{},reverse8{};U relation_hash=1469598103934665603ULL;
 RelationWorld(int l,int m,int drive,U seed):World(l,2,drive,seed),arm(m),eid(N){assert(m>=0&&m<4);for(auto &a:eid)a.fill(-1);for(int i=0;i<N;i++)for(int d:{0,3})if(nb[i][d]>=0){int j=nb[i][d],b=edges.size();edges.push_back({i,j,d});eid[i][d]=eid[j][(d+2)%4]=b;}bits.resize(edges.size());}
 bool eligible(int b,const Event* e=nullptr)const{auto [i,j,d]=edges[b];return contact(e?value(*e,i):g[i],e?value(*e,j):g[j],d);}
 int kc()const{int k=0;for(int b=0;b<(int)bits.size();b++)k+=eligible(b);return arm?k:0;}
 RelEvent propose_rel(int a,int i,int o)const{RelEvent r;r.key=r.rev={a,i,o};if(a<6){r.site=propose(a,i,o);if(!r.site.n)return r;r.rev=r.site.reverse;r.q=r.site.q;}
 else if(a==6){if(!arm||eid[i][o]<0)return r;int b=eid[i][o];if(!eligible(b))return r;r.bit=b;r.q=21;return r;}
 else if(a==7){if(arm<2)return r;int df=o/4,dk=o%4;if(df==dk||nb[i][df]<0||eid[i][dk]<0)return r;int b=eid[i][dk];if(!eligible(b))return r;r.site=propose(3,i,df);if(!r.site.n)return r;if(arm==3){bool f=!act(g[i]);if(bool(bits[b])==f)return r;r.bit=b;}r.q=7;}
 else return r;
 if(arm){ // only edges incident to changed sites can change eligibility
 array<int,12> seen{};int n=0;for(int h=0;h<r.site.n;h++)for(int b:eid[r.site.p[h]])if(b>=0&&find(seen.begin(),seen.begin()+n,b)==seen.begin()+n){seen[n++]=b;bool old=eligible(b),now=eligible(b,&r.site);if(bits[b]&&!now){r.q=0;return r;}r.dk+=int(now)-int(old);}}
 r.de=delta(r.site);r.w=work(r.site);return r;
 }
 void check()const{verify();assert(K==kc()&&K==QK);I b=0;for(int h=0;h<(int)bits.size();h++){assert(!bits[h]||(arm&&eligible(h)));b+=bits[h];}assert(b==B&&B==birth-death+cbirth-cdeath);}
 string bitstr()const{string s;for(int b:bits)s+=char('0'+b);return s;}
 void apply_rel(RelEvent r,I t,ostream* trace){int a=r.key.a;auto d=r.site.n?diff(r.site):C{};if(r.site.n)World::apply(r.site,t,nullptr);if(r.bit>=0){int db=1-2*bits[r.bit];bits[r.bit]^=1;B+=db;if(a==6){birth+=db>0;death+=db<0;}else{cbirth+=db>0;cdeath+=db<0;}}K+=r.dk;QK+=r.dk;accepted8[a]++;if(a==3||a==5||a==7){forward8[a]+=d[3]>0;reverse8[a]+=d[3]<0;}
 auto z=propose_rel(r.rev.a,r.rev.i,r.rev.o);assert(z.q==r.q&&z.de==-r.de&&z.dk==-r.dk&&z.w==-r.w&&z.bit==r.bit);assert(z.rev.a==a&&z.rev.i==r.key.i&&z.rev.o==r.key.o);
 for(U v:{U(t),U(a),U(r.key.i),U(r.key.o),U(r.de),U(r.dk),U(r.w),U(r.bit)}){relation_hash^=v;relation_hash*=1099511628211ULL;}if(trace)*trace<<t<<' '<<a<<' '<<r.key.i<<' '<<r.key.o<<' '<<r.de<<' '<<r.dk<<' '<<r.w<<' '<<config()<<' '<<bitstr()<<'\n';}
 void step_rel(I t,ostream* trace){int i=draw(N),a=draw(8),o=0;if(a==0||a==1||a==3||a==6)o=draw(4);else if(a==4)o=draw(7);else if(a==5||a==7){int df=draw(4),dv=draw(3);if(dv>=df)dv++;o=4*df+dv;}auto e=propose_rel(a,i,o);if(!e.q)return;double z=(e.de-e.w)/20.+e.dk*log(2.);if(generate_canonical<double,53>(rng)<exp(min(0.,-z)))apply_rel(e,t,trace);}
 void snap(ostream& out,I t)const{out<<t<<' '<<E<<' '<<K<<' '<<W<<' '<<Q<<' '<<QK<<' '<<B<<' '<<birth<<' '<<death<<' '<<cbirth<<' '<<cdeath;for(auto v:{whole,inside,cross2,ichem2})for(I x:v)out<<' '<<x;for(auto v:{accepted8,forward8,reverse8})for(I x:v)out<<' '<<x;out<<' '<<ri<<' '<<ro<<' '<<mi<<' '<<mo<<' '<<config()<<' '<<bitstr()<<'\n';}
};
int main(int argc,char** argv){string cmd=argv[1];if(cmd=="enumerate"){RelationWorld w(2,stoi(argv[2]),stoi(argv[3]),0);for(int n=0;n<14641;n++){int m=n;for(int i=3;i>=0;i--){w.g[i]=m%11;m/=11;}int mask=0;for(int b=0;b<4;b++)if(w.eligible(b))mask|=1<<b;for(int b=0;b<16;b++){if((b&~mask)||(!w.arm&&b))continue;for(int j=0;j<4;j++)w.bits[j]=(b>>j)&1;for(int a=0;a<8;a++)for(int i=0;i<4;i++)for(int o=0;o<(a==2?1:a==4?7:(a==5||a==7)?16:4);o++){auto e=w.propose_rel(a,i,o);if(!e.q)continue;int target=0;for(int j=0;j<4;j++)target=11*target+w.value(e.site,j);cout<<n<<' '<<b<<' '<<a<<' '<<i<<' '<<o<<' '<<target<<' '<<(b^(e.bit>=0?1<<e.bit:0))<<' '<<e.rev.a<<' '<<e.rev.i<<' '<<e.rev.o<<' '<<e.q<<' '<<e.de<<' '<<e.dk<<' '<<e.w<<'\n';}}}return 0;}
 assert(cmd=="run"&&argc==9);int L=stoi(argv[2]),arm=stoi(argv[3]),drive=stoi(argv[4]);U seed=stoull(argv[5]);I steps=stoll(argv[6]);int obs=stoi(argv[7]);string path=argv[8];RelationWorld w(L,arm,drive,seed);ofstream out,trace;if(obs){out.open(path+".snap");assert(out);if(obs==2){trace.open(path+".trace");assert(trace);}}for(I t=1;t<=steps;t++){w.step_rel(t,obs==2?&trace:nullptr);if(t%5000==0||t==steps){w.check();if(obs)w.snap(out,t);}}w.check();ofstream f(path+".final");w.snap(f,steps);f<<w.relation_hash<<'\n'<<w.hash<<'\n'<<w.rng<<'\n';return 0;}
