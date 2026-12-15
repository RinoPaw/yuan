#include <array>
#include <vector>
#include <algorithm>
#include <cstdio>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <string>
using namespace std;using U=uint64_t;
struct RNG{U r;U next(){r^=r>>12;r^=r<<25;r^=r>>27;return r*2685821657736338717ULL;}};
struct Chem{array<int,16>a,b,c;Chem(int k){RNG z{4060001ULL+(U)k};for(int i=0;i<16;i++){a[i]=z.next()%4;b[i]=i;c[i]=i;}for(int i=15;i>0;i--){swap(b[i],b[z.next()%(i+1)]);swap(c[i],c[z.next()%(i+1)]);}}};
struct Site{int g=-1,e=2;array<int,4> f{},v{};};
struct W{int L,chem,seed,mode,rate;RNG r;Chem law;vector<Site>x;vector<array<vector<int>,4>> tags;array<int,4> total{};array<int,16> pop{};U t=0,e0=0,feed=0,heat=0,act=0,birth=0,death=0,block=0;array<U,256> ass{},activ{};array<U,16> born{},dead{},activated{};int off=-1,off2=-1;unsigned mask=0;U prob=0,rescue=0,wrong=0;int replace=0;
 W(int l,int c,int s,int m,int rt):L(l),chem(c),seed(s),mode(m),rate(rt),r{4059001ULL+(U)s},law(c),x(l*l),tags(l*l){
 for(auto&z:x){for(int k=0;k<4;k++){int j=r.next()%4;z.f[j]++;total[j]++;}int a=r.next()%4,b=r.next()%4;if(r.next()%100<60){z.g=4*a+b;pop[z.g]++;total[a]++;total[b]++;}else{z.f[a]++;z.f[b]++;total[a]++;total[b]++;}}e0=stock();}
 U stock(){U n=0;for(auto&s:x){n+=s.e;for(int v:s.v)n+=v;}return n;}
 int nb(int i,int d){return ((i/L+(d==0)-(d==1)+L)%L)*L+(i%L+(d==2)-(d==3)+L)%L;}
 void clear(){rescue=wrong=0;e0=stock();feed=heat=act=birth=death=block=0;ass.fill(0);activ.fill(0);born.fill(0);dead.fill(0);activated.fill(0);}
 void run(U n){while(n--){int i=r.next()%x.size(),d=r.next()%4,j=nb(i,d),k=r.next()%4,ev=r.next()%64,choice=r.next()%2,drive=r.next()%8,dec=r.next()%128,rel=r.next()%64,draw=r.next()%16;U rank=r.next();auto &s=x[i],&q=x[j];
 if(drive<rate&&s.e<4){s.e++;feed++;}
 if(rel==0&&s.e){s.e--;heat++;}
 if(rel==1&&s.v[k]){s.v[k]--;tags[i][k].pop_back();s.f[k]++;heat++;}
 if(dec==0&&s.g>=0){int z=s.g;s.f[z/4]++;s.f[z%4]++;pop[z]--;s.g=-1;death++;dead[z]++;}
 int g=s.g,p=g;
 if(mode==1&&g>=0){int n=0;for(int v:pop)n+=v;int a=rank%n;for(p=0;p<16;p++){a-=pop[p];if(a<0)break;}}
 if(mode==2&&g>=0)p=draw;
 if(ev<16&&s.f[k]){s.f[k]--;q.f[k]++;}
 if(ev>=16&&ev<24&&s.v[k]){s.v[k]--;q.v[k]++;tags[j][k].push_back(tags[i][k].back());tags[i][k].pop_back();}
 if(ev>=24&&ev<40&&g>=0){
 int a=law.a[p];bool blocked=(mask>>g&1)||rank%1000000<prob;
 if(q.f[a]&&q.e){
 if(blocked){block++;
 if(replace==1){rescue++;q.f[a]--;q.v[a]++;q.e--;tags[j][a].push_back(g);act++;activated[g]++;}
 else if(replace==2){int b=(a+1+draw%3)%4;if(q.f[b]){wrong++;q.f[b]--;q.v[b]++;q.e--;tags[j][b].push_back(g);act++;activated[g]++;}else{q.e--;heat++;}}
 else if(replace==3||replace==4){
 int same[4],other[4],ns=0,no=0;
 for(int d0=0;d0<4;d0++){int z=x[nb(j,d0)].g;if(z<0||(mask>>z&1))continue;int u=law.a[z];
 if(u==a)same[ns++]=z;else if(q.f[u])other[no++]=z;}
 // Both substitute classes must be locally feasible, identical eligibility rule.
 if(ns&&no){int z=replace==3?same[draw%ns]:other[draw%no];int u=law.a[z];
 q.f[u]--;q.v[u]++;q.e--;tags[j][u].push_back(z);act++;activated[z]++;if(replace==3)rescue++;else wrong++;
 }else{q.e--;heat++;}
 }
 
 else{q.e--;heat++;}
 }else{q.f[a]--;q.v[a]++;q.e--;tags[j][a].push_back(g);act++;activated[g]++;}
 }}
  if(ev>=40&&g>=0&&q.g<0){int z=choice?law.b[p]:law.c[p],a=z/4,b=z%4;
 if(q.v[a]&&q.f[b]){if(g==off2){block++;}else{int tag=tags[j][a].back();tags[j][a].pop_back();q.v[a]--;q.f[b]--;q.g=z;pop[z]++;heat++;birth++;born[z]++;ass[16*g+z]++;activ[16*tag+z]++;}}}
 t++;}}

