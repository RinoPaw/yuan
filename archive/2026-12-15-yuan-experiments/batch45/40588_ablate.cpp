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
 vector<vector<int>> ta,tb,tc;vector<int> gd,hd,ldep;vector<uint8_t> blocked;U blockOpp=0,blockPaid=0;
 U taggedBirth=0,taggedLink=0,taggedFold=0,taggedFreight=0,recursiveBirth=0,recursiveLink=0;int maxDepth=0;
 int pop(vector<int>&v){if(v.empty())abort();int a=v.back();v.pop_back();return a;}
 void shift(vector<vector<int>>&a,int i,int j){int v=pop(a[i]);a[j].push_back(v);}
 int consume(int i){if(C[i]){C[i]--;int v=pop(tc[i]);return max(v&65535,v>>16);}A[i]--;B[i]--;return max(pop(ta[i]),pop(tb[i]));}
 void release(int i,int n){for(int j=0;j<n;j++){ta[i].push_back(0);tb[i].push_back(0);}}
 
 int geom=2,origin=0,policy=3,rateLink=2,net=0,frate=1,delivery=0;U made=0,qualified=0,enabledBirth=0,delivered=0;U freight=0,fcost=0,carried=0,twostep=0,routebirth=0;U lb=0,ld=0,lcost=0,scost=0,luse=0,lqual=0,lbremote=0,ltries=0;U feasible=0,available=0,chosen=0,dirs[3]={},hits[3]={},cand[4]={};int L,m,rate,layout,seed,occ=0,tr=0,actn=0,bound=0;U fold=0,unfold=0,bd=0,releasecost=0;U r,t=0,charge0=0,feed=0,use=0,heat=0,opcost=0,bindcost=0,birthcost=0,movecost=0,birth=0,death=0,bind=0,move=0,pass=0,extra=0,extraTry=0;
 vector<uint8_t>x,f,H,links;vector<G>g;vector<int>A,B,C;
 U rnd(){r^=r>>12;r^=r<<25;r^=r>>27;return r*2685821657736338717ULL;}
 W(int l,int m0,int rt,int h,int s):L(l),m(m0),rate(rt),layout(h),seed(s),r(4056001+s),x(l*l),f(l*l,2),H(l*l),links(l*l),g(l*l),A(l*l),B(l*l),C(l*l),ta(l*l),tb(l*l),tc(l*l),gd(l*l),hd(l*l),ldep(4*l*l),blocked(4*l*l){
 for(int i=0;i<L*L;i++){x[i]=rnd()&1;G q=base(rnd()%5);g[i]=rnd()%100<70?q:EMPTY;A[i]=B[i]=g[i]==EMPTY;if(A[i])release(i,1);occ+=g[i]!=EMPTY;tr+=transport(g[i]);}
 actn=occ;charge0=2*L*L;
 }
 int nb(int i,int d){return ((i/L+(d==0)-(d==1)+L)%L)*L+(i%L+(d==2)-(d==3)+L)%L;}
 bool pay(int i,int n,U &counter){if(f[i]<n)return false;f[i]-=n;use+=n;counter+=n;return true;}
 U stock(){U v=0;for(auto q:f)v+=q;return v;}
 void clear(){blockOpp=blockPaid=0;taggedBirth=taggedLink=taggedFold=taggedFreight=recursiveBirth=recursiveLink=0;maxDepth=0;made=qualified=enabledBirth=delivered=0;freight=fcost=carried=twostep=routebirth=0;lb=ld=lcost=scost=luse=lqual=lbremote=ltries=0;feasible=available=chosen=0;for(auto&v:dirs)v=0;for(auto&v:hits)v=0;for(auto&v:cand)v=0;fold=unfold=bd=releasecost=0;charge0=stock();feed=use=heat=opcost=bindcost=birthcost=movecost=birth=death=bind=move=pass=extra=extraTry=0;}
 void run(U n,int arm=0){while(n--){
 int i=rnd()%x.size(),d=rnd()%4,j=nb(i,d),k=nb(i,d^1),ev=rnd()%64,u=rnd()%8,ctx=rnd()%8,side=rnd()%2,drive=rnd()%32,leak=rnd()%128,rd=rnd()%8;U rv=rnd();
 G p=H[i]&&m!=5?EMPTY:g[i],q=H[k]&&m!=5?EMPTY:g[k];int phase=rnd()%64,slow=rnd()%8,coin=rnd()%8,turn=rnd()%6;
 int rel[3]={d^1,d^2,d^3},idx=geom==0?0:geom==1?1+turn%2:turn%3;
 if(geom==2&&idx)idx=3-idx; G pp[3];for(int a=0;a<3;a++){int b=nb(i,rel[a]);pp[a]=H[b]&&m!=5?EMPTY:g[b];}
 if(geom>=3&&p!=EMPTY){
 int v=x[i]|2*x[j]|4*x[k];
 if(geom==4)v=ctx;
 if(geom>=5){v=(pp[0]!=EMPTY)|2*(pp[1]!=EMPTY)|4*(pp[2]!=EMPTY);if(geom==6){int r=rv%3;v=((v<<r)|(v>>(3-r)))&7;}}
 int z=eval(p,v);idx=z<6?z/2:turn%3;
 }
 int kk=nb(i,rel[idx]);G parent=pp[idx];
 int slot=rnd()%4,ldir=rnd()%4,alt=rnd()%4,lp=rnd()%64,signal=rnd()%64;
 int target=nb(nb(i,slot),slot);bool linked=(links[i]>>slot)&1;int preDepth=ldep[4*i+slot];bool inhibited=blocked[4*i+slot];
 bool enabled=linked&&arm!=2&&net!=0;bool remote=enabled&&ev>=25&&ev<28;
 if(enabled&&arm==7)target=nb(nb(i,alt),alt);
 int hop=rnd()%4,frev=rnd()%32;bool two=false;
 if(enabled&&net==4&&arm!=9&&(links[target]&(1<<hop))){
 int z=nb(nb(target,hop),hop);if(z!=i){target=z;two=true;}
 }
 if(remote){parent=g[target];}
 
  bool source=layout==0||(i/L<L/4);
 int threshold=layout==0?rate:4*rate;
 if(arm!=4&&source&&drive<threshold&&f[i]<4){f[i]++;feed++;}
 if(leak==0&&f[i]){f[i]--;heat++;}
 if(rd<4&&f[i]&&f[j]<4){f[i]--;f[j]++;pass++;}
 if(rd>=4&&rd<6&&q!=EMPTY&&f[j]&&f[i]<4){
 extraTry++;bool ok=((eval(q,ctx)^eval(q,ctx^4))&2)!=0;
 if(ok){f[j]--;f[i]++;extra++;}
 }

 if(ev<8){if(A[i]){A[i]--;A[j]++;shift(ta,i,j);}if(B[i]){B[i]--;B[nb(i,u%4)]++;shift(tb,i,nb(i,u%4));}}
 if(ev>=8&&ev<16&&C[i]){C[i]--;C[j]++;shift(tc,i,j);}
 if(ev==16&&p!=EMPTY&&!H[i]){tr-=transport(p);occ--;actn--;g[i]=EMPTY;A[i]++;B[i]++;release(i,1);gd[i]=0;death++;}
 if(ev>=17&&ev<20&&p!=EMPTY&&!H[i]&&g[j]==EMPTY&&pay(i,1,movecost)){g[j]=p;g[i]=EMPTY;gd[j]=gd[i];gd[i]=0;move++;
 if(net>=3&&!(links[i]&links[j])){carried+=__builtin_popcount(links[i]);for(int d=0;d<4;d++)if(links[i]&(1<<d)){ldep[4*j+d]=ldep[4*i+d];ldep[4*i+d]=0;blocked[4*j+d]=blocked[4*i+d];blocked[4*i+d]=0;}links[j]|=links[i];links[i]=0;}
 }
 if(ev>=20&&ev<24&&q!=EMPTY&&A[i]&&B[i]&&((eval(q,ctx)^eval(q,ctx^1))&4)&&pay(i,1,bindcost)){A[i]--;B[i]--;C[i]++;int aa=pop(ta[i]),bb=pop(tb[i]);tc[i].push_back(aa|(bb<<16));bind++;}
 if(ev==24&&C[i]){C[i]--;A[i]++;B[i]++;int v=pop(tc[i]);ta[i].push_back(v&65535);tb[i].push_back(v>>16);}
 if(ev>=28&&ev<32&&p!=EMPTY){int a=x[i]|2*x[j]|4*x[k],v=eval(p,a);if(a!=v&&pay(i,1,opcost)){x[i]=v&1;x[j]=(v>>1)&1;x[k]=(v>>2)&1;}}
 bool wasReady=C[j]||(A[j]&&B[j]);bool movedResource=false;
 if(net>=2&&enabled&&frev<frate&&target!=i){
 int src=target,dst=delivery==0?i:delivery==1?j:delivery==2?nb(i,alt):j;
 // Transport only along existing link then one adjacent step (one charge per hop).
 // Match all branches to two-charge cost including source and inert controls.
 int *from=nullptr,*to=nullptr;
 if(C[src]){from=&C[src];to=&C[dst];}
 else if(u&1){if(A[src]){from=&A[src];to=&A[dst];}}
 else if(B[src]){from=&B[src];to=&B[dst];}
 if(inhibited)blockOpp++;if(src!=dst&&from&&pay(i,2,fcost)){blockPaid+=inhibited;
 freight++;if(delivery!=3&&!inhibited){
 int depth=1+preDepth;if(depth>=32767)abort();
 if(from==&C[src]){int v=pop(tc[src]);tc[dst].push_back(max(v&65535,depth)|(max(v>>16,depth)<<16));}
 else if(from==&A[src]){ta[dst].push_back(max(pop(ta[src]),depth));}
 else{tb[dst].push_back(max(pop(tb[src]),depth));}
 taggedFreight+=depth>1;
 --*from;++*to;movedResource=true;delivered+=dst==j;}
 }
 }
 bool newlyReady=!wasReady&&(C[j]||(A[j]&&B[j]));
 if((ev>=32||remote)&&p!=EMPTY&&parent!=EMPTY&&g[j]==EMPTY&&f[j]>=2){qualified++;made+=wasReady; }
  if((ev>=32||remote)&&p!=EMPTY&&g[j]==EMPTY&&(C[j]||(A[j]&&B[j]))&&f[j]>=2){
 int n=0;for(G v:pp)n+=v!=EMPTY;feasible++;cand[n]++;available+=n>0;chosen+=parent!=EMPTY;dirs[idx]++;hits[idx]+=parent!=EMPTY;if(remote)lqual++;
 }
 if((ev>=32||remote)&&p!=EMPTY&&parent!=EMPTY&&g[j]==EMPTY&&(C[j]||(A[j]&&B[j]))&&pay(j,2,birthcost)){
 G z=side?comp(p,parent):comp(parent,p);g[j]=z;occ++;actn++;tr+=transport(z);gd[j]=consume(j);taggedBirth+=gd[j]>0;recursiveBirth+=gd[j]>1;maxDepth=max(maxDepth,gd[j]);birth++;enabledBirth+=newlyReady&&movedResource;luse+=remote;routebirth+=remote&&two;}
 // Reversible association with one additional material pair. Binding does not
 // inspect energy stock; release uses one charged unit.
 if(m&&phase<4&&g[i]!=EMPTY&&!H[i]&&(C[i]||(A[i]&&B[i]))){
 bool ok=coin<4;
 if(m==2)ok=((eval(g[i],ctx)^eval(g[i],ctx^4))&2)!=0;
 if(m==3||(m==2&&arm==3))ok=actn>0&&rv%(8*actn)<(U)tr;
 if(ok){hd[i]=consume(i);taggedFold+=hd[i]>0;H[i]=1;bound++;fold++;if(m!=5){actn--;tr-=transport(g[i]);}}
 }else if(H[i]&&phase>=4&&phase<8&&!(m==4&&ev==16)&&pay(i,1,releasecost)){
 H[i]=0;bound--;unfold++;C[i]++;tc[i].push_back(0);hd[i]=0;if(m!=5){actn++;tr+=transport(g[i]);}
 }else if(H[i]&&((m==4&&ev==16)||(m!=4&&phase==8&&slow==0))){
 if(m==5){actn--;tr-=transport(g[i]);}H[i]=0;bound--;occ--;g[i]=EMPTY;A[i]+=2;B[i]+=2;release(i,2);gd[i]=hd[i]=0;death++;bd++;
 }
 // A physical directed conduit at a site binds one material pair.
 // A conduit may persist after its original gate has moved or decayed.
 if(lp==0&&(links[i]&(1<<ldir))){links[i]^=1<<ldir;ldep[4*i+ldir]=0;blocked[4*i+ldir]=0;A[i]++;B[i]++;release(i,1);ld++;}
 if(policy&&arm!=6&&lp>=1&&lp<1+rateLink&&!(links[i]&(1<<ldir))&&g[i]!=EMPTY&&(C[i]||(A[i]&&B[i]))){
 ltries++;bool local=g[k]!=EMPTY,extended=false;
 bool ok=policy==1?coin<4:((eval(g[i],ctx)^eval(g[i],ctx^4))&2)!=0;
 if((local||extended)&&ok&&pay(i,1,lcost)){
 int z=consume(i);ldep[4*i+ldir]=gd[i];taggedLink+=gd[i]>0;recursiveLink+=z>0;links[i]|=1<<ldir;lb++;lbremote+=!local&&extended;
 }}
 if(enabled&&arm!=8&&signal==0&&x[i]!=x[target]&&pay(i,1,scost))swap(x[i],x[target]);

 t++;
 }}
 void report(int arm){int n=0,a=0,b=0,c=0,tr2=0,h=0,an=0,nlink=0;vector<G>gs;U energy=stock();
 for(int i=0;i<L*L;i++){if(A[i]<0||B[i]<0||C[i]<0||f[i]>4)abort();if(ta[i].size()!=A[i]||tb[i].size()!=B[i]||tc[i].size()!=C[i])abort();if(g[i]==EMPTY&&gd[i])abort();a+=A[i];b+=B[i];c+=C[i];if(H[i]&&g[i]==EMPTY)abort();h+=H[i];if(links[i]>15)abort();nlink+=__builtin_popcount(links[i]);if(g[i]!=EMPTY){n++;if(!H[i]||m==5){an++;tr2+=transport(g[i]);}gs.push_back(g[i]);if(comp(g[i],inv(g[i]))!=idperm())abort();}}
 if(n+h+nlink+a+c!=L*L||n+h+nlink+b+c!=L*L||n!=occ||h!=bound||an!=actn||tr2!=tr||energy+use+heat!=charge0+feed||use!=opcost+bindcost+birthcost+movecost+releasecost+lcost+scost+fcost)abort();
 sort(gs.begin(),gs.end());int types=unique(gs.begin(),gs.end())-gs.begin();
 printf("%d,%d,%d,%d,%d,%d,%llu,%d,%d,%d,%d,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%llu",L,m,rate,layout,seed,arm,(unsigned long long)t,n,c,types,tr,(unsigned long long)energy,(unsigned long long)charge0,(unsigned long long)feed,(unsigned long long)use,(unsigned long long)heat,(unsigned long long)opcost,(unsigned long long)bindcost,(unsigned long long)birthcost,(unsigned long long)movecost,(unsigned long long)birth,(unsigned long long)death,(unsigned long long)bind,(unsigned long long)move,(unsigned long long)pass,(unsigned long long)extra);printf(",%d,%d,%llu,%llu,%llu,%llu",bound,actn,(U)fold,(U)unfold,(U)bd,(U)releasecost);printf(",%d,%d,%llu,%llu,%llu",geom,origin,feasible,available,chosen);for(U v:dirs)printf(",%llu",v);for(U v:hits)printf(",%llu",v);for(U v:cand)printf(",%llu",v);printf(",%d,%d,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%llu",policy,nlink,lb,ld,lcost,scost,luse,lqual,lbremote,ltries);printf(",%d,%d,%llu,%llu,%llu,%llu,%llu,%d,%llu,%llu,%llu,%llu\n",rateLink,net,freight,fcost,carried,twostep,routebirth,delivery,made,qualified,enabledBirth,delivered);printf("trace,%llu,%llu,%llu,%llu,%llu,%llu,%d\n",taggedBirth,taggedLink,taggedFold,taggedFreight,recursiveBirth,recursiveLink,maxDepth);printf("block,%llu,%llu\n",blockOpp,blockPaid);
 }
 void save(int arm){ofstream o("ablate_"+to_string(delivery)+"_"+to_string(frate)+"_"+to_string(net)+"_"+to_string(rateLink)+"_"+to_string(policy)+"_"+to_string(origin)+"_"+to_string(geom)+"_"+to_string(L)+"_"+to_string(m)+"_"+to_string(rate)+"_"+to_string(layout)+"_"+to_string(seed)+"_"+to_string(arm)+"_"+to_string(t)+".bin",ios::binary);o.write((char*)x.data(),x.size());o.write((char*)f.data(),f.size());o.write((char*)H.data(),H.size());o.write((char*)links.data(),links.size());o.write((char*)g.data(),g.size()*4);o.write((char*)A.data(),A.size()*4);o.write((char*)B.data(),B.size()*4);o.write((char*)C.data(),C.size()*4);if(!o)abort();}
};








