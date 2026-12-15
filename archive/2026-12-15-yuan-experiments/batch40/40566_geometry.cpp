#include <cstdint>
#include <cstdio>
#include <vector>
#include <array>
#include <algorithm>
#include <fstream>
#include <string>
#include <cmath>
#include <cstdlib>
using namespace std;using U=uint64_t;using G=uint32_t;
G idperm(){G g=0;for(int i=0;i<8;i++)g|=i<<(3*i);return g;}
int eval(G g,int x){return (g>>(3*x))&7;}
G comp(G a,G b){G g=0;for(int i=0;i<8;i++)g|=eval(a,eval(b,i))<<(3*i);return g;}
G inv(G a){G g=0;for(int i=0;i<8;i++)g|=i<<(3*eval(a,i));return g;}
G base(int j){G g=0;for(int i=0;i<8;i++){int v=i;
 if(j==0)v=i^1;
 if(j==1)v=i^((i&1)?2:0);
 if(j==2)v=i^((i&3)==3?4:0);
 if(j==3)v=(i&4)|((i&1)<<1)|((i&2)>>1);
 if(j==4)v=(i&1)|((i&2)<<1)|((i&4)>>1);
 g|=v<<(3*i);}return g;}

constexpr G EMPTY=0xffffffffu;
int propensity(G g){if(g==EMPTY)return 0;int n=0;for(int u=0;u<8;u++)n+=((eval(g,u)^eval(g,u^1))&4)!=0;return n;}

