
#include <iostream>
#include <fstream>
#include <vector>
#include <cstring>
#include <chrono>
#include <stdexcept>
#include <algorithm>
#include <cstdint>
using namespace std;

using U=uint32_t;
constexpr U N=64,H=8,K=H+9*N,E=64;
struct Config{U W,steps,mode,ar,cr;};
U next(U&r){r^=r<<13;r^=r>>17;r^=r<<5;return r;}
vector<U> init(U W,U seed){
 vector<U>d(K*W);
 for(U w=0;w<W;w++){
  U r=seed+0x9e3779b9u*(w+1);if(!r)r=1;
  for(U i=0;i<N;i++){
   U a=next(r)%4,b=(a+1+next(r)%3)%4,j=H+9*i;
   const U tables[]={6,7,8,14}; d[j*W+w]=(tables[a]<<1)|(tables[b]<<5)|(next(r)&1)|((next(r)&1)<<9);
   for(U p=1;p<=5;p++)d[(j+p)*W+w]=E;
  }d[w]=r;
 }return d;
}
ofstream trace; vector<U> blocked;
void emit(U w,U t,U kind,U i,U actor,U p,U old,U value,U aux,U a,U b,U state){
 U row[]={w,t,kind,i,actor,p,old,value,aux,a,b,state};
 if(trace.is_open())trace.write((char*)row,sizeof(row));
}
void cpu(vector<U>&d,Config c){
 const int dx[]={-2,-1,-1,-1,0,0,0,0,1,1,1,2},dy[]={0,-1,0,1,-2,-1,1,2,-1,0,1,0};
 for(U w=0;w<c.W;w++){
 auto get=[&](U k)->U&{return d[k*c.W+w];};
 auto bit=[&](U i){return get(H+9*i)&1;};
 auto tab=[](U g,U s){return (g>>(1+4*s))&15;};
 U r=get(0),t=get(1);
 auto input=[&](U i,U p){U a=get(H+9*i+1+p);if(a!=E)return bit(a);
 U env=(get(H+9*i)>>9)&1,phase=t/1024,m=c.mode%16,h=c.mode/16,v=(i/8+p+phase)&1;
 if(m==10||h==1)v=(i%8+t/512+p)&1;
 if(m==11||h==2)v=(i/8+(t/512)%4+p)&1;
 if(h==3)v=(i/8+i%8+p+phase)&1;
 if(h==4)v=U((phase+p+i/8)%8==0);
 if(h==5){U a=i*2654435761u,n=0;while(a){n+=a&1;a>>=1;}v=(n+(phase>>1)+p)&1;}
 return m==6||m==7?env^v:v;};
 for(U k=0;k<c.steps;k++,t++){
 U i=next(r)%N,j=H+9*i,g=get(j),a=input(i,0),b=input(i,1),s=input(i,2);
 U v=(tab(g,s)>>(a+2*b))&1;get(4)+=(g&1)!=v;get(j)=(g&~1u)|v;
 U event=next(r)%10000,off=next(r)%12,u=((int(i/8)+dx[off]+8)%8)*8+(int(i%8)+dy[off]+8)%8,ub=H+9*u,h=get(ub),rp=next(r)%8;
 if(event<160 && !(blocked.size() && ((i==blocked[2*w] && u==blocked[2*w+1]) || (u==blocked[2*w] && i==blocked[2*w+1])))){
 U old=get(j),z=old,p=1+rp,mask=1u<<p;
 if((c.mode%16)==1)z=old^mask;
 if((c.mode%16)==2)z=(old&~mask)|(bit(u)<<p);
 if((c.mode%16)==3){z=(old&~mask)|(h&mask);get(ub)=(h&~mask)|(old&mask);}
 if((c.mode%16)==4)z=old^(h&mask);
 if((c.mode%16)==5){U f=tab(old,s),q=tab(h,s),nf=0;for(U k=0;k<4;k++)nf|=((f>>(((q>>k)&1)|(k&2)))&1)<<k;U sh=1+4*s;z=(old&~(15u<<sh))|(nf<<sh);}
 if((c.mode%16)==12){U src=get(j+3);if(src!=E){U v2=tab(get(H+9*src),s),shift=1+4*s;z=(old&~(15u<<shift))|(v2<<shift);}}
 if((c.mode%16)==13){U shift=1+4*s,mask=15u<<shift;z=(old&~mask)|(h&mask);get(ub)=(h&~mask)|(old&mask);}
 if((c.mode%16)==14){U mask=512u;z=(old&~mask)|(h&mask);get(ub)=(h&~mask)|(old&mask);}
 if((c.mode%16)==15)z=old^((v!=(g&1))?mask:0u);
 if((c.mode%16)==13 && (h&510)!=(get(ub)&510))emit(w,t,2,u,i,s,h,get(ub),0,a,b,v);
 if(z!=old){U actor=(c.mode%16)==12?get(j+3):u;emit(w,t,2,i,actor,s,old,z,0,a,b,v);get(j)=z;get(7)++;}
 }
 if((c.mode%16)==6||(c.mode%16)==7){U own=get(j),env=(own>>9)&1;
 if(event>=160&&event<500){U nv=(c.mode%16)==6?v:(h>>9)&1;get(j)=(own&~512u)|(nv<<9);get(7)+=nv!=env;}
 if(event>=500&&event<800){U nv=(h>>9)&1;get(j)=(own&~512u)|(nv<<9);get(7)+=nv!=env;}}
 if(event>=4000)continue;
 U p=next(r)%3,q=next(r)%2,coin=next(r)%10000,src=get(j+1+p);
 U n=U(get(j+1)!=E)+U(get(j+2)!=E)+U(get(j+3)!=E);
 if(src==E){
 if(get(ub+4+q)!=E||get(j+1)==u||get(j+2)==u||get(j+3)==u)continue;
 get(5)++;U f=bit(u)!=v?9:1;if((c.mode%16)==8)f=3+2*n;if((c.mode%16)==9)f=((get(j)>>9)&1)==((get(ub)>>9)&1)?9:1;
 if(coin<min(10000u,c.ar*f/5)){emit(w,t,0,i,u,p,64,u,q,bit(u),v,coin);get(j+1+p)=u;get(ub+4+q)=i;get(j+6+p)=t+1;get(2)++;}
 }else{
 get(6)++;U f=bit(src)==v?1:9;if((c.mode%16)==8)f=9-2*n;if((c.mode%16)==9)f=((get(j)>>9)&1)==((get(H+9*src)>>9)&1)?1:9;
 if(coin<min(10000u,c.cr*f/5)){U sb=H+9*src,op=get(sb+4)==i?4:5;emit(w,t,1,i,src,p,src,64,get(j+6+p),bit(src),v,coin);get(sb+op)=E;get(j+1+p)=E;get(j+6+p)=0;get(3)++;}
 }
 }get(0)=r;get(1)=t;
 }
}
void verify(const vector<U>&d,U W){
 for(U w=0;w<W;w++){auto get=[&](U k){return d[k*W+w];};U n=0;
  for(U i=0;i<N;i++){U j=H+9*i;
   for(U p=0;p<3;p++){U a=get(j+1+p),b=get(j+6+p);if(a==E){if(b)throw runtime_error("birth");continue;}
    if(a>=N||a==i||!b||b>get(1))throw runtime_error("edge");
    for(U k=p+1;k<3;k++)if(get(j+1+k)==a)throw runtime_error("duplicate");
    U sb=H+9*a;if(get(sb+4)!=i&&get(sb+5)!=i)throw runtime_error("reciprocal");
    int dx=abs(int(a/8)-int(i/8)),dy=abs(int(a%8)-int(i%8));if(min(dx,8-dx)+min(dy,8-dy)>2)throw runtime_error("locality");n++;
   }
   for(U p=4;p<=5;p++){U a=get(j+p);if(a==E)continue;if(a>=N)throw runtime_error("out");U z=H+9*a;if(get(z+1)!=i&&get(z+2)!=i&&get(z+3)!=i)throw runtime_error("out reciprocal");}
  }if(n!=get(2)-get(3))throw runtime_error("count");
 }
}

int main(int argc,char**argv){try{
 if(argc!=8)throw runtime_error("input W steps mode output trace");
 U W=stoul(argv[2]),steps=stoul(argv[3]),mode=stoul(argv[4]);vector<U>d(K*W);
 ifstream in(argv[1],ios::binary|ios::ate);if(!in||in.tellg()!=streamoff(d.size()*4))throw runtime_error("size");
 in.seekg(0);in.read((char*)d.data(),d.size()*4);verify(d,W);
 blocked.resize(2*W);ifstream blk(argv[7],ios::binary);blk.read((char*)blocked.data(),blocked.size()*4);if(!blk)throw runtime_error("block file");trace.open(argv[6],ios::binary);if(!trace)throw runtime_error("trace");
 cpu(d,Config{W,steps,mode,900,1600});verify(d,W);trace.close();
 ofstream out(argv[5],ios::binary);out.write((char*)d.data(),d.size()*4);if(!out)throw runtime_error("write");
 return 0;
 }catch(exception&e){cerr<<e.what()<<endl;return 1;}}
