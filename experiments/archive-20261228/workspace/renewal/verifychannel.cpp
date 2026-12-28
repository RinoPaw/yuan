#include <iostream>
#include <cassert>
#include <set>
#include <map>
#include <sstream>
#define main original_main
#include "raw/context.cpp"
#undef main
struct Id{U t=0,stop=0,parent=0;int pos=0,g=0;G rule=0;};
struct Act{U t;int d,k;};
struct Hit {int ok=-1,empty=-1,v=-1,f=-1;U src=0;
 string vals()const{ostringstream s;s<<ok<<","<<empty<<","<<v<<","<<f<<","<<src;return s.str();}};
struct Outcome{int total=0,n=0; Hit y,z; vector<U> draws;};
struct Test{U x,y,z;};
vector<Id> ids;vector<vector<Act>> acts;
string key;ofstream ver("native.csv"),one("singles.csv"),pairs("pairs.csv");
U H;
void force(W&w,int j,int k,U t){
 // External activation uses the actual local free unit and energy. A diagnostic tag is never read by dynamics.
 auto &s=w.x[j];assert(s.f[k]&&s.e);
 --s.e;--s.f[k];s.v[k]++;w.tags[j][k].push_back(0);
 w.provenance[j][k].push_back({0,0,0,0,t});w.check();
}
void cut(W&w,int j,U t,U b){
 int k=ids[b].rule%4;auto&q=w.x[j];
 auto&st=w.provenance[j][k];assert(!st.empty()&&st.back()[0]==b&&st.back()[4]==t);
 st.pop_back();w.tags[j][k].pop_back();--q.v[k];++q.f[k];++w.heat;w.check();
}
struct Record{U t,i;int g;G rule;};
map<U,map<U,Record>> normal;
map<U,U> stop_rng;
struct Frame{U t,actor;int site,to,e,g;U birth,act;Hit hh;
 Frame(W&w):t(w.t),birth(w.birth),act(w.act){
   RNG r=w.r;site=r.next()%w.x.size();actor=w.x[site].id;
   to=w.nb(site,r.next()%4);r.next();e=r.next()%64;int c=r.next()%2;
   G rule=w.x[site].rule;g=4*(eval(rule,c?1:3)%4)+eval(rule,c?2:4)%4;
   auto&q=w.x[to];hh.empty=q.g<0;hh.v=q.v[g/4];hh.f=q.f[g%4];
   if(hh.v)hh.src=w.provenance[to][g/4].back()[0];
 }
};
void complete(W&w,U b){
 U a=ids[b].parent,end=ids[a].stop;int n=0;
 while(w.t<end){
   Frame f(w);w.run(1);
   if(f.actor==b && w.act>f.act){cut(w,f.to,f.t,b);n++;}
   if(f.actor==a&&f.e>=40){
      auto p=normal[a].find(f.t);bool was=p!=normal[a].end(),is=w.birth>f.birth;
      if(was!=is || (was&&p->second.rule!=w.x[f.to].rule))
       ver<<key<<","<<b<<","<<a<<","<<f.t<<","<<(was?(is?"rule":"lost"):"gain")<<","<<(was?p->second.i:0)<<"\n";
   }
   if(w.t%(16ULL*w.L*w.L)==0)w.check();
 }
 assert(w.r.r==stop_rng[end] && w.x[ids[a].pos].id==a);w.check();
 ver<<key<<","<<b<<","<<a<<","<<end<<",count,"<<n<<"\n";
}
Outcome once(W w,Test t,U a,U b,Act p,int type,Act r={0,0,0},int alternate=-1){
 Outcome o;U end=ids[a].stop;bool did=false;
 if(alternate>=0){assert(w.t==r.t+1);force(w,r.d,alternate,r.t);did=true;}
 while(w.t<end){
   Frame f(w);w.run(1);
   if(f.t==p.t){assert(f.actor==b && f.to==p.d && w.act==f.act+1);cut(w,p.d,p.t,b);did=true;}
   if(f.t==ids[t.y].t || f.t==ids[t.z].t){
      auto &obj=ids[f.t==ids[t.y].t?t.y:t.z];
      assert(f.actor==a&&f.to==obj.pos&&f.e>=40&&f.g==obj.g);
      f.hh.ok=w.birth>f.birth;if(!f.hh.ok)f.hh.src=0;
      assert(f.hh.ok==int(f.hh.empty&&f.hh.v&&f.hh.f));
      (f.t==ids[t.y].t?o.y:o.z)=f.hh;
   }
   if(f.actor==a&&w.birth>f.birth)++o.total;
   if(type==1 && f.t>ids[t.y].t && f.t<ids[t.z].t && !o.y.ok){
      for(auto s:acts[t.y])if(s.t==f.t){
         assert(f.to==s.d && f.e>=24 && f.e<40);
         auto &q=w.x[f.to];
         int busy=(w.act!=f.act),energy=q.e,stock=q.f[s.k],menu=0,ok=0,from=0;
         if(!busy && energy && stock)for(int k=0;k<4;k++)if(q.f[k]){
           menu|=1<<k;
           auto r2=once(w,t,a,b,p,2,s,k);
           if(r2.z.ok){ok|=1<<k;if(r2.z.src==0)from|=1<<k;}
         }
         pairs<<key<<","<<a<<","<<t.x<<","<<t.y<<","<<t.z<<","<<p.t<<","<<s.t<<","<<f.actor<<","<<s.d<<","<<s.k<<","<<busy<<","<<energy<<","<<stock<<","<<menu<<","<<ok<<","<<from<<"\n";
      }
   }
   if(w.t%(16ULL*w.L*w.L)==0)w.check();
 }
 w.check();assert(did && w.r.r==stop_rng[end] && w.x[ids[a].pos].id==a && o.z.ok!=-1);
 return o;
}
int main(){
 logf0.open("/dev/null");events.open("/dev/null");fluxlog.open("/dev/null");
 int L,mode,n,m;
 ver<<"key,part,A,t,event,value\n";
 one<<"key,A,X,Y,Z,part,t,target,k,okY,spaceY,activeY,freeY,srcY,okZ,spaceZ,activeZ,freeZ,srcZ,total\n";
 pairs<<"key,A,X,Y,Z,tX,tY,occupant,target,k,busy,energy,stock,menu,ok,from\n";
 while(cin>>key>>L>>mode>>n>>m){
   H=2048ULL*L*L;ids.assign(100000,{});acts.assign(100000,{});normal.clear();stop_rng.clear();
   set<U> matters,owners;vector<Test> cases(m);
   for(int h=0;h<n;h++){U v;cin>>v;matters.insert(v);}
   for(auto &t:cases)cin>>t.x>>t.y>>t.z;
   ifstream li("raw/runs/"+key+"/lineage.bin",ios::binary);array<U,8> l;
   while(li.read((char*)l.data(),64)){
     if(l[1]==2){ids[l[2]].stop=l[0];continue;}
     ids[l[2]]={l[0],H,l[4],int(l[3]),int(l[6]),G(l[7])};
     if(matters.count(l[2]))owners.insert(l[4]);
     if(l[0]>=H/2)normal[l[4]][l[0]]={l[0],l[2],int(l[6]),G(l[7])};
   }
   for(U a:owners)stop_rng[ids[a].stop]=0;
   ifstream ev("raw/runs/"+key+"/events.bin",ios::binary);
   while(ev.read((char*)l.data(),64))if(!l[1] && matters.count(l[5]))acts[l[5]].push_back({l[0],int(l[3]),int(l[4])});
   W ref(L,16,261600,2,4);ref.run(H/2);ref.mode=mode;ref.check();
   for(auto &[dest,seed]:stop_rng){ref.run(dest-ref.t);ref.check();seed=ref.r.r;}
   W w(L,16,261600,2,4);w.run(H/2);w.mode=mode;w.check();
   map<U,U> ordered;
   for(U b:matters)ordered[ids[b].t]=b;
   for(auto [t,b]:ordered){
     w.run(t+1-w.t);w.check();assert(w.x[ids[b].pos].id==b);
     W r=w;complete(r,b);
     for(auto c:cases)if(c.x==b){
       U a=ids[b].parent;
       for(auto src:{c.y,c.x}){
         for(auto p:acts[src])if(p.t<ids[src==c.y?c.z:c.y].t){
           auto o=once(w,c,a,src,p,src==c.x?1:0);
           one<<key<<","<<a<<","<<b<<","<<c.y<<","<<c.z<<","<<src<<","<<p.t<<","<<p.d<<","<<p.k<<","<<o.y.vals()<<","<<o.z.vals()<<","<<o.total<<"\n";
         }
       }
     }
   }
   cerr<<key<<" "<<n<<" parts checked, "<<m<<" triples\n";
 }
}
