#include <cstdint>
#include <cstdio>
#include <vector>
#include <array>
#include <algorithm>
#include <fstream>
#include <string>
#include <cmath>
#include <cstdlib>
#include <numeric>
using namespace std;
int suppress_role=-1, counterpart_role=-1, suppress_scope=0; uint64_t skipped=0; ofstream intervention,role_stock;using U=uint64_t;using G=uint32_t;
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
ofstream maskout, metrics, bindinglog; ifstream maskin; string physics_arm; bool bind_on=false, crowd_on=false, passive=false; double chi=1;
ofstream logf0, fluxlog, events;bool logging=true;int target_width=0;U eligible=0,quenched=0;ofstream localf;
struct Site{int g=-1,e=2;G rule=EMPTY;U id=0;array<int,4> f{},v{},b{};};
struct W{int L,chem,seed,mode,rate;RNG r;Chem law;vector<Site>x;vector<array<vector<int>,4>> tags;vector<array<vector<array<U,6>>,4>> provenance;vector<array<vector<int>,4>> btags;
 vector<array<vector<array<U,6>>,4>> bp;
 vector<array<vector<U>,4>> bt;
 vector<unsigned char> mask; RNG aux; U binds=0,releases=0,forced=0,brelax=0,episodes=0,duration=0,rejects=0,moves=0,usedbound=0,age=0,usedboundtime=0,firstbound=0,relaxedbound=0,eligible_act=0,eligible_birth=0;
 array<int,4> total{};array<int,16> pop{};U t=0,e0=0,feed=0,heat=0,act=0,birth=0,death=0,block=0;array<U,256> ass{},activ{};array<U,16> born{},dead{},activated{};int off=-1,off2=-1,arm=0;U nextid=1;U novel=0,novelact=0,novelbirth=0;
 bool inside(int i,int w){return i/L>=L/2-w/2&&i/L<L/2+w/2&&i%L>=L/2-w/2&&i%L<L/2+w/2;}
 array<array<U,6>,2> localcnt{};
 void obs(U kind,U i,U j,U k,U id,U g,U rule){for(int z=0;z<2;z++){int w=8+8*z;bool a=inside(i,w),b=inside(j,w);if(kind==0&&b)localcnt[z][0]++;if(kind==2&&a)localcnt[z][1]++;if(kind==3&&b)localcnt[z][2]++;if(kind==1&&!a&&b)localcnt[z][3]++;if(kind==1&&a&&!b)localcnt[z][4]++;if(kind==4&&b)localcnt[z][5]++;}U a[8]={t,kind,i,j,k,id,g,rule};events.write((char*)a,sizeof(a));}
 void emit(U kind,U id,U site,U pa,U pb,U g,U rule){if(logging){U a[8]={t,kind,id,site,pa,pb,g,rule};logf0.write((char*)a,sizeof(a));}}
 W(int l,int c,int s,int m,int rt):L(l),chem(c),seed(s),mode(m),rate(rt),r{4059001ULL+(U)s},law(c),x(l*l),tags(l*l),provenance(l*l),btags(l*l),bp(l*l),bt(l*l),mask(l*l),aux{123456789ULL+(U)s}{
 for(auto&z:x){for(int k=0;k<4;k++){int j=r.next()%4;z.f[j]++;total[j]++;}int a=r.next()%4,b=r.next()%4;if(r.next()%100<60){z.g=4*a+b;z.rule=base((4*a+b)%5);z.id=nextid++;emit(0,z.id,&z-x.data(),0,0,z.g,z.rule);pop[z.g]++;total[a]++;total[b]++;}else{z.f[a]++;z.f[b]++;total[a]++;total[b]++;}}e0=stock();}
 U stock(){U n=0;for(auto&s:x){n+=s.e;for(int v:s.v)n+=v;for(int b:s.b)n+=b;}return n;}
 int nb(int i,int d){return ((i/L+(d==0)-(d==1)+L)%L)*L+(i%L+(d==2)-(d==3)+L)%L;}
 void clear(){novel=novelact=novelbirth=0;e0=stock();feed=heat=act=birth=death=block=0;ass.fill(0);activ.fill(0);born.fill(0);dead.fill(0);activated.fill(0);}
 bool carrier(int i){return passive?mask[i]!=0:x[i].g>=0;}
 int count(const array<int,4>& a){return accumulate(a.begin(),a.end(),0);}
 void bind(int i,int k){auto &s=x[i];if(provenance[i][k].back()[5]==0)firstbound++;s.v[k]--;s.b[k]++;btags[i][k].push_back(tags[i][k].back());tags[i][k].pop_back();bp[i][k].push_back(provenance[i][k].back());provenance[i][k].pop_back();bt[i][k].push_back(t);binds++;U a[5]={t,0,(U)i,(U)k,0};bindinglog.write((char*)a,sizeof(a));}
 void finish(int i,int k,int why){auto&s=x[i];U dt=t-bt[i][k].back()+1;bt[i][k].pop_back();episodes++;duration+=dt;U a[5]={t,(U)why,(U)i,(U)k,dt};bindinglog.write((char*)a,sizeof(a));s.b[k]--;auto p=bp[i][k].back();p[5]+=dt;bp[i][k].pop_back();int tag=btags[i][k].back();btags[i][k].pop_back();if(why==3){brelax++;relaxedbound++;s.f[k]++;heat++;}else{s.v[k]++;tags[i][k].push_back(tag);provenance[i][k].push_back(p);if(why==2)forced++;else releases++;}}
 void release_all(int i){for(int k=0;k<4;k++)while(x[i].b[k])finish(i,k,2);}
 void mask_step(){if(physics_arm=="M"){for(auto&s:x){char c=s.g>=0;maskout.write(&c,1);}}if(passive){for(int i=0;i<L*L;i++){char c;maskin.read(&c,1);if(!maskin||(c!=0&&c!=1))abort();if(mask[i]&&!c)release_all(i);mask[i]=c;}}}
 void auxiliary(){int i=aux.next()%x.size(),k=aux.next()%4,dir=aux.next()%2;U draw=aux.next()%4;auto&s=x[i];if(dir==0){if(carrier(i)&&count(s.b)<2&&s.v[k]&&draw<2)bind(i,k);}else if(s.b[k]&&draw==0)finish(i,k,1);}
 bool transport(int i,int j){moves++;if(!crowd_on||chi==0)return true;double delta=chi*(count(x[j].v)-count(x[i].v)+1)/8.;if(delta<=0)return true;double u=(aux.next()>>11)*0x1.0p-53;if(u<exp(-delta))return true;rejects++;return false;}
 int encoded(int g,G r){if(g<0)return -1;int a=eval(r,0)&3,b=4*(eval(r,1)&3)+(eval(r,2)&3),c=4*(eval(r,3)&3)+(eval(r,4)&3);return ((g*4+a)*16+min(b,c))*16+max(b,c);}
 bool matches(int g,G rule,int target){if(g<0)return false;int r=encoded(g,rule);return suppress_scope==0?r==target:r%1024==target%1024;}
 bool suppress(int g,G rule,int i,int j,int z){if(suppress_role<0||t<1536ULL*L*L||t>=1792ULL*L*L||!matches(g,rule,suppress_role))return false;skipped++;U a[5]={t,(U)i,(U)j,(U)z,x[i].id};intervention.write((char*)a,sizeof(a));return true;}
 void role_sample(){for(int role:{suppress_role,counterpart_role}){U count=0,f=0,v=0,b=0;for(auto &s:x)if(matches(s.g,s.rule,role)){count++;for(int k=0;k<4;k++){f+=s.f[k];v+=s.v[k];b+=s.b[k];}}role_stock<<t/(L*L)<<','<<role<<','<<count<<','<<f<<','<<v<<','<<b<<','<<skipped<<'\n';}}
 void run(U n){while(n--){int i=r.next()%x.size(),d=r.next()%4,j=nb(i,d),k=r.next()%4,ev=r.next()%64,choice=r.next()%2,drive=r.next()%8,dec=r.next()%128,rel=r.next()%64,draw=r.next()%16;U rank=r.next();auto &s=x[i],&q=x[j];
 if(drive<rate&&s.e<4){s.e++;feed++;}
 if(rel==0&&s.e){s.e--;heat++;}
 if(rel==1&&(s.v[k]+s.b[k])){obs(2,i,i,k,0,0,0);if(s.b[k] && (!s.v[k] || aux.next()%(s.v[k]+s.b[k])<(U)s.b[k]))finish(i,k,3);else{relaxedbound+=(provenance[i][k].back()[5]>0);s.v[k]--;tags[i][k].pop_back();provenance[i][k].pop_back();s.f[k]++;heat++;}}
 if(dec==0&&s.g>=0){if(bind_on&&!passive)release_all(i);int z=s.g;s.f[z/4]++;s.f[z%4]++;pop[z]--;emit(2,s.id,i,0,0,s.g,s.rule);s.id=0;s.g=-1;s.rule=EMPTY;death++;dead[z]++;}
 int g=s.g,p=g;
 G rule=s.rule, donor=rule;int k2=nb(i,d^1);G partner=x[k2].rule;
 if(arm==3&&g>=0)donor=base(draw%5);
 if(arm==4&&g>=0){int z=rank%x.size();if(x[z].rule!=EMPTY)donor=x[z].rule;}
 auto isnew=[](G a){for(int j=0;j<5;j++)if(a==base(j))return false;return true;};
  if(ev<16&&s.f[k]){s.f[k]--;q.f[k]++;}
 if(ev>=16&&ev<24&&s.v[k]&&transport(i,j)){obs(1,i,j,k,0,0,0);s.v[k]--;q.v[k]++;tags[j][k].push_back(tags[i][k].back());tags[i][k].pop_back();provenance[j][k].push_back(provenance[i][k].back());provenance[i][k].pop_back();}
 if(ev>=24&&ev<40&&g>=0){int a=eval(donor,0)&3;if(q.f[a]&&q.e){eligible_act++;if(target_width && t>=512ULL*L*L && t<1536ULL*L*L && inside(j,target_width)){eligible++;quenched++;q.e--;heat++;obs(4,i,j,a,s.id,g,rule);}else if(g==off){block++;}else{obs(0,i,j,a,s.id,g,rule);q.f[a]--;q.v[a]++;q.e--;tags[j][a].push_back(g);provenance[j][a].push_back({s.id,(U)g,(U)rule,(U)i,t});act++;activated[g]++;novelact+=isnew(rule);}}}
 if(ev>=40&&g>=0&&q.g<0){int z=4*(eval(donor,choice?1:3)&3)+(eval(donor,choice?2:4)&3),a=z/4,b=z%4;
 if(q.v[a]&&q.f[b]){eligible_birth++;if(suppress(g,rule,i,j,z)){}else if(g==off2){block++;}else{int tag=tags[j][a].back();tags[j][a].pop_back();auto prov=provenance[j][a].back();provenance[j][a].pop_back();q.v[a]--;q.f[b]--;q.g=z;age+=t-prov[4];usedbound+=(prov[5]>0);usedboundtime+=prov[5];
 G nr=mode==0?base(z%5):rule;
 if(mode>=2&&partner!=EMPTY)nr=choice?comp(rule,partner):comp(partner,rule);
 if(mode==3&&partner!=EMPTY)nr=comp(rule,comp(partner,inv(rule)));
 q.rule=nr;q.id=nextid++;obs(3,i,j,a,q.id,z,nr);U f[10]={t,prov[4],prov[0],prov[1],prov[2],prov[3],q.id,(U)z,(U)nr,(U)j};fluxlog.write((char*)f,sizeof(f));emit(1,q.id,j,s.id,partner==EMPTY?0:x[k2].id,z,nr);novel+=isnew(nr);novelbirth+=isnew(rule);pop[z]++;heat++;birth++;born[z]++;ass[16*g+z]++;activ[16*tag+z]++;}}}
 if(bind_on)auxiliary();t++;}}

