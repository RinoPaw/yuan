#include "mobile_v2.hpp"
#include <sstream>
#include <map>
#include <utility>
u64 bit(int j){return 1ULL<<j;}
int pop(u64 m){return __builtin_popcountll(m);}
double chance(int k){return .25*(1+k)*exp(min(0.,(12*k-8)*.05));}
struct Graph{
 u64 x=0,y=0;
 void update(World &a,int i){
   for(int d=0;d<4;d++){
    int j=nb[i][d];if(j<0)continue;
    u64 &mask=(d%2)?y:x;
    u64 edge=bit(min(i,j));if(con(a.g[i],a.g[j],d))mask|=edge;else mask&=~edge;
   }
 }
 u64 used()const{return x|(x<<1)|y|(y<<8);}
 u64 expand(u64 m)const{
   for(;;){
    u64 p=m|((x&m)<<1)|((y&m)<<8)|(x&(m>>1))|(y&(m>>8));
    if(p==m)return p;
    m=p;
   }
 }
 void audit(World &a)const{
   Graph b;for(int i=0;i<64;i++)b.update(a,i);assert(x==b.x&&y==b.y);
 }
};
struct Start{
 int frame,n,i,t,c,f,dt,dc,k,serial,E,F;string state;int ids[64];
 void read(string row,int sd,int ar){
   replace(row.begin(),row.end(),',',' ');istringstream s(row);int x,y;
   s>>x>>y>>frame>>n>>i>>t>>c>>f>>dt>>dc>>k>>serial>>state;
   assert(x==sd&&y==ar&&state.size()==64);
   for(int &id:ids)s>>id;
   s>>E>>F;assert(s.good());
 }
 void init(World &w,int sd,int ar,u64 z,int mode){
   setup(w,sd,ar);w.serial=serial;w.rng=z;
   for(int j=0;j<64;j++){
     w.ids[j]=ids[j];int b=w.g[j]=state[j]=='a'?10:state[j]-'0';
     w.F+=b==9;w.W+=b==10;w.M+=mat(b);w.A+=act(b);w.R+=b>=9;
   }
   w.E=w.work=E;verify(w);assert(w.F==F);
   int prior=w.local(i);w.g[i]=5+dt;w.E+=w.local(i)-prior;w.work=w.E;verify(w);
   w.censor=mode==0;w.Tpos=t;w.Fpos=f;
 }
};

