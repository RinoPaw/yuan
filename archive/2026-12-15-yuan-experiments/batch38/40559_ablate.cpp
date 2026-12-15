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

constexpr G EMPTY=0xffffffffu;
int propensity(G g){if(g==EMPTY)return 0;int n=0;for(int u=0;u<8;u++)n+=((eval(g,u)^eval(g,u^1))&4)!=0;return n;}

int mobility(G g){if(g==EMPTY)return 0;int n=0;for(int u=0;u<8;u++)n+=((eval(g,u)^eval(g,u^2))&1)!=0;return n;}
vector<U> disabled;bool logging=false;U blocked_opportunities=0,blocked_success=0;
struct Event{U t,kind,id,site,a,b,c,g;};
ofstream event_log;
struct W{
 int L,m,decay,s,br,density;U r,t=0,births=0,deaths=0,attempts=0,active=0,fa=0,fb=0,both=0,eligible=0,linked=0,linkbirth=0;vector<uint8_t>x;vector<G>g;vector<int>free,other,pair;vector<U> gid;vector<vector<U>> cid;U nextg=1,nextc=1;int mass0,occ=0,prop=0,mob=0;U move=0,move_try=0,bind_try=0;
 U rnd(){r^=r>>12;r^=r<<25;r^=r>>27;return r*2685821657736338717ULL;}
 W(int l,int mode,int de,int seed,int birthrate,int dens):L(l),m(mode),decay(de),s(seed),br(birthrate),density(dens),r(4054301+seed),x(l*l),g(l*l),free(l*l),other(l*l),pair(l*l),gid(l*l),cid(l*l){
  for(int i=0;i<L*L;i++){x[i]=rnd()&1;G v=base(rnd()%4);g[i]=rnd()%100<70?v:EMPTY;free[i]=g[i]==EMPTY;other[i]=free[i];}
  for(int i=0;i<L*L;i++)if(g[i]!=EMPTY){gid[i]=nextg++;emit(0,gid[i],i,0,0,0,g[i]);}for(G q:g){occ+=q!=EMPTY;prop+=propensity(q);mob+=mobility(q);}mass0=L*L;if(density==85){int a=0,b=0;for(int i=0;i<L*L;i++){a+=free[i];b+=other[i];free[i]=other[i]=0;}for(int i=0;i<a;i++)free[i%(L*L/2)]++;for(int i=0;i<b;i++)other[L*L/2+i%(L*L/2)]++;}
 }
 void emit(U kind,U id,U site,U a,U b,U c,U g){Event e{t,kind,id,site,a,b,c,g};if(logging)event_log.write((char*)&e,sizeof(e));}
 int nb(int i,int d){return ((i/L+(d==0)-(d==1)+L)%L)*L+(i%L+(d==2)-(d==3)+L)%L;}
 void clear(){births=deaths=attempts=active=fa=fb=both=eligible=linked=linkbirth=move=move_try=bind_try=0;}
 void run(U n,int uncouple=0){while(n--){
 int i=rnd()%x.size(),d=rnd()%4,j=nb(i,d),k=nb(i,(d+2)%4),u=rnd()%8,ev=rnd()%64,side=rnd()%2;
 G A=g[i],B=g[k];int a=x[i]|2*x[j]|4*x[k],v=A==EMPTY?a:eval(A,a);active+=a!=v;
 x[i]=v&1;x[j]=(v>>1)&1;x[k]=(v>>2)&1;
 // One conserved construction unit per gate, free substrate diffuses. No reward or usage counter in law.
 // Independently choose two directions with identical marginals. Linkage depends on
 // local operation's output parity relation; no fitness or occupancy score.
 int d2=rnd()%4,j2=nb(i,d2),context=rnd()%8;U rv=rnd();
 if(ev<8){
 eligible++;bool ma=free[i]>0,mb=other[i]>0;
 if(ma){free[i]--;free[j]++;fa++;}
 if(mb){other[i]--;other[j2]++;fb++;}
 }
 if(ev>=8&&ev<16){eligible++;if(pair[i]){pair[i]--;pair[j]++;U id=cid[i].back();cid[i].pop_back();cid[j].push_back(id);emit(5,id,i,j,0,0,0);fa++;fb++;both++;}}
 // transient complexes bind and dissociate; neighbor catalyst can affect local binding
 if(ev>=17&&ev<20&&A!=EMPTY&&g[j]==EMPTY){
 move_try++;bool ok=m==1;
 if(m==2)ok=((eval(A,context)^eval(A,context^2))&1)!=0;
 if(m==3||(m==2&&(uncouple&2)))ok=occ>0&&(rv%(8*occ)<(U)mob);
 if(ok){g[j]=A;g[i]=EMPTY;gid[j]=gid[i];gid[i]=0;emit(3,gid[j],i,j,0,0,A);move++;}
 }
 if(ev>=20&&ev<24&&free[i]&&other[i]&&B!=EMPTY){
 bind_try++;
 bool link=((eval(B,context)^eval(B,context^1))&4)!=0;
 if(m==3||(uncouple&1))link=occ>0&&(rv%(8*occ)<(U)prop);
 if(find(disabled.begin(),disabled.end(),gid[k])!=disabled.end()){blocked_opportunities++;blocked_success+=link;link=false;}
 if(link){free[i]--;other[i]--;pair[i]++;U id=nextc++;cid[i].push_back(id);emit(4,id,i,gid[k],0,0,B);linked++;}
 }
 if(ev>=24&&ev<24+decay&&pair[i]){pair[i]--;U id=cid[i].back();cid[i].pop_back();emit(6,id,i,0,0,0,0);free[i]++;other[i]++;}
 if(ev>=16&&ev<17&&A!=EMPTY){emit(2,gid[i],i,0,0,0,A);gid[i]=0;prop-=propensity(A);mob-=mobility(A);occ--;g[i]=EMPTY;free[i]++;other[i]++;deaths++;}
 if(ev>=32&&ev<32+br&&g[j]==EMPTY&&(pair[j]||(free[j]&&other[j]))){
  attempts++;G z=EMPTY;
  if(A!=EMPTY&&B!=EMPTY){
   bool ok=true;
   if(ok)z=side?comp(A,B):comp(B,A);
  }
  if(z!=EMPTY){g[j]=z;prop+=propensity(z);mob+=mobility(z);occ++;U id=nextg++,c=0;if(pair[j]){pair[j]--;c=cid[j].back();cid[j].pop_back();}else{free[j]--;other[j]--;}gid[j]=id;emit(1,id,j,gid[i],gid[k],c,z);births++;linkbirth+=propensity(z);}
 }
 t++;
 }}
 void report(int arm){
 int n=0,f=0,fo=0;vector<G>types;
 for(int i=0;i<(int)g.size();i++){if((int)cid[i].size()!=pair[i]||bool(gid[i])!=(g[i]!=EMPTY))abort();f+=free[i]+pair[i];fo+=other[i]+pair[i];if(free[i]<0||other[i]<0||pair[i]<0)abort();if(g[i]!=EMPTY){n++;types.push_back(g[i]);if(comp(g[i],inv(g[i]))!=idperm())abort();}}
 int pp=0,mm=0;for(G q:g){pp+=propensity(q);mm+=mobility(q);}if(pp!=prop||mm!=mob||occ!=n)abort();if(n+f!=mass0||n+fo!=mass0)abort();sort(types.begin(),types.end());int k=unique(types.begin(),types.end())-types.begin();
 printf("%d,%d,%d,%d,%d,%d,%d,%llu,%d,%d,%d,%llu,%llu,%llu,%llu",L,m,decay,s,br,density,arm,(unsigned long long)t,n,f,k,(unsigned long long)births,(unsigned long long)deaths,(unsigned long long)attempts,(unsigned long long)active);printf(",%llu,%llu,%llu,%llu,%llu,%llu,",(unsigned long long)fa,(unsigned long long)fb,(unsigned long long)both,(unsigned long long)eligible,(unsigned long long)linked,(unsigned long long)linkbirth);printf("%d,%d,%d,%llu,%llu,%llu\n",occ,prop,mob,(unsigned long long)move,(unsigned long long)move_try,(unsigned long long)bind_try);
 }
 void save(int arm){ofstream f("replay_"+to_string(br)+"_"+to_string(density)+"_"+to_string(L)+"_"+to_string(m)+"_"+to_string(decay)+"_"+to_string(s)+"_"+to_string(arm)+"_"+to_string(t)+".bin",ios::binary);f.write((char*)x.data(),x.size());f.write((char*)g.data(),g.size()*4);f.write((char*)free.data(),free.size()*4);f.write((char*)other.data(),other.size()*4);f.write((char*)pair.data(),pair.size()*4);if(!f)abort();}
};



int main(int argc,char**argv){int L=32,h=atoi(argv[1]),seed=atoi(argv[2]);string path=to_string(h)+"_"+to_string(seed);
 W w(L,2,1,seed,32,h);w.run(512ULL*L*L);w.report(0);W base=w;
 ifstream f("block_"+path+".txt");int n;f>>n;vector<U>a(n),b(n);for(auto&i:a)f>>i;for(auto&i:b)f>>i;if(!f)return 2;
 for(int arm=1;arm<=3;arm++){
 W v=base;v.clear();disabled=arm==2?a:arm==3?b:vector<U>{};blocked_opportunities=blocked_success=0;
 for(U id:disabled)if(find(v.gid.begin(),v.gid.end(),id)==v.gid.end())abort();
 for(int t:{16,48,64}){v.run(U(t)*L*L);v.report(arm);printf("block,%d,%d,%d,%llu,%llu,%llu\n",h,seed,arm,(unsigned long long)v.t,(unsigned long long)blocked_opportunities,(unsigned long long)blocked_success);}
 }return 0;
}
