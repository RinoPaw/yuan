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
 g|=v<<(3*i);}return g;}
struct W{
 int L,m,rate,s;U r,t=0,writes=0,proposals=0,changed=0,active=0,accepted=0;
 vector<uint8_t>x;vector<G>g;vector<U>birth;
 U rnd(){r^=r>>12;r^=r<<25;r^=r>>27;return r*2685821657736338717ULL;}
 W(int l,int mode,int rt,int seed):L(l),m(mode),rate(rt),s(seed),r(4054001+seed),x(l*l),g(l*l),birth(l*l){for(int i=0;i<L*L;i++){x[i]=rnd()&1;g[i]=base(rnd()%4);}}
 int nb(int i,int d){return ((i/L+(d==0)-(d==1)+L)%L)*L+(i%L+(d==2)-(d==3)+L)%L;}
 void write(int i,G v){if(g[i]!=v){g[i]=v;birth[i]=t+1;writes++;}}
 void reset(){writes=proposals=changed=active=accepted=0;}
 void run(U n,bool uncouple=false){while(n--){
 int i=rnd()%x.size(),d=rnd()%4,j=nb(i,d),k=nb(i,(d+2)%4),evt=rnd()%rate,u=rnd()%8,side=rnd()%2;
 int a=x[i]|2*x[j]|4*x[k],v=eval(g[i],a);active+=(a!=v);changed+=__builtin_popcount(a^v);
 x[i]=v&1;x[j]=(v>>1)&1;x[k]=(v>>2)&1;
 if(evt==0){proposals++;bool use=(m==3||m==5)&&!uncouple?a!=v:eval(g[i],u)!=u;
 bool ok=m==2||m==1||((m>=3)&&use);if(m==0)ok=false;
 if(ok){accepted++;G A=g[i],B=g[j];if(m==1){write(i,B);write(j,A);}else if(m==5)write(j,comp(comp(A,B),inv(A)));else write(j,side?comp(A,B):comp(B,A));}}
 t++;
 }}
 void report(int arm){
 vector<G>q=g;sort(q.begin(),q.end());auto end=unique(q.begin(),q.end());int types=end-q.begin(),id=0,nov=0;double age=0;for(int i=0;i<(int)g.size();i++){G z=g[i];if(comp(z,inv(z))!=idperm())abort();id+=z==idperm();nov+=z!=base(0)&&z!=base(1)&&z!=base(2)&&z!=base(3);age+=t-birth[i];}
 printf("%d,%d,%d,%d,%d,%llu,%d,%d,%d,%llu,%llu,%llu,%llu,%llu,%.4f\n",L,m,rate,s,arm,(unsigned long long)t,types,id,nov,(unsigned long long)writes,(unsigned long long)proposals,(unsigned long long)accepted,(unsigned long long)active,(unsigned long long)changed,age/g.size());
 }
 void save(int arm){ofstream f("perm_"+to_string(L)+"_"+to_string(m)+"_"+to_string(rate)+"_"+to_string(s)+"_"+to_string(arm)+"_"+to_string(t)+".bin",ios::binary);f.write((char*)x.data(),x.size());f.write((char*)g.data(),g.size()*4);f.write((char*)birth.data(),birth.size()*8);if(!f)abort();}
};
int main(int argc,char**argv){int L=argc>1?atoi(argv[1]):16;puts("L,mode,rate,seed,arm,t,types,identity,novel,writes,proposals,accepted,active,changed,mean_age");
for(int m=0;m<6;m++)for(int rate:{16,128})for(int s=0;s<8;s++){
 W w(L,m,rate,s);w.report(0);w.save(0);w.run(64ULL*L*L);w.report(0);w.save(0);auto early=w.g;w.run(192ULL*L*L);w.report(0);w.save(0);
 W b=w,c=w,d=w;b.g=early;U rr=c.r;for(int i=c.g.size()-1;i>0;i--)swap(c.g[i],c.g[c.rnd()%(i+1)]);c.r=rr;
 for(int arm=1;arm<=4;arm++){auto&v=arm==1?w:arm==2?b:arm==3?c:d;v.reset();v.run(128ULL*L*L,arm==4);v.report(arm);v.save(arm);}
}return 0;}

