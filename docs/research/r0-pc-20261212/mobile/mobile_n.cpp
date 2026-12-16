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
int deg(World &a,int i){int k=0;for(int d=0;d<4;d++){int j=nb[i][d];k+=j>=0&&con(a.g[i],a.g[j],d);}return k;}
struct Label{
 u64 g=0,u=0,r=0;
 void init(u64 sites,const Graph &e){g=e.expand(sites);u=r=sites;}
 void adjust(World &a,const Graph &e){
   if(!g)return;
   u64 alive=e.used();
   if(a.bi>=0)alive&=~bit(a.bi);
   if(a.from>=0){
      u64 src=bit(a.from),dest=bit(a.dest);
      if(g&src)g|=dest;
      if(u&src)u|=dest;
      if(r&src)r|=dest;
   }
   g=e.expand(g&alive);u&=alive;r&=alive;
   assert(!(u&~g)&&!(r&~u));
 }
 void transmit(u64 user,u64 send,bool need){
   if(send&u)u|=user;
   if(need&&(send&r))r|=user;
   assert(!(u&~g)&&!(r&~u));
 }
};
struct Count{
 int n=0,g=0,u=0,r=0,rf=0,rw=0,need=0,pg=0,pu=0,pr=0,jg=0,ju=0,jr=0,firstG=0,firstR=0;
 void mark(int v,const Label &a,const Label &b,u64 user,u64 supp,bool necessary,bool fresh,bool rec){
   if(!supp)return;
   n++;
   bool G=(user&a.g)&&(supp&a.g),U=(user&a.u)&&(supp&a.u),R=(user&a.r)&&(supp&a.r);
   bool P=(user&b.g)&&(supp&b.g),Q=(user&b.u)&&(supp&b.u),Z=(user&b.r)&&(supp&b.r);
   if(!firstG&&G)firstG=v;
   if(!firstR&&R)firstR=v;
   g+=G;u+=U;r+=R;rf+=R&&fresh;rw+=R&&rec;need+=necessary&&(supp&a.r);
   pg+=P;pu+=Q;pr+=Z;jg+=P&&G;ju+=Q&&U;jr+=Z&&R;
 }
 static void names(ostream&o,string p){
   for(string n:{"","G","U","R","RF","RW","Need","PG","PU","PR","JG","JU","JR","FirstG","FirstR"})o<<','<<p<<n;
 }
 void write(ostream&o)const{
   assert(n>=g&&g>=u&&u>=r&&r>=rf+rw&&n>=pg&&pg>=pu&&pu>=pr);
   for(int v:{n,g,u,r,rf,rw,need,pg,pu,pr,jg,ju,jr,firstG,firstR})o<<','<<v;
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
void playback(int seed,int ar,bool prior,const string &p){
 string b=prior?"l":"m",id=to_string(seed)+"_"+to_string(ar)+".csv",path=p.substr(0,p.size()-7)+"contact_";
 ifstream s(path+(prior?"j":"m")+"_starts_"+id),ref(path+b+"_long_"+id);
 ofstream o(p+"n_"+id);assert(o.good()&&s.good()&&ref.good());
 o<<"seed,bath,frame,rep,z,mode,igone,tgone,recover,hash,rng,match,ai,at,same0,joinG,joinU,joinR,startG,lostG,lostU,lostR,endG,endU,endR,allFwd,allRev,eligible,strict,postNet";
 for(string name:{"fix","any","away"})Count::names(o,name);
 o<<'\n';string row;getline(s,row);getline(ref,row);
 while(getline(s,row)){
   Start w;w.read(row,seed,ar);int i=w.i,t=w.t;
   for(int rep:{0,1})for(int mode:{0,3}){
    u64 z=(u64(seed)<<32)|(u64(ar)<<28)|(u64(w.frame)<<8)|rep;
    u64 rec[4][33];
    for(int j=0;j<4;j++){
      string l;getline(ref,l);replace(l.begin(),l.end(),',',' ');istringstream r(l);
      for(int d=0;d<33;d++){string v;r>>v;assert(!v.empty());rec[j][d]=stoull(v);}
      auto b0=rec[j];assert(b0[0]==u64(seed)&&b0[1]==u64(ar)&&b0[2]==u64(w.frame)&&b0[3]==u64(rep)&&b0[4]==z&&b0[5]==u64(mode)&&b0[6]==(32768ULL<<j));
    }
    if(!rec[3][10]||!rec[3][11])continue;
    World a;w.init(a,seed,ar,z,mode);
    int e0=a.E,recov=0,ig=0,tg=0,check=0,score=-1,ai=-1,at=-1,start=0,same=0;
    int joinG=0,joinU=0,joinR=0,lg=0,lu=0,lr=0,af=0,av=0,elig=0,strict=0;
    u64 ext=0,rev=0;Graph e;Label tr,ph;Count fix,any,away;
    for(int v=1;v<=262144;v++){
      a.step(burn+v);
      if(a.leaving==w.ids[i])ig=v;
      if(a.leaving==w.ids[t])tg=v;
      if(a.bi>=0){
        u64 k=bit(a.bi);ext&=~k;rev&=~k;if(a.g[a.bi]==9)ext|=k;
      }
      if(a.from>=0&&a.g[a.dest]>=9){
        u64 m=bit(a.from),x=m|bit(a.dest);
        if(ext&m)ext^=x;
        if(rev&m)rev^=x;
      }
      if(!recov&&v<=2048&&a.ids[i]==w.ids[i]&&a.ids[t]==w.ids[t]&&con(a.g[i],a.g[t],w.dt)){
       recov=v;
       for(int h=0;h<64;h++)e.update(a,h);
       tr.init(bit(i)|bit(t),e);start=pop(tr.g);
       for(int x=0;x<64;x++)if(x!=i&&x!=t&&mat(a.g[x])&&act(a.g[x])==act(a.g[i])){
        for(int d=0;d<4;d++){
         int y=nb[x][d];if(y<0||y==i||y==t||!con(a.g[x],a.g[y],d)||act(a.g[y])!=act(a.g[t]))continue;
         int gap=abs(depth(i)-depth(x))+abs(depth(t)-depth(y))+abs(deg(a,i)-deg(a,x))+abs(deg(a,t)-deg(a,y));
         if(score<0||gap<score||(gap==score&&make_pair(x,y)<make_pair(ai,at))){score=gap;ai=x;at=y;}
        }
       }
       if(ai>=0){ph.init(bit(ai)|bit(at),e);same=tr.g==ph.g;}
      }else if(recov&&a.changed>=0&&(tr.g||ph.g)){
        if(a.from<0||a.g[a.dest]<9){
         e.update(a,a.changed);if(a.dest>=0)e.update(a,a.dest);
         tr.adjust(a,e);ph.adjust(a,e);
        }
      }
      if(a.ri>=0){
        u64 m=bit(a.ri);
        if(a.newsite<0){
          if(ig&&tg&&v>2048)av++;
          rev|=m;assert(!(ext&m));
        }else{
         int j=a.newsite;u64 target=bit(j),send=a.neighbors(j),ns=0;
         int k=pop(send);bool need=k&&a.uniform>=chance(k-1);
         assert(abs(a.accept-chance(k))<1e-12&&a.uniform<a.accept);
         if(ig&&tg&&v>2048){
          af++;
          if(a.ids[j]>w.serial&&k){
            for(int u:nb[j])if(u>=0&&(send&bit(u))&&a.ids[u]>w.serial)ns|=bit(u);
            if(ns){
              elig++;strict+=need;
              any.mark(v,tr,ph,target,ns,need,ext&m,rev&m);
              if(j==t)fix.mark(v,tr,ph,target,ns&bit(i),need,ext&m,rev&m);
              if(j!=i&&j!=t)away.mark(v,tr,ph,target,ns&~(bit(i)|bit(t)),need,ext&m,rev&m);
            }
          }
         }
         tr.transmit(target,send,need);ph.transmit(target,send,need);
         ext&=~m;rev&=~m;
        }
      }
      if(recov){
       if(!lg&&!tr.g)lg=v;
       if(!lu&&!tr.u)lu=v;
       if(!lr&&!tr.r)lr=v;
       if(score>=0){
        if(!joinG&&tr.g&&tr.g==ph.g)joinG=v;
        if(!joinU&&tr.u&&tr.u==ph.u)joinU=v;
        if(!joinR&&tr.r&&tr.r==ph.r)joinR=v;
       }
      }
      if(v==(32768<<check)){
        auto x=rec[check++];
        verify(a);if(recov&&(tr.g||ph.g))e.audit(a);
        assert(x[7]==u64(recov)&&x[10]==u64(ig)&&x[11]==u64(tg)&&a.h==x[21]&&x[32]==a.rng&&x[31]==u64(a.heat));
        assert(w.F+a.addF-a.lostF-a.F==a.fwd-a.rev&&x[23]==u64(a.F)&&x[24]==u64(a.addF)&&x[25]==u64(a.lostF));
        assert(x[26]==u64(a.fwd)&&x[27]==u64(a.rev)&&x[28]==u64(e0)&&x[29]==u64(a.E)&&x[30]==u64(a.work-e0));
      }
    }
    assert(check==4&&ig&&tg&&elig==any.n);
    o<<seed<<','<<ar<<','<<w.frame<<','<<rep<<','<<z<<','<<mode<<','<<ig<<','<<tg<<','<<recov<<','<<a.h<<','<<a.rng<<','<<score<<','<<ai<<','<<at<<','<<same<<','<<joinG<<','<<joinU<<','<<joinR<<','<<start<<','<<lg<<','<<lu<<','<<lr<<','<<pop(tr.g)<<','<<pop(tr.u)<<','<<pop(tr.r)<<','<<af<<','<<av<<','<<elig<<','<<strict<<','<<af-av;
    fix.write(o);any.write(o);away.write(o);o<<'\n';
   }
 }
 assert(!getline(ref,row));o.close();assert(o.good());
}
int main(int argc,char**argv){
 assert(argc==2||argc==3);grid();string p=argv[1];int n=argc==3?stoi(argv[2]):256;
 #pragma omp parallel for schedule(dynamic,1) num_threads(22)
 for(int k=0;k<n;k++)playback((k%2?12643001:12642001)+k/4,(k/2)%2?3:1,k%2==0,p);
 cout<<"N complete "<<n<<" worlds"<<endl;
}