int mobility(G g){if(g==EMPTY)return 0;int n=0;for(int u=0;u<8;u++)n+=((eval(g,u)^eval(g,u^2))&1)!=0;return n;}
int transport(G g){if(g==EMPTY)return 0;int n=0;for(int u=0;u<8;u++)n+=((eval(g,u)^eval(g,u^4))&2)!=0;return n;}
struct W{
 int L,m,rate,layout,seed,occ=0,tr=0,actn=0,bound=0;U fold=0,unfold=0,bd=0,releasecost=0;U r,t=0,charge0=0,feed=0,use=0,heat=0,opcost=0,bindcost=0,birthcost=0,movecost=0,birth=0,death=0,bind=0,move=0,pass=0,extra=0,extraTry=0;
 vector<uint8_t>x,f,H;vector<G>g;vector<int>A,B,C;
 U rnd(){r^=r>>12;r^=r<<25;r^=r>>27;return r*2685821657736338717ULL;}
 W(int l,int m0,int rt,int h,int s):L(l),m(m0),rate(rt),layout(h),seed(s),r(4056001+s),x(l*l),f(l*l,2),H(l*l),g(l*l),A(l*l),B(l*l),C(l*l){
 for(int i=0;i<L*L;i++){x[i]=rnd()&1;G q=base(rnd()%5);g[i]=rnd()%100<70?q:EMPTY;A[i]=B[i]=g[i]==EMPTY;occ+=g[i]!=EMPTY;tr+=transport(g[i]);}
 actn=occ;charge0=2*L*L;
 }
 int nb(int i,int d){return ((i/L+(d==0)-(d==1)+L)%L)*L+(i%L+(d==2)-(d==3)+L)%L;}
 bool pay(int i,int n,U &counter){if(f[i]<n)return false;f[i]-=n;use+=n;counter+=n;return true;}
 U stock(){U v=0;for(auto q:f)v+=q;return v;}
 void clear(){fold=unfold=bd=releasecost=0;charge0=stock();feed=use=heat=opcost=bindcost=birthcost=movecost=birth=death=bind=move=pass=extra=extraTry=0;}
 void run(U n,int arm=0){while(n--){
 int i=rnd()%x.size(),d=rnd()%4,j=nb(i,d),k=nb(i,d^1),ev=rnd()%64,u=rnd()%8,ctx=rnd()%8,side=rnd()%2,drive=rnd()%32,leak=rnd()%128,rd=rnd()%8;U rv=rnd();
 G p=H[i]&&m!=5?EMPTY:g[i],q=H[k]&&m!=5?EMPTY:g[k];int phase=rnd()%64,slow=rnd()%8,coin=rnd()%8;
 bool source=layout==0||(i/L<L/4);
 int threshold=layout==0?rate:4*rate;
 if(arm!=4&&source&&drive<threshold&&f[i]<4){f[i]++;feed++;}
 if(leak==0&&f[i]){f[i]--;heat++;}
 if(rd<4&&f[i]&&f[j]<4){f[i]--;f[j]++;pass++;}
 if(rd>=4&&rd<6&&q!=EMPTY&&f[j]&&f[i]<4){
 extraTry++;bool ok=((eval(q,ctx)^eval(q,ctx^4))&2)!=0;
 if(ok){f[j]--;f[i]++;extra++;}
 }

 if(ev<8){if(A[i]){A[i]--;A[j]++;}if(B[i]){B[i]--;B[nb(i,u%4)]++;}}
 if(ev>=8&&ev<16&&C[i]){C[i]--;C[j]++;}
 if(ev==16&&p!=EMPTY&&!H[i]){tr-=transport(p);occ--;actn--;g[i]=EMPTY;A[i]++;B[i]++;death++;}
 if(ev>=17&&ev<20&&p!=EMPTY&&!H[i]&&g[j]==EMPTY&&pay(i,1,movecost)){g[j]=p;g[i]=EMPTY;move++;}
 if(ev>=20&&ev<24&&q!=EMPTY&&A[i]&&B[i]&&((eval(q,ctx)^eval(q,ctx^1))&4)&&pay(i,1,bindcost)){A[i]--;B[i]--;C[i]++;bind++;}
 if(ev==24&&C[i]){C[i]--;A[i]++;B[i]++;}
 if(ev>=28&&ev<32&&p!=EMPTY){int a=x[i]|2*x[j]|4*x[k],v=eval(p,a);if(a!=v&&pay(i,1,opcost)){x[i]=v&1;x[j]=(v>>1)&1;x[k]=(v>>2)&1;}}
 if(ev>=32&&p!=EMPTY&&q!=EMPTY&&g[j]==EMPTY&&(C[j]||(A[j]&&B[j]))&&pay(j,2,birthcost)){
 G z=side?comp(p,q):comp(q,p);g[j]=z;occ++;actn++;tr+=transport(z);if(C[j])C[j]--;else{A[j]--;B[j]--;}birth++;}
 // Reversible association with one additional material pair. Binding does not
 // inspect energy stock; release uses one charged unit.
 if(m&&arm!=6&&phase<4&&g[i]!=EMPTY&&!H[i]&&(C[i]||(A[i]&&B[i]))){
 bool ok=coin<4;
 if(m==2)ok=((eval(g[i],ctx)^eval(g[i],ctx^4))&2)!=0;
 if(m==3||(m==2&&arm==3))ok=actn>0&&rv%(8*actn)<(U)tr;
 if(ok){if(C[i])C[i]--;else{A[i]--;B[i]--;}H[i]=1;bound++;fold++;if(m!=5){actn--;tr-=transport(g[i]);}}
 }else if(H[i]&&phase>=4&&phase<8&&!(m==4&&ev==16)&&pay(i,1,releasecost)){
 H[i]=0;bound--;unfold++;C[i]++;if(m!=5){actn++;tr+=transport(g[i]);}
 }else if(H[i]&&((m==4&&ev==16)||(m!=4&&phase==8&&slow==0))){
 if(m==5){actn--;tr-=transport(g[i]);}H[i]=0;bound--;occ--;g[i]=EMPTY;A[i]+=2;B[i]+=2;death++;bd++;
 }
 t++;
 }}
 void report(int arm){int n=0,a=0,b=0,c=0,tr2=0,h=0,an=0;vector<G>gs;U energy=stock();
 for(int i=0;i<L*L;i++){if(A[i]<0||B[i]<0||C[i]<0||f[i]>4)abort();a+=A[i];b+=B[i];c+=C[i];if(H[i]&&g[i]==EMPTY)abort();h+=H[i];if(g[i]!=EMPTY){n++;if(!H[i]||m==5){an++;tr2+=transport(g[i]);}gs.push_back(g[i]);if(comp(g[i],inv(g[i]))!=idperm())abort();}}
 if(n+h+a+c!=L*L||n+h+b+c!=L*L||n!=occ||h!=bound||an!=actn||tr2!=tr||energy+use+heat!=charge0+feed||use!=opcost+bindcost+birthcost+movecost+releasecost)abort();
 sort(gs.begin(),gs.end());int types=unique(gs.begin(),gs.end())-gs.begin();
 printf("%d,%d,%d,%d,%d,%d,%llu,%d,%d,%d,%d,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%llu",L,m,rate,layout,seed,arm,(unsigned long long)t,n,c,types,tr,(unsigned long long)energy,(unsigned long long)charge0,(unsigned long long)feed,(unsigned long long)use,(unsigned long long)heat,(unsigned long long)opcost,(unsigned long long)bindcost,(unsigned long long)birthcost,(unsigned long long)movecost,(unsigned long long)birth,(unsigned long long)death,(unsigned long long)bind,(unsigned long long)move,(unsigned long long)pass,(unsigned long long)extra);printf(",%d,%d,%llu,%llu,%llu,%llu\n",bound,actn,(U)fold,(U)unfold,(U)bd,(U)releasecost);
 }
 void save(int arm){ofstream o("geometry_"+to_string(L)+"_"+to_string(m)+"_"+to_string(rate)+"_"+to_string(layout)+"_"+to_string(seed)+"_"+to_string(arm)+"_"+to_string(t)+".bin",ios::binary);o.write((char*)x.data(),x.size());o.write((char*)f.data(),f.size());o.write((char*)H.data(),H.size());o.write((char*)g.data(),g.size()*4);o.write((char*)A.data(),A.size()*4);o.write((char*)B.data(),B.size()*4);o.write((char*)C.data(),C.size()*4);if(!o)abort();}
};

