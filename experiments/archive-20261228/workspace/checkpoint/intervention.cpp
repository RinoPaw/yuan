// In-memory experimental copies only. Native W constructor, event dynamics, checks and RNG are unchanged.
#include <cassert>
#include <iostream>
#define main context_archive_main
#include "raw/context.cpp"
#undef main
int main(){
  logf0.open("/dev/null"); events.open("/dev/null");fluxlog.open("/dev/null");
  int L,mode,x,y,z,w,k,g,arms; U a,b,p,t,u; G A,B,P;
  while(cin>>L>>mode>>a>>b>>p>>x>>y>>z>>w>>k>>g>>t>>u>>A>>B>>P>>arms){
    const U cut=1024ULL*L*L;
    W init(L,16,261600,2,4);
    init.run(cut);init.check();init.mode=mode;
    init.run(t-cut);init.check();
    RNG inspect=init.r;
    assert(inspect.next()%(L*L)==U(x));
    int dir=inspect.next()%4;
    assert(init.nb(x,dir)==y && init.nb(x,dir^1)==w);
    inspect.next();assert(inspect.next()%64>=40);
    int c=inspect.next()%2;
    assert(init.x[x].id==a && init.x[x].rule==A && init.x[w].id==p && init.x[w].rule==P && init.x[y].g<0);
    init.run(1);init.check();
    assert(init.x[y].id==b && init.x[y].rule==B);
    U final_rng=0;
    for(int h=0;h<arms;h++){
      string tag; G V,I;cin>>tag>>V>>I;
      G test=V==EMPTY?A:(mode==3?comp(A,comp(V,inv(A))):(c?comp(A,V):comp(V,A)));
      assert(I==test);
      W m=init;m.x[y].rule=I;m.check();
      int all=0,withK=0,fromB=0,activations=0,at=0,empty=0,stock=-1,free_count=-1;
      U src=0,when=0;
      while(m.t<=u){
        RNG r=m.r;int actor=r.next()%(L*L),d=r.next()%4,target=m.nb(actor,d);
        r.next();int e=r.next()%64;int choice=r.next()%2;
        bool scan=actor==x && e>=40;
        int kind=4*(eval(A,choice?1:3)%4)+eval(A,choice?2:4)%4;
        U src0=0,when0=0;int n=0,f=0,isempty=0;
        if(scan){
          auto &q=m.x[target];isempty=q.g<0;
          n=q.v[kind/4];f=q.f[kind%4];
          if(n){auto &record=m.provenance[target][kind/4].back();src0=record[0];when0=record[4];}
        }
        if(m.t==u){assert(scan && target==z && kind==g);empty=isempty;stock=n;free_count=f;}
        U act=m.act,old=m.birth;
        m.run(1);
        if(actor==y && m.act!=act)activations++;
        if(scan){
          assert(m.x[x].id==a && m.x[y].id==b);
          assert((m.birth!=old)==bool(isempty && n && f));
          if(m.birth!=old){
            assert(src0 && m.x[target].g==kind);
            all++;withK+=kind/4==k;fromB+=src0==b;
            if(m.t==u+1){at=1;src=src0;when=when0;}
          }
        }
        if(m.t%(16ULL*L*L)==0)m.check();
      }
      assert(m.x[x].id==a && m.x[y].id==b);m.check();
      if(h==0)final_rng=m.r.r;
      assert(final_rng==m.r.r);
      cout<<L<<" "<<mode<<" "<<a<<" "<<tag<<" "<<c<<" "<<I<<" "<<(I%4)<<" "<<(I!=B)<<" "<<at<<" "<<empty<<" "<<stock<<" "<<free_count<<" "<<src<<" "<<when<<" "<<all<<" "<<withK<<" "<<fromB<<" "<<activations<<" "<<m.r.r<<"\n";
    }
  }
  assert(cin.eof());
}