 void check(){array<int,4> a{};array<int,16> p{};for(int i=0;i<L*L;i++){auto&s=x[i];if(s.e<0||s.e>4)abort();if((s.g<0)!=(s.rule==EMPTY)||(s.g<0)!=(s.id==0))abort();if(s.g>=0){if(comp(s.rule,inv(s.rule))!=idperm())abort();p[s.g]++;a[s.g/4]++;a[s.g%4]++;}for(int k=0;k<4;k++){if(s.f[k]<0||s.v[k]<0||s.v[k]!=(int)tags[i][k].size()||s.v[k]!=(int)provenance[i][k].size())abort();if(s.b[k]<0||s.b[k]!=(int)btags[i][k].size()||s.b[k]!=(int)bp[i][k].size()||s.b[k]!=(int)bt[i][k].size())abort();a[k]+=s.f[k]+s.v[k]+s.b[k];}}for(int i=0;i<L*L;i++)if(count(x[i].b)>2||(count(x[i].b)&&!carrier(i)))abort();if(a!=total||p!=pop||stock()+heat!=e0+feed)abort();}
 void sample(){check();U v=0,b=0,occ=0,cap=0,v2=0,ever_mobile=0;for(int i=0;i<L*L;i++){U z=count(x[i].v);v+=z;v2+=z*z;for(auto& q:provenance[i])for(auto& p:q)ever_mobile+=p[5]>0;b+=count(x[i].b);occ+=x[i].g>=0;cap+=bind_on&&carrier(i);}if(binds!=releases+forced+brelax+b||firstbound!=usedbound+relaxedbound+ever_mobile+b)abort();metrics<<t/(L*L)<<','<<v<<','<<b<<','<<occ<<','<<cap<<','<<v2<<','<<act<<','<<birth<<','<<death<<','<<feed<<','<<heat<<','<<binds<<','<<releases<<','<<forced<<','<<brelax<<','<<episodes<<','<<duration<<','<<moves<<','<<rejects<<','<<usedbound<<','<<age<<','<<usedboundtime<<','<<eligible_act<<','<<eligible_birth<<','<<firstbound<<','<<relaxedbound<<','<<ever_mobile<<'\n';for(int z=0;z<2;z++){int w=8+8*z;array<U,4> f{},v{};U occ=0,charge=0;for(int i=L/2-w/2;i<L/2+w/2;i++)for(int j=L/2-w/2;j<L/2+w/2;j++){auto&s=x[i*L+j];occ+=s.g>=0;charge+=s.e;for(int k=0;k<4;k++){f[k]+=s.f[k];v[k]+=s.v[k];}}localf<<t/(L*L)<<','<<w<<','<<occ<<','<<charge;for(auto n:f)localf<<','<<n;for(auto n:v)localf<<','<<n;for(auto n:localcnt[z])localf<<','<<n;U gv=0;for(auto& u:x)for(int n:u.v)gv+=n;localf<<','<<stock()<<','<<gv<<'\n';}}
 void save(int arm){check();string name="history_"+to_string(L)+"_"+to_string(chem)+"_"+to_string(seed)+"_"+to_string(mode)+"_"+to_string(rate)+"_"+to_string(arm)+"_"+to_string(t);
 ofstream bf(name+".bound",ios::binary);for(auto&s:x)bf.write((char*)s.b.data(),16);if(!bf)abort();ofstream f(name+".bin",ios::binary);for(auto&s:x){int a[10]={s.g,s.e,s.f[0],s.f[1],s.f[2],s.f[3],s.v[0],s.v[1],s.v[2],s.v[3]};f.write((char*)a,sizeof(a));f.write((char*)&s.rule,4);}ofstream e(name+".edges",ios::binary);for(auto*a:{&ass,&activ})e.write((char*)a->data(),256*8);if(!f||!e)abort();
 printf("%d,%d,%d,%d,%d,%d,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%d,%d",L,chem,seed,mode,rate,arm,t,e0,feed,heat,stock(),act,birth,death,off,off2);for(int v:pop)printf(",%d",v);for(int v:total)printf(",%d",v);printf(",%llu,%llu,%llu,%llu\n",block,novel,novelact,novelbirth);}
};

