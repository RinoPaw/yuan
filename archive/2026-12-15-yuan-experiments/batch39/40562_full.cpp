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
 int L,m,rate,layout,seed,occ=0,tr=0;U r,t=0,charge0=0,feed=0,use=0,heat=0,opcost=0,bindcost=0,birthcost=0,movecost=0,birth=0,death=0,bind=0,move=0,pass=0,extra=0,extraTry=0;
 vector<uint8_t>x,f;vector<G>g;vector<int>A,B,C;
 U rnd(){r^=r>>12;r^=r<<25;r^=r>>27;return r*2685821657736338717ULL;}
 W(int l,int m0,int rt,int h,int s):L(l),m(m0),rate(rt),layout(h),seed(s),r(4056001+s),x(l*l),f(l*l,2),g(l*l),A(l*l),B(l*l),C(l*l){
 for(int i=0;i<L*L;i++){x[i]=rnd()&1;G q=base(rnd()%5);g[i]=rnd()%100<70?q:EMPTY;A[i]=B[i]=g[i]==EMPTY;occ+=g[i]!=EMPTY;tr+=transport(g[i]);}
 charge0=2*L*L;
 }
 int nb(int i,int d){return ((i/L+(d==0)-(d==1)+L)%L)*L+(i%L+(d==2)-(d==3)+L)%L;}
 bool pay(int i,int n,U &counter){if(f[i]<n)return false;f[i]-=n;use+=n;counter+=n;return true;}
 U stock(){U v=0;for(auto q:f)v+=q;return v;}
 void clear(){charge0=stock();feed=use=heat=opcost=bindcost=birthcost=movecost=birth=death=bind=move=pass=extra=extraTry=0;}
 void run(U n,int arm=0){while(n--){
 int i=rnd()%x.size(),d=rnd()%4,j=nb(i,d),k=nb(i,d^1),ev=rnd()%64,u=rnd()%8,ctx=rnd()%8,side=rnd()%2,drive=rnd()%32,leak=rnd()%128,rd=rnd()%8;U rv=rnd();
 G p=g[i],q=g[k];
 bool source=layout==0||(i/L<L/4);
 int threshold=layout==0?rate:4*rate;
 if(arm!=4&&source&&drive<threshold&&f[i]<4){f[i]++;feed++;}
 if(leak==0&&f[i]){f[i]--;heat++;}
 if(rd<4&&f[i]&&f[j]<4){f[i]--;f[j]++;pass++;}
 if(rd>=4&&rd<6&&q!=EMPTY&&f[j]&&f[i]<4){
 extraTry++;bool ok=m==1&&((eval(q,ctx)^eval(q,ctx^4))&2);
 if(m==2||(m==1&&arm==3))ok=occ>0&&rv%(8*occ)<(U)tr;
 if(m==3)ok=true;
 if(ok){f[j]--;f[i]++;extra++;}
 }

 if(ev<8){if(A[i]){A[i]--;A[j]++;}if(B[i]){B[i]--;B[nb(i,u%4)]++;}}
 if(ev>=8&&ev<16&&C[i]){C[i]--;C[j]++;}
 if(ev==16&&p!=EMPTY){tr-=transport(p);occ--;g[i]=EMPTY;A[i]++;B[i]++;death++;}
 if(ev>=17&&ev<20&&p!=EMPTY&&g[j]==EMPTY&&pay(i,1,movecost)){g[j]=p;g[i]=EMPTY;move++;}
 if(ev>=20&&ev<24&&q!=EMPTY&&A[i]&&B[i]&&((eval(q,ctx)^eval(q,ctx^1))&4)&&pay(i,1,bindcost)){A[i]--;B[i]--;C[i]++;bind++;}
 if(ev==24&&C[i]){C[i]--;A[i]++;B[i]++;}
 if(ev>=28&&ev<32&&p!=EMPTY){int a=x[i]|2*x[j]|4*x[k],v=eval(p,a);if(a!=v&&pay(i,1,opcost)){x[i]=v&1;x[j]=(v>>1)&1;x[k]=(v>>2)&1;}}
 if(ev>=32&&p!=EMPTY&&q!=EMPTY&&g[j]==EMPTY&&(C[j]||(A[j]&&B[j]))&&pay(j,2,birthcost)){
 G z=side?comp(p,q):comp(q,p);g[j]=z;occ++;tr+=transport(z);if(C[j])C[j]--;else{A[j]--;B[j]--;}birth++;}
 t++;
 }}
 void report(int arm){int n=0,a=0,b=0,c=0,tr2=0;vector<G>gs;U energy=stock();
 for(int i=0;i<L*L;i++){if(A[i]<0||B[i]<0||C[i]<0||f[i]>4)abort();a+=A[i];b+=B[i];c+=C[i];if(g[i]!=EMPTY){n++;tr2+=transport(g[i]);gs.push_back(g[i]);if(comp(g[i],inv(g[i]))!=idperm())abort();}}
 if(n+a+c!=L*L||n+b+c!=L*L||n!=occ||tr2!=tr||energy+use+heat!=charge0+feed||use!=opcost+bindcost+birthcost+movecost)abort();
 sort(gs.begin(),gs.end());int types=unique(gs.begin(),gs.end())-gs.begin();
 printf("%d,%d,%d,%d,%d,%d,%llu,%d,%d,%d,%d,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%llu\n",L,m,rate,layout,seed,arm,(unsigned long long)t,n,c,types,tr,(unsigned long long)energy,(unsigned long long)charge0,(unsigned long long)feed,(unsigned long long)use,(unsigned long long)heat,(unsigned long long)opcost,(unsigned long long)bindcost,(unsigned long long)birthcost,(unsigned long long)movecost,(unsigned long long)birth,(unsigned long long)death,(unsigned long long)bind,(unsigned long long)move,(unsigned long long)pass,(unsigned long long)extra);
 }
 void save(int arm){ofstream o("full_"+to_string(L)+"_"+to_string(m)+"_"+to_string(rate)+"_"+to_string(layout)+"_"+to_string(seed)+"_"+to_string(arm)+"_"+to_string(t)+".bin",ios::binary);o.write((char*)x.data(),x.size());o.write((char*)f.data(),f.size());o.write((char*)g.data(),g.size()*4);o.write((char*)A.data(),A.size()*4);o.write((char*)B.data(),B.size()*4);o.write((char*)C.data(),C.size()*4);if(!o)abort();}
};
int main(int argc,char**argv){int L=atoi(argv[1]);puts("L,mode,rate,layout,seed,arm,t,occ,complex,types,transprop,energy,charge0,feed,use,heat,opcost,bindcost,birthcost,movecost,birth,death,bind,move,pass,extra");
 for(int m=0;m<4;m++)for(int rate:{1,4})for(int h:{0,1})for(int seed=56;seed<64;seed++){
 W w(L,m,rate,h,seed);w.report(0);w.run(128ULL*L*L);w.report(0);w.run(384ULL*L*L);w.report(0);w.save(0);
 W b=w,c=w,d=w;U rr=b.r;vector<int>p;for(int i=0;i<L*L;i++)if(b.g[i]!=EMPTY)p.push_back(i);for(int j=(int)p.size()-1;j>0;j--)swap(b.g[p[j]],b.g[p[b.rnd()%(j+1)]]);b.r=rr;
 for(int a=1;a<=4;a++){auto&v=a==1?w:a==2?b:a==3?c:d;v.clear();v.run(256ULL*L*L,a);v.report(a);v.save(a);}
 d.clear();d.run(256ULL*L*L,1);d.report(5);d.save(5);
 }return 0;}

