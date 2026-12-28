#include <cassert>
#include <iostream>
#define main other_main
#include "raw/context.cpp"
#undef main
G recode(G r,int k){
 int j=0;
 if(int(r%4)==k)return r;
 for(j=1;j<8;j++)if(eval(r,j)==k)break;
 assert(j<8);G mask=eval(r,0)^eval(r,j);
 G out=r^mask^(mask<<(3*j));assert(out%4==G(k));return out;
}
int main(){
 logf0.open("/dev/null");events.open("/dev/null");fluxlog.open("/dev/null");
 W base(64,16,261600,2,4);base.run(7328980);base.check();
 assert(base.x[3685].id==38376&&base.x[3685].rule==9342858);
 cout<<"Xtype,Ytype,Yexists,Yrule,Xacts,Yacts,Zexists,Zspace,Zactive,Zfree,total\n";
 for(int x=0;x<4;x++)for(int y=0;y<4;y++){
   W w=base;U id=0;G yr=0;int nx=0,ny=0,Z=0,space=0,active=0,free1=0,n=0;
   while(w.t<8388608){
     auto r=w.r;int i=r.next()%4096,j=w.nb(i,r.next()%4);r.next();int e=r.next()%64;
     U t=w.t,old=w.birth,act=w.act,who=w.x[i].id;
     int typ=(who==38376?x:id && who==id?y:-1);G rule=w.x[i].rule;
     if(typ>=0&&e>=24&&e<40)w.x[i].rule=recode(rule,typ);
     if(t==8377605){assert(who==38256 && j==3750);space=w.x[j].g<0;active=w.x[j].v[3];free1=w.x[j].f[0];}
     w.run(1);
     if(w.x[i].id==who)w.x[i].rule=rule;
     if(w.act!=act&&typ>=0){if(who==38376)++nx;else ++ny;}
     if(t==7689271){assert(who==38256&&j==3685);if(w.birth!=old){assert(w.x[j].g==11);id=w.x[j].id;yr=w.x[j].rule;}}
     if(t==8377605){Z=w.birth!=old;assert(!Z||w.x[j].g==12);}
     if(w.birth!=old&&who==38256)n++;
     if(w.t%65536==0)w.check();
   }
   w.check();assert(w.x[3749].id==38256);
   cout<<x<<","<<y<<","<<(id!=0)<<","<<yr<<","<<nx<<","<<ny<<","<<Z<<","<<space<<","<<active<<","<<free1<<","<<n<<"\n";
 }
}