int main(int argc,char**argv){if(argc!=9)return 1;suppress_scope=atoi(argv[8]);if(suppress_scope!=0&&suppress_scope!=1)return 1;suppress_role=atoi(argv[6]);counterpart_role=atoi(argv[7]);if(suppress_role<0||counterpart_role<0||suppress_role==counterpart_role)return 1;intervention.open("intervention.bin",ios::binary);role_stock.open("role_stock.csv");if(!intervention||!role_stock)return 2;role_stock<<"sweep,role,count,free,mobile,bound,skipped\n";int L=atoi(argv[1]),seed=atoi(argv[2]);physics_arm=argv[3];if(L!=32&&L!=64&&L!=128)return 1;if(physics_arm!="N"&&physics_arm!="M"&&physics_arm!="P"&&physics_arm!="B"&&physics_arm!="R"&&physics_arm!="BR")return 1;passive=physics_arm=="P";bind_on=passive||physics_arm=="B"||physics_arm=="BR";crowd_on=physics_arm=="R"||physics_arm=="BR";if(passive){if(argc<5)return 1;maskin.open(argv[4],ios::binary);if(!maskin)return 2;}else if(argc>=5)chi=atof(argv[4]);int horizon=atoi(argv[5]);if(horizon<16||horizon%16)return 1;if(physics_arm=="M")maskout.open("mask.bin",ios::binary);metrics.open("metrics.csv");bindinglog.open("binding.bin",ios::binary);if(!metrics||!bindinglog)return 2;
 metrics<<"sweep,mobile,bound,occupancy,capacity_sites,mobile_sq,activation,birth,death,feed,heat,binds,releases,forced,brelax,episodes,duration,moves,rejects,usedbound,age,usedboundtime,eligible_act,eligible_birth,firstbound,relaxedbound,ever_mobile\n";
 printf("L,chem,seed,mode,rate,arm,t,e0,feed,heat,energy,activation,birth,death,off,off2");for(int i=0;i<16;i++)printf(",p%d",i);for(int i=0;i<4;i++)printf(",mass%d",i);puts(",blocked,novel,novelact,novelbirth");
 logf0.open("lineage.bin",ios::binary);fluxlog.open("flux.bin",ios::binary);events.open("events.bin",ios::binary);localf.open("local.csv");if(!logf0||!fluxlog||!events||!localf)return 2;
 localf<<"sweep,width,occupancy,charge,f0,f1,f2,f3,v0,v1,v2,v3,activation,relaxation,assembly,imports,exports,quench,global_energy,global_activated\n";
 W w(L,16,seed,2,4);w.mask_step();w.save(0);w.sample();w.role_sample();
 for(int t=1;t<=horizon;t++){w.run((U)L*L);if(t%16==0){w.sample();w.role_sample();if(t==128||t==512||t==768||t==1536||t==2048||t==horizon)w.save(t<=512?0:1);}if(t<horizon)w.mask_step();}
 if(!intervention||!role_stock||!logf0||!fluxlog||!events||!localf||!metrics||!bindinglog||(physics_arm=="M"&&!maskout))return 3;fprintf(stderr,"quench,%llu\n",(unsigned long long)quenched);return 0;
}
