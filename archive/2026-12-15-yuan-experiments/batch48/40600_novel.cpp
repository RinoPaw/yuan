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
struct RNG{U r;U next(){r^=r>>12;r^=r<<25;r^=r>>27;return r*2685821657736338717ULL;}};
struct Chem{array<int,16>a,b,c;Chem(int k){RNG z{4060001ULL+(U)k};for(int i=0;i<16;i++){a[i]=z.next()%4;b[i]=i;c[i]=i;}for(int i=15;i>0;i--){swap(b[i],b[z.next()%(i+1)]);swap(c[i],c[z.next()%(i+1)]);}}};
struct Site{int g=-1,e=2;G rule=EMPTY;array<int,4> f{},v{};};
struct W{int L,chem,seed,mode,rate;RNG r;Chem law;vector<Site>x;vector<array<vector<int>,4>> tags;array<int,4> total{};array<int,16> pop{};U t=0,e0=0,feed=0,heat=0,act=0,birth=0,death=0,block=0;array<U,256> ass{},activ{};array<U,16> born{},dead{},activated{};int off=-1,off2=-1,arm=0;U novel=0,novelact=0,novelbirth=0,ba=0,bb=0,pa=0,pb=0;int cut=0;array<U,4> ach{};array<U,16>bch{};
 W(int l,int c,int s,int m,int rt):L(l),chem(c),seed(s),mode(m),rate(rt),r{4059001ULL+(U)s},law(c),x(l*l),tags(l*l){
 for(auto&z:x){for(int k=0;k<4;k++){int j=r.next()%4;z.f[j]++;total[j]++;}int a=r.next()%4,b=r.next()%4;if(r.next()%100<60){z.g=4*a+b;z.rule=base((4*a+b)%5);pop[z.g]++;total[a]++;total[b]++;}else{z.f[a]++;z.f[b]++;total[a]++;total[b]++;}}e0=stock();}
 U stock(){U n=0;for(auto&s:x){n+=s.e;for(int v:s.v)n+=v;}return n;}
 int nb(int i,int d){return ((i/L+(d==0)-(d==1)+L)%L)*L+(i%L+(d==2)-(d==3)+L)%L;}
 void clear(){ba=bb=0;ach.fill(0);bch.fill(0);novel=novelact=novelbirth=0;e0=stock();feed=heat=act=birth=death=block=0;ass.fill(0);activ.fill(0);born.fill(0);dead.fill(0);activated.fill(0);}
 void run(U n){while(n--){int i=r.next()%x.size(),d=r.next()%4,j=nb(i,d),k=r.next()%4,ev=r.next()%64,choice=r.next()%2,drive=r.next()%8,dec=r.next()%128,rel=r.next()%64,draw=r.next()%16;U rank=r.next();auto &s=x[i],&q=x[j];
 if(drive<rate&&s.e<4){s.e++;feed++;}
 if(rel==0&&s.e){s.e--;heat++;}
 if(rel==1&&s.v[k]){s.v[k]--;tags[i][k].pop_back();s.f[k]++;heat++;}
 if(dec==0&&s.g>=0){int z=s.g;s.f[z/4]++;s.f[z%4]++;pop[z]--;s.g=-1;s.rule=EMPTY;death++;dead[z]++;}
 int g=s.g,p=g;
 G rule=s.rule, donor=rule;int k2=nb(i,d^1);G partner=x[k2].rule;
 if(arm==3&&g>=0)donor=base(draw%5);
 if(arm==4&&g>=0){int z=rank%x.size();if(x[z].rule!=EMPTY)donor=x[z].rule;}
 auto isnew=[](G a){for(int j=0;j<5;j++)if(a==base(j))return false;return true;};
  if(ev<16&&s.f[k]){s.f[k]--;q.f[k]++;}
 if(ev>=16&&ev<24&&s.v[k]){s.v[k]--;q.v[k]++;tags[j][k].push_back(tags[i][k].back());tags[i][k].pop_back();}
 if(ev>=24&&ev<40&&g>=0){int a=eval(donor,0)&3;if(q.f[a]&&q.e){if((cut==1&&a>=2)||rank%1000000<pa){ba++;q.e--;heat++;}else{q.f[a]--;q.v[a]++;q.e--;tags[j][a].push_back(g);act++;ach[a]++;activated[g]++;novelact+=isnew(rule);}}}
 if(ev>=40&&g>=0&&q.g<0){int z=4*(eval(donor,choice?1:3)&3)+(eval(donor,choice?2:4)&3),a=z/4,b=z%4;
 if(q.v[a]&&q.f[b]){if((cut==2&&z!=3&&z!=4&&z!=6&&z!=9&&z!=12&&z!=14)||rank%1000000<pb){bb++;}else{int tag=tags[j][a].back();tags[j][a].pop_back();q.v[a]--;q.f[b]--;q.g=z;
 G nr=mode==0?base(z%5):rule;
 if(mode>=2&&partner!=EMPTY)nr=choice?comp(rule,partner):comp(partner,rule);
 if(mode==3&&partner!=EMPTY)nr=comp(rule,comp(partner,inv(rule)));
 q.rule=nr;novel+=isnew(nr);novelbirth+=isnew(rule);pop[z]++;heat++;birth++;bch[z]++;born[z]++;ass[16*g+z]++;activ[16*tag+z]++;}}}
 t++;}}

