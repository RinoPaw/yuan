// Yuan V3 P1 rev0.1: one native spatial substrate, C0/C1/C2.
#include <array>
#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <random>
#include <string>
#include <vector>
using namespace std; using I=long long; using U=uint64_t; using C=array<I,4>;
struct Key{int a,i,o;}; struct Event{Key key,reverse;int n=0;array<int,3> p{},v{};int q=0;};
bool mat(int s){return s>=1&&s<=8;} bool act(int s){return s>=5&&s<=8;} bool res(int s){return s==9||s==10;}
C cnt(int s){return {mat(s),s==9,s==10,act(s)};}
void add(C& a,const C& b,int sign=1){for(int k=0;k<4;k++)a[k]+=sign*b[k];}
struct World{
 int L,N,mode,mf,mw;vector<int> g;vector<array<int,4>> nb;mt19937_64 rng;I E=0,W=0,Q=0,accepted=0;C whole{},inside{},bath{},chem{},cross{},ichem{};C cross2{},ichem2{},regional_initial{};bool regional_started=false;array<I,6> f{},r{},ac{};I ri=0,ro=0,mi=0,mo=0;U hash=1469598103934665603ULL;
 World(int l,int m,int drive,U seed):L(l),N(l*l),mode(m),mf(drive?24:6),mw(drive?-12:6),g(N),nb(N),rng(seed){assert(L>=2&&mode>=0&&mode<=2);int dx[]={1,0,-1,0},dy[]={0,-1,0,1};for(int i=0;i<N;i++)for(int d=0;d<4;d++){int x=i%L+dx[d],y=i/L+dy[d];nb[i][d]=(x>=0&&x<L&&y>=0&&y<L)?y*L+x:-1;}}
 bool inner(int i)const{return i%L>0&&i%L<L-1&&i/L>0&&i/L<L-1;}
 int draw(int n){return uniform_int_distribution<int>(0,n-1)(rng);}
 int site(int s)const{return act(s)?12:s==10?-4:0;}
 bool contact(int a,int b,int d)const{return mat(a)&&mat(b)&&(a-1)%4!=d&&(b-1)%4!=(d+2)%4;}
 int edge(int a,int b,int d)const{if(mat(a)&&mat(b))return -3-(contact(a,b,d)?13+12*(act(a)&&act(b)):0);return ((mat(a)&&res(b))||(res(a)&&mat(b)))?-2:0;}
 int full()const{int e=0;for(int i=0;i<N;i++){e+=site(g[i]);for(int d:{0,3})if(nb[i][d]>=0)e+=edge(g[i],g[nb[i][d]],d);}return e;}
 Event propose(int a,int i,int o)const{Event e;e.key=e.reverse={a,i,o};int s=g[i],j=-1,k=-1,x=s,y=0,z=0,n=1,q=21;
 if(a==0){j=nb[i][o];if(j<0||!s||g[j])return e;x=0;y=s;n=2;e.reverse={a,j,(o+2)%4};}
 else if(a==1){if(!mat(s))return e;x=(act(s)?5:1)+o;if(x==s)return e;e.reverse={a,i,(s-1)%4};}
 else if(a==2){if(!mat(s))return e;x=act(s)?s-4:s+4;q=84;}
 else if(a==3){j=nb[i][o];if(j<0)return e;if(s>=1&&s<=4&&g[j]==9){x=s+4;y=10;}else if(act(s)&&g[j]==10){x=s-4;y=9;}else return e;n=2;}
 else if(a==4){if(inner(i))return e;q=12;if(!s&&o<6){x=o<4?o+1:o==4?9:10;e.reverse={a,i,6};}else if(o==6&&s&&!act(s)){x=0;e.reverse={a,i,s<=4?s-1:s==9?4:5};}else return e;}
 else if(a==5){if(mode==0)return e;int df=o/4,dv=o%4;if(df==dv)return e;j=nb[i][df];k=nb[i][dv];if(j<0||k<0)return e;q=7;n=3;
 if(s>=1&&s<=4&&g[j]==9&&!g[k]){if(mode==1){x=s+4;y=10;z=0;}else{x=10;y=0;z=s+4;}}
 else if(mode==1&&act(s)&&g[j]==10&&!g[k]){x=s-4;y=9;z=0;}
 else if(mode==2&&s==10&&!g[j]&&act(g[k])){x=g[k]-4;y=9;z=0;}else return e;
 }else assert(false);
 e.n=n;e.p={i,j,k};e.v={x,y,z};e.q=q;return e;}
 int value(const Event& e,int i)const{for(int h=0;h<e.n;h++)if(e.p[h]==i)return e.v[h];return g[i];}
 int delta(const Event& e)const{int de=0;for(int h=0;h<e.n;h++){int i=e.p[h];de+=site(e.v[h])-site(g[i]);for(int d=0;d<4;d++){int j=nb[i][d];if(j<0)continue;bool seen=false;for(int t=0;t<h;t++)if(e.p[t]==j)seen=true;if(!seen)de+=edge(e.v[h],value(e,j),d)-edge(g[i],g[j],d);}}return de;}
 C diff(const Event& e,bool interior=false)const{C d{};for(int h=0;h<e.n;h++)if(!interior||inner(e.p[h])){add(d,cnt(e.v[h]));add(d,cnt(g[e.p[h]]),-1);}return d;}
 int work(const Event& e)const{if(e.key.a!=4)return 0;auto d=diff(e);return int(-20*d[0]+mf*d[1]+mw*d[2]);}
 // Regional v2: signed, reversal-odd carrier attribution in doubled units.
 pair<C,C> regional(const Event& e)const{C c{},r{};auto carrier=[&](int src,int dst,int u,int v){int a=inner(src),b=inner(dst);add(c,cnt(u),b-a);add(c,cnt(v),b-a);add(r,cnt(v),a+b);add(r,cnt(u),-(a+b));};int a=e.key.a,i=e.p[0],j=e.p[1],k=e.p[2];if(a==0)carrier(i,j,g[i],g[i]);else if(a==2)carrier(i,i,g[i],e.v[0]);else if(a==3||(a==5&&mode==1)){carrier(i,i,g[i],e.v[0]);carrier(j,j,g[j],e.v[1]);}else if(a==5&&mode==2){if(mat(g[i])){carrier(i,k,g[i],e.v[2]);carrier(j,i,g[j],e.v[0]);}else{carrier(k,i,g[k],e.v[0]);carrier(i,j,g[i],e.v[1]);}}return {c,r};}
 void verify()const{C w{},in{};for(int i=0;i<N;i++){add(w,cnt(g[i]));if(inner(i))add(in,cnt(g[i]));}assert(w==whole&&in==inside);for(int k=0;k<4;k++){assert(whole[k]==bath[k]+chem[k]);assert(inside[k]==cross[k]+ichem[k]);}assert(E==full()&&E==W+Q);if(regional_started)for(int k=0;k<4;k++)assert(2*(inside[k]-regional_initial[k])==cross2[k]+ichem2[k]);}
 string config()const{string s;for(int a:g)s+="0123456789a"[a];return s;}
 void apply(const Event& e,I t,ostream* trace){int a=e.key.a,de=delta(e),w=work(e);C d=diff(e),di=diff(e,true),cr{},ic{};if(!regional_started){regional_initial=inside;regional_started=true;}auto [c2,r2]=regional(e);for(int h=0;h<4;h++)assert(c2[h]+r2[h]==2*di[h]);add(cross2,c2);add(ichem2,r2);int i=e.p[0],j=e.p[1],k=e.p[2];auto move=[&](int src,int dst,int s){int sign=int(inner(dst))-int(inner(src));add(cr,cnt(s),sign);if(sign){if(mat(s)){mi+=sign>0;mo+=sign<0;}if(res(s)){ri+=sign>0;ro+=sign<0;}}};auto react=[&](int p,int old,int next){if(inner(p)){add(ic,cnt(next));add(ic,cnt(old),-1);}};
 if(a==4){assert(abs(d[0])+abs(d[1])+abs(d[2])==1&&d[3]==0);add(bath,d);assert(di==C{});}
 else {assert(d[0]==0&&d[1]+d[2]==0);add(chem,d);if(a==0)move(i,j,g[i]);else if(a==2)react(i,g[i],e.v[0]);else if(a==3||(a==5&&mode==1)){react(i,g[i],e.v[0]);react(j,g[j],e.v[1]);}else if(a==5&&mode==2){if(d[3]>0){move(i,k,g[i]);move(j,i,g[j]);react(k,g[i],e.v[2]);react(i,g[j],e.v[0]);}else{move(k,i,g[k]);move(i,j,g[i]);react(i,g[k],e.v[0]);react(j,g[i],e.v[1]);}}
 C test=cr;add(test,ic);assert(test==di);add(cross,cr);add(ichem,ic);
 if(a==3||a==5){assert(d[1]==-d[3]&&d[2]==d[3]&&abs(d[3])==1);if(d[3]>0)f[a]++;else r[a]++;}else assert(d[1]==0&&d[2]==0);}
 add(whole,d);add(inside,di);for(int h=0;h<e.n;h++)g[e.p[h]]=e.v[h];E+=de;W+=w;Q+=de-w;accepted++;ac[a]++;
 for(U v:{U(t),U(a),U(i),U(e.key.o),U(de),U(w)}){hash^=v;hash*=1099511628211ULL;}for(int h=0;h<e.n;h++) {hash^=U(e.p[h]*11+e.v[h]);hash*=1099511628211ULL;}
 if(trace)*trace<<t<<' '<<a<<' '<<i<<' '<<e.key.o<<' '<<de<<' '<<w<<' '<<config()<<'\n';}
 void step(I t,ostream* trace){int i=draw(N),a=draw(6),o=0;if(a==0||a==1||a==3)o=draw(4);else if(a==4)o=draw(7);else if(a==5){int df=draw(4),dv=draw(3);if(dv>=df)dv++;o=4*df+dv;}Event e=propose(a,i,o);if(!e.n)return;int de=delta(e),w=work(e);if(generate_canonical<double,53>(rng)<exp(min(0.,-(de-w)/20.)))apply(e,t,trace);}
 void regional_snapshot(ostream& out,I t)const{out<<t;for(auto a:{cross2,ichem2})for(I v:a)out<<' '<<v;out<<'\n';}
 void snapshot(ostream& out,I t)const{out<<t<<' '<<E<<' '<<W<<' '<<Q<<' '<<accepted;for(auto a:{whole,inside,bath,chem,cross,ichem})for(I v:a)out<<' '<<v;for(auto a:{f,r,ac})for(I v:a)out<<' '<<v;out<<' '<<ri<<' '<<ro<<' '<<mi<<' '<<mo<<' '<<config()<<'\n';}
};
int main(int argc,char** argv){if(argc<2)return 2;string cmd=argv[1];if(cmd=="enumerate"){assert(argc==4);World w(2,stoi(argv[2]),stoi(argv[3]),0);for(int n=0;n<14641;n++){int m=n;for(int i=3;i>=0;i--){w.g[i]=m%11;m/=11;}for(int a=0;a<6;a++)for(int i=0;i<4;i++)for(int o=0;o<(a==2?1:a==4?7:a==5?16:4);o++){auto e=w.propose(a,i,o);if(!e.n)continue;int target=0;for(int j=0;j<4;j++)target=11*target+w.value(e,j);cout<<n<<' '<<a<<' '<<i<<' '<<o<<' '<<target<<' '<<e.reverse.a<<' '<<e.reverse.i<<' '<<e.reverse.o<<' '<<e.q<<' '<<w.delta(e)<<' '<<w.work(e)<<'\n';}}return 0;}
 assert(cmd=="run"&&argc==9);int L=stoi(argv[2]),mode=stoi(argv[3]),drive=stoi(argv[4]);U seed=stoull(argv[5]);I steps=stoll(argv[6]);int obs=stoi(argv[7]);string path=argv[8];World w(L,mode,drive,seed);I burn=steps/4;ofstream out,trace,regional_out;if(obs){out.open(path+".snap");assert(out);regional_out.open(path+".regional-v2");assert(regional_out);regional_out<<"# regional-v2 doubled cumulative deltas: t cross_M F W A reaction_M F W A\n";if(obs==2)trace.open(path+".trace");}vector<I> hist(L==2?14641:0);for(I t=1;t<=steps;t++){w.step(t,obs==2?&trace:nullptr);if(t%5000==0||t==burn||t==steps){w.verify();if(obs){w.snapshot(out,t);w.regional_snapshot(regional_out,t);}}if(L==2&&t>burn&&t%64==0){int n=0;for(int a:w.g)n=n*11+a;hist[n]++;}}w.verify();ofstream f(path+".final");w.snapshot(f,steps);f<<w.hash<<'\n'<<w.rng<<'\n';if(L==2){ofstream h(path+".hist");for(I v:hist)h<<v<<'\n';}}
