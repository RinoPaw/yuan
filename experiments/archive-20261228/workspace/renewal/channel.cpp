// Native reference plus sparse deviations, one per original assembly, no shared treatment.
#include <cassert>
#include <iostream>
#include <tuple>
#define main original_main
#include "raw/context.cpp"
#undef main
struct Cell{
 int g,e;G rule; array<int,4> f,v;
 Cell()=default;
 Cell(const Site& a):g(a.g),e(a.e),rule(a.rule),f(a.f),v(a.v){}
 bool operator==(const Cell &s)const{return g==s.g&&e==s.e&&rule==s.rule&&f==s.f&&v==s.v;}
};
struct Draw{
 int i,j,o,k,ev,c,drive,dec,rel;
 Draw(W &w){RNG r=w.r;i=r.next()%w.x.size();int d=r.next()%4;j=w.nb(i,d);o=w.nb(i,d^1);k=r.next()%4;ev=r.next()%64;c=r.next()%2;drive=r.next()%8;dec=r.next()%128;rel=r.next()%64;}
};
struct Out{bool act=false,birth=false;int nv=-1,nf=-1,empty=-1;};
inline Out step(Cell &s,Cell &q,G p,const Draw&d,int mode,bool suppress){
 Out u;int k=d.k;
 if(d.drive<4&&s.e<4)++s.e;
 if(!d.rel&&s.e)--s.e;
 if(d.rel==1&&s.v[k]){--s.v[k];++s.f[k];}
 if(!d.dec&&s.g>=0){++s.f[s.g/4];++s.f[s.g%4];s.g=-1;s.rule=EMPTY;}
 if(d.ev<16){if(s.f[k]){--s.f[k];++q.f[k];}}
 else if(d.ev<24){if(s.v[k]){--s.v[k];++q.v[k];}}
 else if(d.ev<40){
   if(s.g>=0){int h=eval(s.rule,0)%4;
     if(q.f[h]&&q.e){u.act=true;--q.e;if(!suppress){--q.f[h];++q.v[h];}}
   }
 }else if(s.g>=0){
   int f=eval(s.rule,d.c?1:3)%4,g=eval(s.rule,d.c?2:4)%4;
   u.nv=q.v[f];u.nf=q.f[g];u.empty=q.g<0;
   if(u.empty&&u.nv&&u.nf){
     --q.v[f];--q.f[g];q.g=4*f+g;q.rule=s.rule;
     if(mode==2&&p!=EMPTY)q.rule=d.c?comp(s.rule,p):comp(p,s.rule);
     if(mode==3&&p!=EMPTY)q.rule=comp(s.rule,comp(p,inv(s.rule)));
     u.birth=true;
   }
 }
 return u;
}
struct Record{
 U A=0,born=0;int activations=0,quenched=0,lost=0,gain=0,altered=0;
};
struct Work{int flags=0;Cell s,q;G o=EMPTY;};
int run(int L,int mode,string key){
 U begin=1024ULL*L*L,end=begin*2;
 W w(L,16,261600,2,4);
 w.run(begin);w.check();w.mode=mode;
 const U first=w.nextid;
 vector<Record> rec(100000);vector<Work> scratch(100000);
 vector<bool> exited(100000);vector<int> work;
 typedef pair<int,Cell> Diff;
 vector<vector<Diff>> diff(L*L);vector<Diff> nextI,nextJ;
 U updates=0;
 for(U t=begin;t<end;++t){
   Draw d(w);Cell I(w.x[d.i]),J(w.x[d.j]);G O=w.x[d.o].rule;
   U id=w.x[d.i].id,prev=w.birth,ac=w.act;
   assert((id!=0)==(I.g>=0));
   if(id&&!d.dec)exited[id]=true;
   auto use=[&](int x)->Work&{Work &p=scratch[x];if(!p.flags)work.push_back(x);return p;};
   for(auto &item:diff[d.i]){auto &p=use(item.first);p.flags|=1;p.s=item.second;}
   for(auto &item:diff[d.j]){auto &p=use(item.first);p.flags|=2;p.q=item.second;}
   if(d.ev>=40 && mode!=1)for(auto &item:diff[d.o]){auto &p=use(item.first);p.flags|=4;p.o=item.second.rule;}
   if(id>=first && d.ev>=24 && d.ev<40 && !exited[rec[id].A])use(id).flags|=8;
   Cell S=I,Q=J;
   Out orig=step(S,Q,O,d,mode,false);
   w.run(1);
   assert(S==Cell(w.x[d.i])&&Q==Cell(w.x[d.j]));
   assert((prev!=w.birth)==orig.birth && (ac!=w.act)==orig.act);
   if(orig.birth){U dest=w.x[d.j].id;assert(dest<rec.size() && id);rec[dest].A=id;rec[dest].born=t;}
   if(orig.act&&id>=first&&!exited[rec[id].A])rec[id].activations++;
   if(w.t%(16ULL*L*L)==0)w.check();
   nextI.clear();nextJ.clear();
   for(int x:work){
     Work &p=scratch[x];int flags=p.flags;p.flags=0;
     auto &r=rec[x];if(exited[r.A])continue;
     Cell s=(flags&1)?p.s:I,q=(flags&2)?p.q:J;
     G o=(flags&4)?p.o:O;
     bool cut=id==U(x);
     Out alt=step(s,q,o,d,mode,cut);
     updates++;
     if(cut&&alt.act)r.quenched++;
     if(id==r.A && d.ev>=40){
       assert(s.rule==I.rule&&s.g==I.g);
       if(orig.birth!=alt.birth || (orig.birth&&Q.rule!=q.rule)){
         string kind=(!orig.birth?"gain":!alt.birth?"lost":"rule");
         r.gain+=!orig.birth;r.lost+=!alt.birth;r.altered+=orig.birth&&alt.birth;
         cout<<key<<","<<x<<","<<r.A<<","<<t<<","<<kind<<","<<(orig.birth?w.x[d.j].id:0)<<","<<d.j<<","<<orig.empty<<","<<orig.nv<<","<<orig.nf<<","<<alt.empty<<","<<alt.nv<<","<<alt.nf<<"\n";
       }
     }
     if(!(s==S))nextI.emplace_back(x,s);
     if(!(q==Q))nextJ.emplace_back(x,q);
   }
   diff[d.i].swap(nextI);diff[d.j].swap(nextJ);work.clear();
 }
 w.check();
 for(U i=first;i<w.nextid;i++){
   auto &r=rec[i];assert(r.A);
   cerr<<key<<","<<i<<","<<r.A<<","<<r.born<<","<<r.activations<<","<<r.quenched<<","<<r.lost<<","<<r.gain<<","<<r.altered<<"\n";
 }
 return 0;
}
int main(int argc,char**argv){
 assert(argc==2);
 logf0.open("/dev/null");events.open("/dev/null");fluxlog.open("/dev/null");
 string key=argv[1];int L=stoi(key.substr(0,2));int mode=key[3]=='C'?1:key[3]=='S'?2:3;
 return run(L,mode,key);
}