 void check(){array<int,4> a{};array<int,16> p{};for(int i=0;i<L*L;i++){auto&s=x[i];if(s.e<0||s.e>4)abort();if((s.g<0)!=(s.rule==EMPTY))abort();if(s.g>=0){if(comp(s.rule,inv(s.rule))!=idperm())abort();p[s.g]++;a[s.g/4]++;a[s.g%4]++;}for(int k=0;k<4;k++){if(s.f[k]<0||s.v[k]<0||s.v[k]!=(int)tags[i][k].size())abort();a[k]+=s.f[k]+s.v[k];}}if(a!=total||p!=pop||stock()+heat!=e0+feed)abort();}
 void save(int arm){check();string name="nov_"+to_string(L)+"_"+to_string(chem)+"_"+to_string(seed)+"_"+to_string(mode)+"_"+to_string(rate)+"_"+to_string(arm)+"_"+to_string(t);
 ofstream f(name+".bin",ios::binary);for(auto&s:x){int a[10]={s.g,s.e,s.f[0],s.f[1],s.f[2],s.f[3],s.v[0],s.v[1],s.v[2],s.v[3]};f.write((char*)a,sizeof(a));f.write((char*)&s.rule,4);}ofstream e(name+".edges",ios::binary);for(auto*a:{&ass,&activ})e.write((char*)a->data(),256*8);if(!f||!e)abort();
 printf("%d,%d,%d,%d,%d,%d,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%d,%d",L,chem,seed,mode,rate,arm,t,e0,feed,heat,stock(),act,birth,death,off,off2);for(int v:pop)printf(",%d",v);for(int v:total)printf(",%d",v);printf(",%llu,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%d",block,novel,novelact,novelbirth,ba,bb,pa,pb,cut);for(U v:ach)printf(",%llu",v);for(U v:bch)printf(",%llu",v);puts("");}
};
int main(int argc,char**argv){int L=32,mode=atoi(argv[1]);
 printf("L,chem,seed,mode,rate,arm,t,e0,feed,heat,energy,activation,birth,death,off,off2");for(int i=0;i<16;i++)printf(",p%d",i);for(int i=0;i<4;i++)printf(",mass%d",i);printf(",blocked,novel,novelact,novelbirth,ba,bb,pa,pb,cut");for(int i=0;i<4;i++)printf(",a%d",i);for(int i=0;i<16;i++)printf(",b%d",i);puts("");
 for(int seed=160;seed<168;seed++){
 W w(L,16,seed,mode,4);w.run(512ULL*1024);w.save(0);
 U goals[2]={},rates[2]={};
 for(int arm=1;arm<=3;arm++){
 W v=w;v.clear();v.cut=arm-1;v.run(256ULL*1024);v.save(arm);
 if(arm>1){int k=arm-2;goals[k]=k?v.bb:v.ba;rates[k]=1000000*goals[k]/max(1ULL,goals[k]+(k?v.birth:v.act));}}
 for(int k=0;k<2;k++){U target=goals[k],prob=rates[k],errbest=~0ULL;W best=w;
 for(int iter=0;iter<6;iter++){W v=w;v.clear();if(k)v.pb=prob;else v.pa=prob;v.run(256ULL*1024);U got=k?v.bb:v.ba,err=got>target?got-target:target-got;
 printf("trial,%d,%d,%d,%d,%llu,%llu,%llu\n",mode,seed,k,iter,target,prob,got);if(err<errbest){errbest=err;best=v;}if(err<=max(2ULL,target/100))break;
 prob=min(999999ULL,max(1ULL,got?prob*target/got:2*prob));}
 best.save(4+k);}
 }return 0;}

