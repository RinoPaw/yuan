from pathlib import Path
p=Path(r'D:\yuan-experiments\batch29')
s=(Path.home()/'yuan-foundations/batch27/host.cpp').read_text()
a=s.index('void cpu(');b=s.index('void verify(',a)
s=s[:a]+r'''void cpu(vector<U>&d,Config c){
 const int dx[]={-2,-1,-1,-1,0,0,0,0,1,1,1,2},dy[]={0,-1,0,1,-2,-1,1,2,-1,0,1,0};
 for(U w=0;w<c.W;w++){
 auto get=[&](U k)->U&{return d[k*c.W+w];};
 auto bit=[&](U i){return get(H+9*i)&1;};
 auto tab=[](U g,U s){return (g>>(1+4*s))&15;};
 U r=get(0),t=get(1);
 auto input=[&](U i,U p){U a=get(H+9*i+1+p);if(a!=E)return bit(a);U env=(get(H+9*i)>>9)&1;
 if(c.mode==6||c.mode==7)return env^((p+t/1024)&1);
 if(c.mode==10)return (i%8+t/512+p)&1;
 if(c.mode==11)return (i/8+(t/512)%4+p)&1;
 return (i/8+p+t/1024)&1;};
 for(U k=0;k<c.steps;k++,t++){
 U i=next(r)%N,j=H+9*i,g=get(j),a=input(i,0),b=input(i,1),s=input(i,2);
 U v=(tab(g,s)>>(a+2*b))&1;get(4)+=(g&1)!=v;get(j)=(g&~1u)|v;
 U event=next(r)%10000,off=next(r)%12,u=((int(i/8)+dx[off]+8)%8)*8+(int(i%8)+dy[off]+8)%8,ub=H+9*u,h=get(ub),rp=next(r)%8;
 if(event<160){
 U old=get(j),z=old,p=1+rp,mask=1u<<p;
 if(c.mode==1)z=old^mask;
 if(c.mode==2)z=(old&~mask)|(bit(u)<<p);
 if(c.mode==3){z=(old&~mask)|(h&mask);get(ub)=(h&~mask)|(old&mask);}
 if(c.mode==4)z=old^(h&mask);
 if(c.mode==5){U f=tab(old,s),q=tab(h,s),nf=0;for(U k=0;k<4;k++)nf|=((f>>(((q>>k)&1)|(k&2)))&1)<<k;U sh=1+4*s;z=(old&~(15u<<sh))|(nf<<sh);}
 if(z!=old){get(j)=z;get(7)++;}
 }
 if(c.mode==6||c.mode==7){U own=get(j),env=(own>>9)&1;
 if(event>=160&&event<500){U nv=c.mode==6?v:(h>>9)&1;get(j)=(own&~512u)|(nv<<9);get(7)+=nv!=env;}
 if(event>=500&&event<800){U nv=(h>>9)&1;get(j)=(own&~512u)|(nv<<9);get(7)+=nv!=env;}}
 if(event>=4000)continue;
 U p=next(r)%3,q=next(r)%2,coin=next(r)%10000,src=get(j+1+p);
 U n=U(get(j+1)!=E)+U(get(j+2)!=E)+U(get(j+3)!=E);
 if(src==E){
 if(get(ub+4+q)!=E||get(j+1)==u||get(j+2)==u||get(j+3)==u)continue;
 get(5)++;U f=bit(u)!=v?9:1;if(c.mode==8)f=3+2*n;if(c.mode==9)f=((get(j)>>9)&1)==((get(ub)>>9)&1)?9:1;
 if(coin<min(10000u,c.ar*f/5)){get(j+1+p)=u;get(ub+4+q)=i;get(j+6+p)=t+1;get(2)++;}
 }else{
 get(6)++;U f=bit(src)==v?1:9;if(c.mode==8)f=9-2*n;if(c.mode==9)f=((get(j)>>9)&1)==((get(H+9*src)>>9)&1)?1:9;
 if(coin<min(10000u,c.cr*f/5)){U sb=H+9*src,op=get(sb+4)==i?4:5;get(sb+op)=E;get(j+1+p)=E;get(j+6+p)=0;get(3)++;}
 }
 }get(0)=r;get(1)=t;
 }
}
''' + s[b:]
s=s.replace('d[j*W+w]=(a<<1)|(b<<3)|(next(r)&1);','const U tables[]={6,7,8,14}; d[j*W+w]=(tables[a]<<1)|(tables[b]<<5)|(next(r)&1)|((next(r)&1)<<9);')
(p/'host.cpp').write_text(s)