string label[8]={"AU","AR","CU","CR","HU","HR","IU","IR"};
struct Monitor{
 u64 r=0,c=0;int n=0,alt=0,shared=0,fresh=0,back=0,first=0,last=0,death=0,fin=0,controlEnd=0;
 void keep(u64 ok,int v){
   r&=ok;c&=ok;
   if(!r&&!death)death=v;
 }
 void move(u64 src,u64 dst){
   if(r&src)r^=src|dst;
   if(c&src)c^=src|dst;
 }
 void work(u64 user,u64 sup,bool f,bool w,int v){
   bool a=(user&r)&&(sup&r),b=(user&c)&&(sup&c);
   n+=a;alt+=b;shared+=a&&b;fresh+=a&&f;back+=a&&w;fin=a;controlEnd=b;
   if(a){if(!first)first=v;last=v;}
 }
 void send(u64 user,u64 sup){
   if(sup&r)r|=user;
   if(sup&c)c|=user;
 }
 void write(ostream &o){
   assert(n>=fresh+back&&shared<=min(n,alt));
   for(int a:{n,alt,shared,fresh,back,first,last,death,fin,controlEnd,pop(r),pop(c)})o<<','<<a;
 }
};
void run(int sd,int ar,bool l,const string&p){
 string id=to_string(sd)+"_"+to_string(ar)+".csv",path=p.substr(0,p.size()-7)+"contact_";
 ifstream s(path+(l?"j":"m")+"_starts_"+id),ref(p+"n_"+id);
 ofstream o(p+"o_"+id);assert(s.good()&&ref.good()&&o.good());
 o<<"seed,bath,frame,rep,z,mode,recover,match,any,hash,rng";
 for(string name:label)for(string suff:{"","P","J","F","W","First","Last","Dead","Fin","PFin","End","PEnd"})o<<','<<name<<suff;
 o<<'\n';string row;getline(s,row);getline(ref,row);
 map<int,Start> records;
 while(getline(s,row)){Start x;x.read(row,sd,ar);records[x.frame]=x;}
 while(getline(ref,row)){
  replace(row.begin(),row.end(),',',' ');istringstream line(row);int seed,bath,frame,rep,mode,ig,tg,recov,match,ai,at;u64 z,h,rng;
  line>>seed>>bath>>frame>>rep>>z>>mode>>ig>>tg>>recov>>h>>rng>>match>>ai>>at;
  assert(sd==seed&&ar==bath&&line.good());if(!recov)continue;
  Start &w=records.at(frame);World a;w.init(a,sd,ar,z,mode);
  Monitor marks[8];Graph e;u64 active=0,ext=0,rev=0;int any=0;
  for(int v=1;v<=262144;v++){
    a.step(burn+v);
    if(a.bi>=0){
      u64 m=bit(a.bi);ext&=~m;rev&=~m;if(a.g[a.bi]==9)ext|=m;
    }
    if(a.from>=0&&a.g[a.dest]>=9){
      u64 m=bit(a.from),x=m|bit(a.dest);
      if(ext&m)ext^=x;
      if(rev&m)rev^=x;
    }
    if(v==recov){
      assert(a.ids[w.i]==w.ids[w.i]&&a.ids[w.t]==w.ids[w.t]&&con(a.g[w.i],a.g[w.t],w.dt));
      for(int j=0;j<64;j++)e.update(a,j);
      active=a.activeSet();
      for(int d=0;d<8;d++){
       marks[d].r=bit(w.i)|bit(w.t);
       if(match>=0)marks[d].c=bit(ai)|bit(at);
       if(d<2)marks[d].keep(active,v);
      }
    }else if(v>recov){
      if(a.changed>=0&&(a.from<0||a.g[a.dest]<9)){
        e.update(a,a.changed);if(a.dest>=0)e.update(a,a.dest);
        if(a.from>=0){
          u64 x=bit(a.from),y=bit(a.dest);
          if(active&x)active^=x|y;
          for(auto &m:marks)m.move(x,y);
        }
        u64 ok=a.bi<0?~0ULL:~bit(a.bi);
        for(int d=0;d<8;d++)marks[d].keep(ok&(d<2?active:d<4?e.used():d<6?(active|e.used()):~0ULL),v);
      }else if(a.off>=0){
        active&=~bit(a.off);
        for(int d:{0,1,4,5})marks[d].keep(d<2?active:(active|e.used()),v);
      }else if(a.activated>=0)active|=bit(a.activated);
    }
    if(a.ri>=0){
      u64 b=bit(a.ri);
      if(a.newsite<0){rev|=b;assert(!(ext&b));}
      else{
        if(v>recov){
          int j=a.newsite;u64 user=bit(j),support=a.neighbors(j),news=0;
          int k=pop(support);
          if(k){
            bool need=a.uniform>=chance(k-1);
            if(v>2048&&v>ig&&v>tg&&a.ids[j]>w.serial){
              for(int x:nb[j])if(x>=0&&(support&bit(x))&&a.ids[x]>w.serial)news|=bit(x);
              if(news){
                any++;
                for(auto &m:marks)m.work(user,news,ext&b,rev&b,v);
              }
            }
            for(int d=0;d<8;d++)if(need||!(d%2))marks[d].send(user,support);
          }
        }
        ext&=~b;rev&=~b;
      }
    }
    if(v%32768==0){
       verify(a);assert(active==a.activeSet());e.audit(a);
       for(int k:{0,1}){
        assert(!(marks[k].r&~marks[k+4].r)&&!(marks[k+2].r&~marks[k+4].r)&&!(marks[k+4].r&~marks[k+6].r));
        for(int d:{0,2,4,6})assert(!(marks[d+1].r&~marks[d].r));
       }
    }
  }
  assert(a.rng==rng&&a.h==h&&w.F+a.addF-a.lostF-a.F==a.fwd-a.rev);
  o<<sd<<','<<ar<<','<<frame<<','<<rep<<','<<z<<','<<mode<<','<<recov<<','<<match<<','<<any<<','<<h<<','<<rng;
  for(auto &m:marks)m.write(o);
  o<<'\n';
 }
 o.close();assert(o.good());
}
int main(int argc,char**argv){
 assert(argc==2);grid();string p=argv[1];
 #pragma omp parallel for schedule(dynamic,1) num_threads(22)
 for(int k=0;k<256;k++)run((k%2?12643001:12642001)+k/4,(k/2)%2?3:1,k%2==0,p);
 cout<<"O complete 256 worlds"<<endl;
}