void relocate(W& w,bool compact){
 vector<pair<G,uint8_t>> pool;for(int i=0;i<w.L*w.L;i++)if(w.g[i]!=EMPTY){pool.push_back({w.g[i],w.H[i]});w.g[i]=EMPTY;w.H[i]=0;}
 vector<int> pos(w.L*w.L);for(int i=0;i<(int)pos.size();i++)pos[i]=i;
 U rr=w.r;for(int i=(int)pos.size()-1;i>0;i--)swap(pos[i],pos[w.rnd()%(i+1)]);
 int center=pos[0];auto dist=[&](int p){int dx=abs(p%w.L-center%w.L),dy=abs(p/w.L-center/w.L);return min(dx,w.L-dx)+min(dy,w.L-dy);};
 if(compact)stable_sort(pos.begin(),pos.end(),[&](int a,int b){return dist(a)<dist(b);});
 for(int i=(int)pool.size()-1;i>0;i--)swap(pool[i],pool[w.rnd()%(i+1)]);
 for(int i=0;i<(int)pool.size();i++){w.g[pos[i]]=pool[i].first;w.H[pos[i]]=pool[i].second;}
 w.r=rr;
}
int main(int argc,char**argv){int L=32,m=atoi(argv[1]);
 puts("L,mode,rate,layout,seed,arm,t,occ,complex,types,transprop,energy,charge0,feed,use,heat,opcost,bindcost,birthcost,movecost,birth,death,bind,move,pass,extra,bound,active,fold,unfold,bounddeath,releasecost");
 for(int seed=80;seed<88;seed++){
 W w(L,m,4,0,seed);w.report(0);w.run(512ULL*L*L);w.report(0);w.save(0);
 for(int dur:{256,512}){
 W q=w;q.clear();q.run(U(dur)*L*L,4);int base=dur==256?20:30;q.report(base);q.save(base);
 for(int a=1;a<=5;a++){
 W v=q;v.clear();if(a==2||a==3||a==4)relocate(v,a!=2);
 // Native, uniformly relocated, compact, compact no new binding, native no new binding.
 v.report(base+a);v.save(base+a);
 for(int dt:{16,48,448}){v.run(U(dt)*L*L,a>=4?6:1);v.report(base+a);v.save(base+a);}
 }
 }
 }return 0;}
