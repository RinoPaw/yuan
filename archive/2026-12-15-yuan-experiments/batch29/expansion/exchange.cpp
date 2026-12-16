#include <iostream>
#include <fstream>
#include <vector>
#include <cstdint>
#include <algorithm>
#include <array>
#include <chrono>
#include <stdexcept>
#include <cmath>
#include <string>
using namespace std;
using U=uint64_t;
struct World{
 int L,mode,env;U t=0,r,changes=0,events=0;vector<uint8_t>x;
 U rand(){r^=r>>12;r^=r<<25;r^=r>>27;return r*2685821657736338717ULL;}
 int nb(int i,int d,int dist=1){int a=i/L,b=i%L;if(d==0)a=(a+dist)%L;if(d==1)a=(a+L-dist)%L;if(d==2)b=(b+dist)%L;if(d==3)b=(b+L-dist)%L;return a*L+b;}
 World(int l,int m,int e,U seed,int density):L(l),mode(m),env(e),r(seed?seed:1),x(l*l){
 for(auto &a:x)for(int k=0;k<8;k++)if(rand()%1000<(U)density)a|=1<<k;
 }
 int mass() const{int n=0;for(auto a:x)for(int k=0;k<8;k++)n+=(a>>k)&1;return n;}
 void step(){
 int c=rand()%x.size(),dir=rand()%4,side=rand()%2,coin=rand()%1024,p=rand()%8,q=rand()%8;
 uint8_t z=x[c];int dis=(mode&4)?1+((z>>6)&1):1;
 int a=nb(c,dir,dis),b=nb(c,(dir+(side?1:3))%4);
 if(mode&8)b=nb(a,(dir+2+side)%4);
 if(a==c||b==c||a==b){t++;return;}
 if((mode&3)==1){p=z&7;q=(z>>3)&7;}
 if((mode&3)==2){p=(p+(z&7))%8;q=(q+((z>>3)&7))%8;}
 if((mode&3)==3){p=z&7;q=(p+1+((z>>3)&3))%8;}
 bool gate=(mode&16)?(((z>>p)^(z>>q))&1):((z>>7)&1);
 if(mode&32)gate=!gate;
 if((mode&64)&&coin<128){
  if(x[a]!=x[b]){swap(x[a],x[b]);changes++;}
  events++;t++;return;
 }
 if(env==1&&c/L<L/4)gate=gate^((t/4096)&1);
 if(env==2&&c%L<L/4)gate=gate^((t/4096)&1);
 if(env==3&&c/L<L/4)gate=gate^((t/8192)&1);
 if(env==4&&((c/L+c%L)&3)==0)gate=gate^((t/4096)&1);
 if(env==5&&c/L==L/2)gate=gate^((t/2048)&1);
 if(gate){events++;int av=(x[a]>>p)&1,bv=(x[b]>>q)&1;if(av!=bv){x[a]^=1<<p;x[b]^=1<<q;changes++;}}
 t++;
 }
 void run(U n){while(n--)step();}
 void save(const string&p){ofstream f(p,ios::binary);f.write("YR30",4);f.write((char*)&L,4);f.write((char*)&t,8);f.write((char*)&r,8);f.write((char*)&changes,8);f.write((char*)&events,8);f.write((char*)x.data(),x.size());if(!f)throw runtime_error("write");}
 void load(const string&p){ifstream f(p,ios::binary);char magic[4];int l=0;f.read(magic,4);f.read((char*)&l,4);if(!f||string(magic,4)!="YR30"||l!=L)throw runtime_error("format");f.read((char*)&t,8);f.read((char*)&r,8);f.read((char*)&changes,8);f.read((char*)&events,8);f.read((char*)x.data(),x.size());if(!f||!r)throw runtime_error("read");}
 void report(){
 array<int,256> h{};double mean=double(mass())/(8*x.size()),ent=0,near=0;
 for(int i=0;i<(int)x.size();i++){h[x[i]]++;for(int d=0;d<4;d++){auto z=x[i]^x[nb(i,d)];for(int j=0;j<8;j++)near+=(z>>j)&1;}}
 for(int n:h)if(n){double p=double(n)/x.size();ent-=p*log2(p);}
 cout<<"{\"t\":"<<t<<",\"mass\":"<<mass()<<",\"changes\":"<<changes<<",\"events\":"<<events<<",\"entropy\":"<<ent<<",\"density\":"<<mean<<",\"neighbor_difference\":"<<near/(32*x.size())<<"}";
 }
};
int main(int argc,char**v){try{
 if(argc!=10)throw runtime_error("L mode env seed density steps prev out probe");
 int L=stoi(v[1]),mode=stoi(v[2]),env=stoi(v[3]);if(L<8||L>256||mode<0||mode>127||env<0||env>5)throw runtime_error("args");
 U seed=stoull(v[4]),steps=stoull(v[6]),probe=stoull(v[9]);
 World w(L,mode,env,seed,stoi(v[5]));if(string(v[7])!="-")w.load(v[7]);int mass=w.mass();auto t=chrono::steady_clock::now();w.run(steps);if(w.mass()!=mass)throw runtime_error("mass invariant");w.save(v[8]);
 cout<<"{\"state\":";w.report();cout<<",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-t).count();
 if(probe){World a=w,b=w;int i=0,j=L/2*L+L/2,bit=0,found=0;for(int k=0;k<8&&!found;k++)for(int s=1;s<L*L&&!found;s++){j=s;if(((b.x[i]^b.x[j])>>k)&1){bit=k;found=1;}}
 if(found){b.x[i]^=1<<bit;b.x[j]^=1<<bit;}
 cout<<",\"perturbed\":"<<found<<",\"probe\":[";
 for(int k=0;k<4;k++){a.run(probe/4);b.run(probe/4);if(a.mass()!=mass||b.mass()!=mass)throw runtime_error("probe mass");
 int n=0,sites=0;for(int z=0;z<L*L;z++){U q=a.x[z]^b.x[z];sites+=q!=0;for(int j=0;j<8;j++)n+=(q>>j)&1;}if(k)cout<<",";cout<<"{\"steps\":"<<(k+1)*(probe/4)<<",\"bit_difference\":"<<n<<",\"sites\":"<<sites<<"}";}
 cout<<"]";}
 cout<<"}\n";return 0;
 }catch(const exception&e){cerr<<e.what()<<endl;return 1;}}
