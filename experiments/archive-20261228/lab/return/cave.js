'use strict';
function CrystalMine(canvas){
 const W=448,H=248,T=Math.PI*2,{floor:F,cos,sin,round:R,max,min,abs}=Math;
 const make=()=>{const c=document.createElement('canvas');c.width=W;c.height=H;return c}
 const layer=make(),front=make(),ctx=canvas.getContext('2d');canvas.width=W;canvas.height=H;
 let g=ctx,seed=9843;
 const rand=()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296),pick=a=>a[F(rand()*a.length)],between=(a,b)=>a+F(rand()*(b-a+1))
 function box(x,y,w,h,c){g.fillStyle=c;g.fillRect(R(x),R(y),R(w),R(h))}
 function seg(x,y,X,Y,c,r=1){const n=max(1,abs(X-x),abs(Y-y));for(let i=0;i<=n;i++)box(x+(X-x)*i/n,y+(Y-y)*i/n,r,r,c)}
 function poly(pts,c){let top=F(min(...pts.map(t=>t[1]))),bottom=R(max(...pts.map(t=>t[1])));g.fillStyle=c;
 for(let y=top;y<=bottom;y++){let ends=[];for(let i=0;i<pts.length;i++){let [x1,y1]=pts[i],[x2,y2]=pts[(i+1)%pts.length];if((y1<=y&&y2>y)||(y1>y&&y2<=y))ends.push(R(x1+(x2-x1)*(y-y1)/(y2-y1)))}ends.sort((a,b)=>a-b);for(let i=0;i<ends.length;i+=2)g.fillRect(ends[i],y,ends[i+1]-ends[i],1)}}
 function halo(x,y,r,c){const f=g.createRadialGradient(x,y,0,x,y,r);f.addColorStop(0,c);f.addColorStop(1,'#00000000');g.fillStyle=f;g.fillRect(x-r,y-r,r*2,r*2)}
 const colors=[['#072644','#08567a','#168fcc','#38dcff','#99faff','#ecffff'],['#261848','#58388c','#8a56d1','#b77aff','#e3c8ff','#fff3ff'],['#351c32','#833230','#d96d29','#ffaf39','#ffe589','#ffffdc'],['#0b2530','#0c5953','#19a385','#3ae7aa','#a1ffcf','#e6fff6']];
 function prism(x,y,w,h,dx,p){
   const [a,b,c,d,e,f]=p,ax=x+dx,ay=y-h;
   const ps=[[x-w,y],[ax-w,ay+w*1.45],[ax,ay],[ax+w,ay+w*1.35],[x+w,y]];
   poly(ps,c);poly([ps[1],ps[2],[ax+1,ay+w*1.88]],f);poly([ps[2],ps[3],[ax+1,ay+w*1.88]],e);
   poly([ps[1],[ax+1,ay+w*1.88],[x-1,y],ps[0]],d);
   poly([ps[3],[x+w,y],[x,y]],b);seg(ax,ay,ax-w,ay+w*1.45,e);seg(ax-w,ay+w*1.45,x-w,y,e);
   seg(ax+1,ay+w*1.88,x,y,e);seg(ax+w,ay+w*1.35,x+w,y,d);
   if(h>19){seg(ax-w+3,ay+w*1.75,x-w+3,y-8,e);box(ax-w+2,ay+w+4,2,3,f)}
 }
 function gem(x,y,id,k=.95){
  let p=colors[id];halo(x,y-19*k,42*k,p[3]+'72');
  for(let [a,h,w,d]of [[-11,29,5,-9],[11,34,6,11],[0,48,8,2],[-9,21,5,-14],[9,18,4,11],[-3,13,3,-3]])prism(x+a*k,y,w*k,h*k,d*k,p)
 }
 function rocks(x,y,w,h,c){
  let [a,b,d,e]=c;
  const pts=[[x-w*.5,y],[x-w*.62,y-h*.52],[x-w*.26,y-h],[x+w*.24,y-h*.95],[x+w*.58,y-h*.43],[x+w*.44,y]];
  poly(pts,a);poly([pts[0],pts[1],pts[2],[x-w*.06,y-h*.45],[x-w*.21,y]],b);
  poly([pts[1],pts[2],pts[3],[x+w*.22,y-h*.7],[x-w*.12,y-h*.48]],d);
  seg(...pts[2],...pts[3],e)
 }
 const crag=['#0b1425','#132338','#263952','#35506a'],dark=['#070e1a','#0c1626','#142335','#253347'];
 function beam(x,y,X,Y,w){
  seg(x-1,y,X-1,Y,'#160f1c',w+2);seg(x,y,X,Y,'#422633',w);seg(x+1,y,X+1,Y,'#835037',w*.58);seg(x+1,y,X+1,Y,'#ad7043',1)
 }
 let lamps=[];
 function lantern(x,y){
  box(x-1,y-5,3,3,'#b28455');box(x-4,y-3,9,12,'#211626');box(x-3,y-2,7,1,'#bd7851');box(x-3,y,7,7,'#ff8730');box(x-2,y+1,5,5,'#ffcf56');box(x-1,y+1,3,4,'#fffbc2');box(x-3,y+8,7,1,'#a86131');lamps.push([x,y+3])
 }
 let isB=false;
 const routeX=i=>56+112*i;
 function stage(b){
  isB=b;seed=b?393123:22629;lamps=[];
  const water=b?'#995552':'#0d728a',distant=b?'#5e3950':'#11526b',back=b?'#342b48':'#112f48',light=b?'#ff9a52':'#1beede';
  g=layer.getContext('2d');g.clearRect(0,0,W,H);
  box(0,0,W,H,'#081423');halo(225,108,183,b?'#b95747':'#137c92');
  for(let h=0;h<3;h++){
    let col=[distant,back,'#101e33'][h];
    for(let x=0;x<460;x+=between(11,21)){
      const y=between(86+h*18,124+h*21)-abs(x-224)*.27;
      const w=between(18,42);
      poly([[x-w*.6,174],[x-7,y+14],[x,y],[x+8,y+10],[x+w*.55,174]],col);
      if(h<2)poly([[x,y],[x+3,y+32],[x+9,y+50],[x+8,y+10]],'#20203551')
    }
  }
  const lake=131;
  box(90,lake,279,55,'#0b2838');box(106,lake,241,9,water);
  for(let j=0;j<150;j++)box(between(113,349),between(lake,157),between(1,17),1,pick([back,water,distant,'#91ffed77','#183950']));
  halo(227,46,122,b?'#ffb448bf':'#41ede7ad');
  for(let j=0;j<6;j++){
    let x=between(173,270);
    poly([[x,0],[x+between(2,13),0],[x-33,144],[x-50,144]],'#a4fffb0e')
  }
  for(let i of [-1,1]){
   let x=224+i*125;for(let j=0;j<51;j++){
   const u=between(0,86),top=between(48,115)-u*.49;
   rocks(x+i*u,152,between(12,53),157-top,crag)}
   for(let j=0;j<6;j++)gem(224+i*between(85,125),124+between(0,9),b?2:0,rand()*.3+.15)
  }
  for(let j=0;j<92;j++){
   const x=between(-12,465),h=between(3,27)+abs(x-224)*.16;
   let w=between(4,18);
   poly([[x-w,-1],[x+w,-1],[x+5,h*.64],[x+1,h],[x-6,h*.6]],pick([back,'#0b2436','#0a1b2d',distant]))
  }
  for(let x=0;x<460;x+=9){
   const h=4+.00138*(x-224)**2+rand()*15;
   rocks(x,h,between(19,67),h+15,dark);
   if(rand()<.27)poly([[x-5,h-9],[x+7,h-9],[x+2,h+between(9,38)]],pick([dark[1],dark[2]]))
  }
  for(let i=0;i<2;i++){
   const x=i?385:44;
   beam(x-5,21,x-5,161,11);beam(x+25,23,x+25,173,9);beam(x,65,x+27,34,5);
   for(let y=75;y<166;y+=9){box(x+10,y,19,3,'#613839');box(x+10,y,19,1,'#99603b')}
   for(let j=0;j<4;j++)box(x-6,51+j*26,15,4,'#302634');
   beam(i?336:0,68,i?444:112,68,6);beam(i?341:112,75,i?386:48,111,6);
   for(let u=i?342:0;u<(i?449:116);u+=13)box(u,67,11,3,'#ca8147');
   for(let xx of i?[363,417]:[28,84]){let yy=between(89,103);seg(xx,72,xx,yy,'#392d30');lantern(xx,yy)}
  }
  for(let i=0;i<2;i++){let x=i?433:9;
   for(let j=0;j<20;j++)rocks(x+between(-10,10),157,between(20,65),between(36,143),dark)
  }
  for(let i=0;i<2;i++){
   const x=i?332:117;beam(x,19,x,32,4);seg(x+2,34,x+2,64,'#271c27',1);lantern(x+2,64)
  }
  for(let x=0;x<W;x++){let y=R(18+44*sin(Math.PI*x/W));box(x,y,1,2,'#100f1b');
   if(x%31===0&&x>30&&x<410){box(x,y+1,1,5,'#30223a');box(x-1,y+6,3,3,'#ffda90');halo(x,y+7,11,'#ffa13f98')}
  }
  for(let j=0;j<45;j++)rocks(between(0,W),200,between(18,45),between(21,49),crag)
  g=front.getContext('2d');g.clearRect(0,0,W,H);
  box(0,176,448,72,'#0d1523');
  for(let x=0;x<480;x+=between(6,14)){
   rocks(x,209,between(11,40),between(22,35),dark);
   rocks(x,186,between(12,29),between(5,17),crag)
  }
  for(let i=0;i<4;i++){
   let x=routeX(i);
   box(x-32,167,66,7,'#1c2439');box(x-30,166,62,3,'#354563');
   box(x-27,164,56,2,colors[i][2]);box(x-21,163,43,2,colors[i][4]);
   for(let j=0;j<20;j++)rocks(x+between(-36,36),177,between(3,11),between(3,11),crag)
  }
  for(let i=0;i<3;i++){
   let x=112+i*112;box(x-1,170,2,17,'#6f4643');box(x-3,169,6,3,'#ffd36c');
   for(let j=0;j<7;j++)box(x+between(-9,10),184+between(-8,4),3,1,'#40516a')
  }
  for(let x=0;x<W;x+=10){box(x,220,6,10,'#5e4034');box(x,222,2,3,'#b97a59')}
  for(let y of [218,225]){box(0,y,W,4,'#332934');box(0,y,W,2,'#758497');box(0,y,W,1,'#b4bec5')}
  for(let j=0;j<62;j++)rocks(between(0,W),251,between(12,42),between(6,23),dark);
  for(let i=0;i<11;i++)gem(between(0,W),252,b?2:0,.13+rand()*.14);
  g=ctx
 }
 let burst=[],cars=[116,330],target=cars.slice(),elapsed=0,shakes=[0,0,0,0],player=false;
 function cart(x,c,n,up){
  let y=up?211:220;
  x=R(x);y+=R(.65*sin(x*.34));
  for(let h of [-10,10]){
   box(x+h-4,y-6,8,8,'#070e17');box(x+h-3,y-5,6,6,'#5c6373');box(x+h-2,y-4,4,4,'#23283b');box(x+h-1,y-3,2,2,'#95aabc');
  }
  if(n>=0)gem(x,y-15,n,.32);
  poly([[x-19,y-21],[x+20,y-21],[x+15,y-6],[x-14,y-6]],'#070e17');
  poly([[x-16,y-20],[x+17,y-20],[x+13,y-8],[x-12,y-8]],c);
  box(x-19,y-21,38,2,'#abb6be');box(x-15,y-19,30,2,'#273146');
  box(x-12,y-11,26,3,'#141f36ac');
  for(let u of [-10,10])box(x+u,y-15,2,2,'#f5ffff');
  box(x-4,y-17,8,7,'#1d2633');box(x-2,y-16,4,4,c)
 }
 const droplets=Array.from({length:45},()=>[rand()*W,rand()*190,rand()*1.3]);
 function draw(ts,a,b,human){
  const dt=min(.075,(ts-elapsed)*.001);elapsed=ts;const t=ts*.001;
  const markB=!!(b%2);if(!lamps.length||markB!==isB)stage(markB);
  g.drawImage(layer,0,0);
  for(let [x,y] of lamps){halo(x,y,31+3*sin(t*4.33+x),'#ff8024ae');box(x-1,y-1,3,3,'#fff4bd')}
  for(let j=0;j<26;j++){
   let x=219+j*1.42-15,h=51-(abs(j-12)*.72)+6*sin(j*.3),y=h+((t*41+11*j)%(132-h));
   box(x,h,1.5,132-h,isB?'#ffcf8150':'#70eee436');box(x,y,1,3+j%10,isB?'#ffd89994':'#8ffff271')
  }
  halo(222,132,42,isB?'#ffae5099':'#15dcc788');
  for(let j=0;j<18;j++)box(199+((j*31+t*10)%46),133+j%6,j%5+1,1,isB?'#ffe094':'#6bf1e2')
  for(let [x,y,k]of droplets)box((x+7*sin(k*8+t*.52)+W)%W,42+(y+150-t*(3+k*3)%150)%150,k+.4,k+.4,k>.57?'#ffd99294':'#a1fefbc6');
  for(let i=0;i<4;i++){
   const x=routeX(i);shakes[i]=max(0,shakes[i]-dt*3);
   let q=shakes[i];const size=a?.[i]?.x??0;
   gem(x+R(q*2*sin(t*42)),166+q*4,i,1+size*.084);
   const shine=sin(t*2+i*2);
   if(shine>.38){let x0=x+3+R(11*cos(i+1)),y0=137-4*i,w=R(shine*3);box(x0-w,y0,w*2+1,1,'#ffffef');box(x0,y0-w,1,w*2+1,'#ffffff')}
  }
  g.drawImage(front,0,0);
  for(let i=0;i<3;i++)halo((i+1)*112,169,13,'#ffae5466');
  for(let i=0;i<2;i++)cars[i]+=(target[i]-cars[i])*(1-Math.exp(-dt*11));
  if(!human){
    let close=abs(cars[0]-cars[1])<34;
    cart(cars[0]-(close?17:0),'#80acff',prev[0],true);
    cart(cars[1]+(close?17:0),'#43dbaa',prev[1],false)
  }else cart(cars[0],'#ffce65',prev[0],false);
  burst=burst.filter(q=>q.a>0);
  for(let q of burst){q.y+=dt*q.v;q.x+=dt*q.u;q.v+=dt*255;q.a-=dt;box(q.x,q.y,q.a>.25?3:2,2,q.c)}
 }
 let prev=[-1,-1];
 function hit(j,k,active){
  prev=[j,k];target=[routeX(j),routeX(k??j)];
  if(active)for(let i of new Set([j,k])){
    if(i==null||i<0)continue;shakes[i]=1;for(let d=0;d<10;d++)burst.push({x:routeX(i),y:142,u:between(-72,72),v:between(-93,-14),a:.3+rand()*.4,c:pick(colors[i].slice(2))})
  }
 }
 return {draw,hit,reset(){target=[141,305];prev=[-1,-1];burst=[];shakes.fill(0)}}
}

