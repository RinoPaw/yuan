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
#include <unordered_map>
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
ofstream contactlog, contactmetrics; string contact_arm; bool contacts_on=false,footprint=false,uniform_affinity=false; double lambda_p=0,lambda_v=0;bool random_faces=false;
string feedback_mode;
int feedback_onset=0;
bool feedback_live=false;
double uniform_pass=1;
ofstream fieldout;
ifstream fieldin;
vector<unsigned char> replay_field;
unordered_map<G,G> face_map;
void make_faces(){
 array<int,8> v{0,1,2,3,4,5,6,7};vector<G> p;
 do{G g=0;for(int i=0;i<8;i++)g|=G(v[i])<<(3*i);p.push_back(g);}while(next_permutation(v.begin(),v.end()));
 vector<G> q=p;RNG rr{89177};for(size_t i=q.size()-1;i>0;i--)swap(q[i],q[rr.next()%(i+1)]);
 ofstream f("face_map.bin",ios::binary);
 for(size_t i=0;i<p.size();i++){face_map.emplace(p[i],q[i]);G a[2]={p[i],q[i]};f.write((char*)a,sizeof(a));}
 if(face_map.size()!=40320||!f)abort();
}
G face(G a){return random_faces?face_map.at(a):a;}
ofstream maskout, metrics, bindinglog; ifstream maskin; string physics_arm; bool bind_on=false, crowd_on=false, passive=false; double chi=1;
ofstream logf0, fluxlog, events;bool logging=true;int target_width=0;U eligible=0,quenched=0;ofstream localf;
struct Site{int g=-1,e=2;G rule=EMPTY;U id=0;array<int,4> f{},v{},b{};};
struct W{int L,chem,seed,mode,rate;RNG r;Chem law;vector<Site>x;vector<array<vector<int>,4>> tags;vector<array<vector<array<U,6>>,4>> provenance;vector<array<unsigned char,4>> bonds;
 RNG crng,trng;
 int64_t ce=0,cq=0;
 U formed=0,broken=0,forced_c=0,live_bonds=0,free_try=0,free_pass=0,active_try=0,active_pass=0;
 array<U,3> available{},on_offer{},off_offer{},on_count{},off_count{};
 array<U,4> p_try{},p_pass{},v_try{},v_pass{};
 U act_low=0,birth_low=0;
 vector<array<vector<int>,4>> btags;
 vector<array<vector<array<U,6>>,4>> bp;
 vector<array<vector<U>,4>> bt;
 vector<unsigned char> mask; RNG aux; U binds=0,releases=0,forced=0,brelax=0,episodes=0,duration=0,rejects=0,moves=0,usedbound=0,age=0,usedboundtime=0,firstbound=0,relaxedbound=0,eligible_act=0,eligible_birth=0;
 array<int,4> total{};array<int,16> pop{};U t=0,e0=0,feed=0,heat=0,act=0,birth=0,death=0,block=0;array<U,256> ass{},activ{};array<U,16> born{},dead{},activated{};int off=-1,off2=-1,arm=0;U nextid=1;U novel=0,novelact=0,novelbirth=0;
 bool inside(int i,int w){return i/L>=L/2-w/2&&i/L<L/2+w/2&&i%L>=L/2-w/2&&i%L<L/2+w/2;}
 array<array<U,6>,2> localcnt{};
 void obs(U kind,U i,U j,U k,U id,U g,U rule){for(int z=0;z<2;z++){int w=8+8*z;bool a=inside(i,w),b=inside(j,w);if(kind==0&&b)localcnt[z][0]++;if(kind==2&&a)localcnt[z][1]++;if(kind==3&&b)localcnt[z][2]++;if(kind==1&&!a&&b)localcnt[z][3]++;if(kind==1&&a&&!b)localcnt[z][4]++;if(kind==4&&b)localcnt[z][5]++;}U a[8]={t,kind,i,j,k,id,g,rule};events.write((char*)a,sizeof(a));}
 void emit(U kind,U id,U site,U pa,U pb,U g,U rule){if(logging){U a[8]={t,kind,id,site,pa,pb,g,rule};logf0.write((char*)a,sizeof(a));}}
 W(int l,int c,int s,int m,int rt):L(l),chem(c),seed(s),mode(m),rate(rt),r{4059001ULL+(U)s},law(c),x(l*l),tags(l*l),provenance(l*l),bonds(l*l),crng{7654321ULL+(U)s},trng{987654321ULL+(U)s},btags(l*l),bp(l*l),bt(l*l),mask(l*l),aux{123456789ULL+(U)s}{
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
 int affinity(int i,int d,int j){
   if(uniform_affinity)return 1;
   G a=face(x[i].rule),b=face(x[j].rule);
   return (eval(a,2*d)==eval(b,2*(d^1)))+
          (eval(a,2*d+1)==eval(b,2*(d^1)+1));
 }
 int degree(int i){int n=0;for(auto b:bonds[i])n+=b!=0;return n;}
 void field_step(int sweep){
   feedback_live=sweep>=feedback_onset;
   if(feedback_mode=="S"){
     vector<unsigned char> data(4*L*L);
     for(int i=0;i<L*L;i++)for(int d=0;d<4;d++)data[4*i+d]=degree(i)+degree(nb(i,d));
     fieldout.write((char*)data.data(),data.size());if(!fieldout)abort();
   }
   if(feedback_mode=="R"){
     replay_field.resize(4*L*L);fieldin.read((char*)replay_field.data(),replay_field.size());if(!fieldin)abort();
     for(int i=0;i<L*L;i++)for(int d=0;d<4;d++)if(replay_field[4*i+d]>8||replay_field[4*i+d]!=replay_field[4*nb(i,d)+(d^1)])abort();
   }
 }
 double conductance(int i,int d,int j,bool active=false){
   if(active&&feedback_live){
     if(feedback_mode=="A")return 1;
     if(feedback_mode=="U")return uniform_pass;
     if(feedback_mode=="R")return exp(-lambda_v*replay_field[4*i+d]/8.);
   }
   double lambda=active?lambda_v:lambda_p;
   if(!contacts_on||lambda==0)return 1;
   return exp(-lambda*(footprint?(degree(i)+degree(j))/8.0:(bonds[i][d]!=0)));
 }
 void change_contact(int i,int d,int why){
   int j=nb(i,d);int old=bonds[i][d],m=old?old-1:affinity(i,d,j);
   if(why==0){if(old||x[i].g<0||x[j].g<0)abort();bonds[i][d]=bonds[j][d^1]=m+1;ce-=m;cq+=m;formed++;live_bonds++;}
   else{if(!old)abort();bonds[i][d]=bonds[j][d^1]=0;ce+=m;cq-=m;live_bonds--;if(why==1)broken++;else forced_c++;}
   U a[8]={t,(U)why,(U)i,(U)d,x[i].id,x[j].id,(U)m,live_bonds};contactlog.write((char*)a,sizeof(a));
 }
 void contact_step(){
   int i=crng.next()%x.size(),d=crng.next()%4,j=nb(i,d);
   double u=(crng.next()>>11)*0x1.0p-53;
   if(x[i].g<0||x[j].g<0)return;
   int m=affinity(i,d,j);available[m]++;
   if(!bonds[i][d]){on_offer[m]++;on_count[m]++;change_contact(i,d,0);}
   else{off_offer[m]++;if(u<exp(-double(bonds[i][d]-1))){off_count[m]++;change_contact(i,d,1);}}
 }
 void remove_contacts(int i){for(int d=0;d<4;d++)if(bonds[i][d])change_contact(i,d,2);}
 bool contact_transport(int i,int d,int j,bool activated){
   double p=conductance(i,d,j,activated);
   bool pass=p==1||((trng.next()>>11)*0x1.0p-53)<p;
   int m=bonds[i][d];
   if(activated){active_try++;active_pass+=pass;v_try[m]++;v_pass[m]+=pass;}
   else{free_try++;free_pass+=pass;p_try[m]++;p_pass[m]+=pass;}
   return pass;
 }
 void check_contacts(){
   U n=0;int64_t energy=0;
   for(int i=0;i<L*L;i++)for(int d=0;d<4;d++){
     int j=nb(i,d),b=bonds[i][d];if(b!=bonds[j][d^1])abort();
     if(b){if(x[i].g<0||x[j].g<0||b!=1+affinity(i,d,j)||affinity(i,d,j)!=affinity(j,d^1,i))abort();if(d%2==0){n++;energy-=b-1;}}
     for(bool active:{false,true})if(conductance(i,d,j,active)!=conductance(j,d^1,i,active))abort();
   }
   if(n!=live_bonds||energy!=ce||ce+cq!=0||formed!=broken+forced_c+live_bonds)abort();
 }
 void contact_sample(){
   double c=0,cv=0;int largest=0,occupied=0;vector<unsigned char> seen(x.size());
   for(int i=0;i<L*L;i++){
     occupied+=x[i].g>=0;
     for(int d=0;d<4;d+=2){c+=conductance(i,d,nb(i,d));cv+=conductance(i,d,nb(i,d),true);}
     if(seen[i]||x[i].g<0)continue;
     vector<int> q{i};seen[i]=1;
     for(size_t a=0;a<q.size();a++)for(int d=0;d<4;d++)if(bonds[q[a]][d]){
       int j=nb(q[a],d);if(!seen[j]){seen[j]=1;q.push_back(j);}
     }
     largest=max(largest,(int)q.size());
   }
   contactmetrics<<t/(L*L)<<','<<occupied<<','<<live_bonds<<','<<formed<<','<<broken<<','<<forced_c<<','<<ce<<','<<cq<<','<<free_try<<','<<free_pass<<','<<active_try<<','<<active_pass<<','<<c/(2*L*L)<<','<<largest<<','<<cv/(2*L*L)<<','<<act_low<<','<<birth_low;
   for(auto *a:{&available,&on_offer,&off_offer,&on_count,&off_count})for(auto v:*a)contactmetrics<<','<<v;
   for(auto *a:{&p_try,&p_pass,&v_try,&v_pass})for(auto v:*a)contactmetrics<<','<<v;
   contactmetrics<<'\n';
   for(int m=0;m<3;m++)if(available[m]!=on_offer[m]+off_offer[m]||on_offer[m]!=on_count[m]||off_count[m]>off_offer[m])abort();
   if(accumulate(on_count.begin(),on_count.end(),U(0))!=formed||accumulate(off_count.begin(),off_count.end(),U(0))!=broken)abort();
   if(accumulate(p_try.begin(),p_try.end(),U(0))!=free_try||accumulate(p_pass.begin(),p_pass.end(),U(0))!=free_pass||accumulate(v_try.begin(),v_try.end(),U(0))!=active_try||accumulate(v_pass.begin(),v_pass.end(),U(0))!=active_pass)abort();
 }
 void run(U n){while(n--){int i=r.next()%x.size(),d=r.next()%4,j=nb(i,d),k=r.next()%4,ev=r.next()%64,choice=r.next()%2,drive=r.next()%8,dec=r.next()%128,rel=r.next()%64,draw=r.next()%16;U rank=r.next();auto &s=x[i],&q=x[j];
 if(drive<rate&&s.e<4){s.e++;feed++;}
 if(rel==0&&s.e){s.e--;heat++;}
 if(rel==1&&(s.v[k]+s.b[k])){obs(2,i,i,k,0,0,0);if(s.b[k] && (!s.v[k] || aux.next()%(s.v[k]+s.b[k])<(U)s.b[k]))finish(i,k,3);else{relaxedbound+=(provenance[i][k].back()[5]>0);s.v[k]--;tags[i][k].pop_back();provenance[i][k].pop_back();s.f[k]++;heat++;}}
 if(dec==0&&s.g>=0){if(contacts_on)remove_contacts(i);if(bind_on&&!passive)release_all(i);int z=s.g;s.f[z/4]++;s.f[z%4]++;pop[z]--;emit(2,s.id,i,0,0,s.g,s.rule);s.id=0;s.g=-1;s.rule=EMPTY;death++;dead[z]++;}
 int g=s.g,p=g;
 G rule=s.rule, donor=rule;int k2=nb(i,d^1);G partner=x[k2].rule;
 if(arm==3&&g>=0)donor=base(draw%5);
 if(arm==4&&g>=0){int z=rank%x.size();if(x[z].rule!=EMPTY)donor=x[z].rule;}
 auto isnew=[](G a){for(int j=0;j<5;j++)if(a==base(j))return false;return true;};
  if(ev<16&&s.f[k]&&contact_transport(i,d,j,false)){s.f[k]--;q.f[k]++;}
 if(ev>=16&&ev<24&&s.v[k]&&transport(i,j)&&contact_transport(i,d,j,true)){obs(1,i,j,k,0,0,0);s.v[k]--;q.v[k]++;tags[j][k].push_back(tags[i][k].back());tags[i][k].pop_back();provenance[j][k].push_back(provenance[i][k].back());provenance[i][k].pop_back();}
 if(ev>=24&&ev<40&&g>=0){int a=eval(donor,0)&3;if(q.f[a]&&q.e){eligible_act++;if(target_width && t>=512ULL*L*L && t<1536ULL*L*L && inside(j,target_width)){eligible++;quenched++;q.e--;heat++;obs(4,i,j,a,s.id,g,rule);}else if(g==off){block++;}else{if(conductance(i,d,j,true)<.5)act_low++;obs(0,i,j,a,s.id,g,rule);q.f[a]--;q.v[a]++;q.e--;tags[j][a].push_back(g);provenance[j][a].push_back({s.id,(U)g,(U)rule,(U)i,t});act++;activated[g]++;novelact+=isnew(rule);}}}
 if(ev>=40&&g>=0&&q.g<0){int z=4*(eval(donor,choice?1:3)&3)+(eval(donor,choice?2:4)&3),a=z/4,b=z%4;
 if(q.v[a]&&q.f[b]){eligible_birth++;if(g==off2){block++;}else{int tag=tags[j][a].back();tags[j][a].pop_back();auto prov=provenance[j][a].back();provenance[j][a].pop_back();q.v[a]--;q.f[b]--;q.g=z;age+=t-prov[4];usedbound+=(prov[5]>0);usedboundtime+=prov[5];
 G nr=mode==0?base(z%5):rule;
 if(mode>=2&&partner!=EMPTY)nr=choice?comp(rule,partner):comp(partner,rule);
 if(mode==3&&partner!=EMPTY)nr=comp(rule,comp(partner,inv(rule)));
 q.rule=nr;q.id=nextid++;if(conductance(i,d,j,true)<.5)birth_low++;obs(3,i,j,a,q.id,z,nr);U f[10]={t,prov[4],prov[0],prov[1],prov[2],prov[3],q.id,(U)z,(U)nr,(U)j};fluxlog.write((char*)f,sizeof(f));emit(1,q.id,j,s.id,partner==EMPTY?0:x[k2].id,z,nr);novel+=isnew(nr);novelbirth+=isnew(rule);pop[z]++;heat++;birth++;born[z]++;ass[16*g+z]++;activ[16*tag+z]++;}}}
 if(bind_on)auxiliary();if(contacts_on)contact_step();t++;}}

 void check(){array<int,4> a{};array<int,16> p{};for(int i=0;i<L*L;i++){auto&s=x[i];if(s.e<0||s.e>4)abort();if((s.g<0)!=(s.rule==EMPTY)||(s.g<0)!=(s.id==0))abort();if(s.g>=0){if(comp(s.rule,inv(s.rule))!=idperm())abort();p[s.g]++;a[s.g/4]++;a[s.g%4]++;}for(int k=0;k<4;k++){if(s.f[k]<0||s.v[k]<0||s.v[k]!=(int)tags[i][k].size()||s.v[k]!=(int)provenance[i][k].size())abort();if(s.b[k]<0||s.b[k]!=(int)btags[i][k].size()||s.b[k]!=(int)bp[i][k].size()||s.b[k]!=(int)bt[i][k].size())abort();a[k]+=s.f[k]+s.v[k]+s.b[k];}}for(int i=0;i<L*L;i++)if(count(x[i].b)>2||(count(x[i].b)&&!carrier(i)))abort();if(a!=total||p!=pop||stock()+heat!=e0+feed)abort();}
 void sample(){check();check_contacts();contact_sample();U v=0,b=0,occ=0,cap=0,v2=0,ever_mobile=0;for(int i=0;i<L*L;i++){U z=count(x[i].v);v+=z;v2+=z*z;for(auto& q:provenance[i])for(auto& p:q)ever_mobile+=p[5]>0;b+=count(x[i].b);occ+=x[i].g>=0;cap+=bind_on&&carrier(i);}if(binds!=releases+forced+brelax+b||firstbound!=usedbound+relaxedbound+ever_mobile+b)abort();metrics<<t/(L*L)<<','<<v<<','<<b<<','<<occ<<','<<cap<<','<<v2<<','<<act<<','<<birth<<','<<death<<','<<feed<<','<<heat<<','<<binds<<','<<releases<<','<<forced<<','<<brelax<<','<<episodes<<','<<duration<<','<<moves<<','<<rejects<<','<<usedbound<<','<<age<<','<<usedboundtime<<','<<eligible_act<<','<<eligible_birth<<','<<firstbound<<','<<relaxedbound<<','<<ever_mobile<<'\n';for(int z=0;z<2;z++){int w=8+8*z;array<U,4> f{},v{};U occ=0,charge=0;for(int i=L/2-w/2;i<L/2+w/2;i++)for(int j=L/2-w/2;j<L/2+w/2;j++){auto&s=x[i*L+j];occ+=s.g>=0;charge+=s.e;for(int k=0;k<4;k++){f[k]+=s.f[k];v[k]+=s.v[k];}}localf<<t/(L*L)<<','<<w<<','<<occ<<','<<charge;for(auto n:f)localf<<','<<n;for(auto n:v)localf<<','<<n;for(auto n:localcnt[z])localf<<','<<n;U gv=0;for(auto& u:x)for(int n:u.v)gv+=n;localf<<','<<stock()<<','<<gv<<'\n';}}
 void save(int arm){check();string name="history_"+to_string(L)+"_"+to_string(chem)+"_"+to_string(seed)+"_"+to_string(mode)+"_"+to_string(rate)+"_"+to_string(arm)+"_"+to_string(t);
 ofstream bf(name+".bound",ios::binary);for(auto&s:x)bf.write((char*)s.b.data(),16);if(!bf)abort();ofstream f(name+".bin",ios::binary);for(auto&s:x){int a[10]={s.g,s.e,s.f[0],s.f[1],s.f[2],s.f[3],s.v[0],s.v[1],s.v[2],s.v[3]};f.write((char*)a,sizeof(a));f.write((char*)&s.rule,4);}ofstream e(name+".edges",ios::binary);for(auto*a:{&ass,&activ})e.write((char*)a->data(),256*8);if(!f||!e)abort();
 printf("%d,%d,%d,%d,%d,%d,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%d,%d",L,chem,seed,mode,rate,arm,t,e0,feed,heat,stock(),act,birth,death,off,off2);for(int v:pop)printf(",%d",v);for(int v:total)printf(",%d",v);printf(",%llu,%llu,%llu,%llu\n",block,novel,novelact,novelbirth);}
};

int main(int argc,char**argv){if(argc!=12)return 1;contact_arm=argv[3];
 feedback_mode=argv[9];feedback_onset=atoi(argv[10]);if(feedback_onset<16||feedback_onset%16)return 1;
 if(feedback_mode!="S"&&feedback_mode!="A"&&feedback_mode!="U"&&feedback_mode!="R")return 1;
 if(feedback_mode=="S"){fieldout.open("reference_field.bin",ios::binary);if(!fieldout)return 2;}
 if(feedback_mode=="R"){fieldin.open(argv[11],ios::binary);if(!fieldin)return 2;}
 if(feedback_mode=="U"){uniform_pass=atof(argv[11]);if(!isfinite(uniform_pass)||uniform_pass<=0||uniform_pass>1)return 1;}
 if(contact_arm!="O"&&contact_arm!="I"&&contact_arm!="E"&&contact_arm!="F"&&contact_arm!="U"&&contact_arm!="V")return 1;
 contacts_on=contact_arm!="O";footprint=contact_arm=="F"||contact_arm=="V";uniform_affinity=contact_arm=="U"||contact_arm=="V";
 string maparg=argv[6];if(maparg!="native"&&maparg!="random")return 1;random_faces=maparg=="random";
 lambda_p=atof(argv[7]);lambda_v=atof(argv[8]);
 if(!isfinite(lambda_p)||!isfinite(lambda_v)||lambda_p<0||lambda_p>3||lambda_v<0||lambda_v>3)return 1;
 if((contact_arm=="O"||contact_arm=="I")&&(lambda_p!=0||lambda_v!=0))return 1;
 if(random_faces)make_faces();
 contactlog.open("contacts.bin",ios::binary);contactmetrics.open("contacts.csv");
 if(!contactlog||!contactmetrics)return 2;
 contactmetrics<<"sweep,occupied,bonds,formed,broken,forced,contact_energy,contact_heat,free_try,free_pass,active_try,active_pass,mean_conductance,largest_cluster,mean_active_conductance,act_low,birth_low";for(auto k:{"available","on_offer","off_offer","on_count","off_count"})for(int m=0;m<3;m++)contactmetrics<<','<<k<<m;for(auto k:{"p_try","p_pass","v_try","v_pass"})for(int m=0;m<4;m++)contactmetrics<<','<<k<<m;contactmetrics<<'\n';int L=atoi(argv[1]),seed=atoi(argv[2]);physics_arm="N";if(L!=32&&L!=64&&L!=128)return 1;if(physics_arm!="N"&&physics_arm!="M"&&physics_arm!="P"&&physics_arm!="B"&&physics_arm!="R"&&physics_arm!="BR")return 1;passive=physics_arm=="P";bind_on=passive||physics_arm=="B"||physics_arm=="BR";crowd_on=physics_arm=="R"||physics_arm=="BR";if(passive){if(argc<5)return 1;maskin.open(argv[4],ios::binary);if(!maskin)return 2;}else if(argc>=5)chi=atof(argv[4]);int horizon=atoi(argv[5]);if(feedback_onset>=horizon)return 1;if(horizon<16||horizon%16)return 1;if(physics_arm=="M")maskout.open("mask.bin",ios::binary);metrics.open("metrics.csv");bindinglog.open("binding.bin",ios::binary);if(!metrics||!bindinglog)return 2;
 metrics<<"sweep,mobile,bound,occupancy,capacity_sites,mobile_sq,activation,birth,death,feed,heat,binds,releases,forced,brelax,episodes,duration,moves,rejects,usedbound,age,usedboundtime,eligible_act,eligible_birth,firstbound,relaxedbound,ever_mobile\n";
 printf("L,chem,seed,mode,rate,arm,t,e0,feed,heat,energy,activation,birth,death,off,off2");for(int i=0;i<16;i++)printf(",p%d",i);for(int i=0;i<4;i++)printf(",mass%d",i);puts(",blocked,novel,novelact,novelbirth");
 logf0.open("lineage.bin",ios::binary);fluxlog.open("flux.bin",ios::binary);events.open("events.bin",ios::binary);localf.open("local.csv");if(!logf0||!fluxlog||!events||!localf)return 2;
 localf<<"sweep,width,occupancy,charge,f0,f1,f2,f3,v0,v1,v2,v3,activation,relaxation,assembly,imports,exports,quench,global_energy,global_activated\n";
 W w(L,16,seed,2,4);w.mask_step();w.save(0);w.sample();
 for(int t=1;t<=horizon;t++){w.field_step(t-1);w.run((U)L*L);if(t%16==0){w.sample();if(t==feedback_onset||t==128||t==512||t==768||t==1536||t==2048||t==horizon)w.save(t<=512?0:1);}if(t<horizon)w.mask_step();}
 if(!contactlog||!contactmetrics||!logf0||!fluxlog||!events||!localf||!metrics||!bindinglog||(physics_arm=="M"&&!maskout))return 3;fprintf(stderr,"quench,%llu\n",(unsigned long long)quenched);return 0;
}
