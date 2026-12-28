#include <cassert>
#include <iostream>
#define main original_main
#include "raw/context.cpp"
#undef main
void go_to(W &w,U t){while(w.t<t){U step=w.L*w.L*16;w.run(min(t-w.t,step-w.t%step));w.check();}}
int main(){
 logf0.open("/dev/null");events.open("/dev/null");fluxlog.open("/dev/null");
 string key;int L,mode,pos;U a,x,y,z,tx,ty,tz,stop;G A;
 cout<<"branch,A,X,Y,Z,changed_item,control,rescue,old,new,power_old,power_new,okY,okZ,total,outputs,RNG\n";
 while(cin>>key>>L>>mode>>pos>>a>>x>>y>>z>>tx>>ty>>tz>>stop>>A){
  W orig(L,16,261600,2,4);go_to(orig,1024*L*L);orig.mode=mode;go_to(orig,tx+1);U prng=0;
  assert(orig.x[pos].id==a && orig.x[pos].rule==A);
  for(U b:{x,y}){
   go_to(orig,b==x?tx+1:ty+1);
   int j=-1;for(int idx=0;idx<L*L;idx++)if(orig.x[idx].id==b)j=idx;assert(j>=0);
   int m=-1;for(int d=0;d<4;d++)if(orig.nb(pos,d)==j)m=orig.nb(pos,d^1);assert(m>=0);
   G old=orig.x[j].rule;G baseline=orig.x[m].id!=0 && mode==2?comp(A,A):A;
   for(int mode2=0;mode2<3;mode2++)for(int fix=0;fix<2;fix++){
     G rule=mode2==0?old:mode2==1?A:baseline;
     if(fix && rule%4==old%4)continue;
     W w=orig;w.x[j].rule=rule;w.check();int okY=(b==y),okZ=0,n=okY,acts=0;
     while(w.t<stop){
       RNG r=w.r;int i=r.next()%(L*L);r.next();r.next();int ev=r.next()%64;
       bool read=i==j && w.x[i].id==b && ev>=24 && ev<40;
       auto num=w.birth,t=w.t,act=w.act;
       if(fix&&read)w.x[i].rule=old;
       w.run(1);
       if(fix&&read&&w.x[j].id==b)w.x[j].rule=rule;
       if(read&&w.act!=act)acts++;
       if(i==pos && w.birth>num){n++;if(t==ty)okY=1;if(t==tz)okZ=1;}
       if(w.t%(16ULL*L*L)==0)w.check();
     }
     w.check();assert(w.x[pos].id==a && w.x[pos].rule==A);
     if(!prng)prng=w.r.r;assert(prng==w.r.r);
     if(mode2==0)assert(okY&&okZ);
     cout<<key<<","<<a<<","<<x<<","<<y<<","<<z<<","<<b<<","<<(mode2==0?"orig":mode2==1?"copy":"self")<<","<<fix<<","<<old<<","<<rule<<","<<(old%4)<<","<<(rule%4)<<","<<okY<<","<<okZ<<","<<n<<","<<acts<<","<<w.r.r<<"\n";
   }
  }
 }
}