 void check(){array<int,4> a{};array<int,16> p{};for(int i=0;i<L*L;i++){auto&s=x[i];if(s.e<0||s.e>4)abort();if(s.g>=0){p[s.g]++;a[s.g/4]++;a[s.g%4]++;}for(int k=0;k<4;k++){if(s.f[k]<0||s.v[k]<0||s.v[k]!=(int)tags[i][k].size())abort();a[k]+=s.f[k]+s.v[k];}}if(a!=total||p!=pop||stock()+heat!=e0+feed)abort();}
 void save(int arm){check();string name="sub_"+to_string(L)+"_"+to_string(chem)+"_"+to_string(seed)+"_"+to_string(mode)+"_"+to_string(rate)+"_"+to_string(arm)+"_"+to_string(t);
 ofstream f(name+".bin",ios::binary);for(auto&s:x){int a[10]={s.g,s.e,s.f[0],s.f[1],s.f[2],s.f[3],s.v[0],s.v[1],s.v[2],s.v[3]};f.write((char*)a,sizeof(a));}ofstream e(name+".edges",ios::binary);for(auto*a:{&ass,&activ})e.write((char*)a->data(),256*8);if(!f||!e)abort();
 printf("%d,%d,%d,%d,%d,%d,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%d,%d",L,chem,seed,mode,rate,arm,t,e0,feed,heat,stock(),act,birth,death,off,off2);for(int v:pop)printf(",%d",v);for(int v:total)printf(",%d",v);printf(",%llu,%u,%llu,%d,%llu,%llu\n",block,mask,prob,replace,rescue,wrong);}
};

int main(int argc,char**argv){int c0=atoi(argv[1]),c1=atoi(argv[2]),L=32;
 printf("L,chem,seed,mode,rate,arm,t,e0,feed,heat,energy,activation,birth,death,off,off2");for(int i=0;i<16;i++)printf(",p%d",i);for(int i=0;i<4;i++)printf(",mass%d",i);puts(",blocked,mask,prob,replace,rescue,wrong");
 ifstream f("selected.txt");int c,seed,a,b;unsigned group;while(f>>c>>seed>>a>>b>>group){if(c<c0||c>=c1)continue;
 W w(L,c,seed,0,4);w.run(512ULL*1024);w.save(0);W q=w;q.clear();q.mask=group;q.run(256ULL*1024);q.save(4);
 for(int arm=1;arm<=4;arm++){W v=q;v.clear();v.replace=arm==1?1:arm==2?3:arm==3?4:0;v.run(512ULL*1024);v.save(10+arm);}
 }return 0;}