int main(int argc,char**argv){int seed=atoi(argv[1]);
 W w(32,5,4,0,seed);w.net=3;w.policy=2;w.rateLink=2;w.frate=0;w.run(512ULL*1024);w.clear();
 w.delivery=1;w.frate=16;w.run(256ULL*1024,1);w.report(0);w.save(0);
 vector<int> a,b;vector<bool> used(4096);U rr=w.r;
 for(int i=0;i<4096;i++)if((w.links[i/4]&(1<<(i%4)))&&w.ldep[i]>0){
 vector<int> q;int best=1000000;
 for(int j=0;j<4096;j++)if(!used[j]&&(w.links[j/4]&(1<<(j%4)))&&w.ldep[j]==0){
 int si=i/4,sj=j/4;int cost=100*(bool(w.g[si]!=EMPTY)!=bool(w.g[sj]!=EMPTY))+10*abs(w.f[si]-w.f[sj])+abs(__builtin_popcount(w.links[si])-__builtin_popcount(w.links[sj]));
 if(cost<best){q.clear();best=cost;}if(cost==best)q.push_back(j);}
 if(!q.empty()){int j=q[w.rnd()%q.size()];used[j]=true;a.push_back(i);b.push_back(j);}
 }
 w.r=rr;printf("selected,%d,%d\n",(int)a.size(),(int)b.size());
 for(int arm=1;arm<=3;arm++){
 W v=w;v.clear();if(arm>1)for(int i:arm==2?a:b)v.blocked[i]=1;
 v.run(256ULL*1024,1);v.report(arm);v.save(arm);
 }return 0;}

