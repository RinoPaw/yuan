// Original procedural pixel art. Landscape and effects have separate random streams from the crews.
const map=document.getElementById('ocean'),cw=600,ch=342;
const makeLayer=()=>{let c=document.createElement('canvas');c.width=cw;c.height=ch;return c};
const land=makeLayer(),sky=makeLayer();
let brush=map.getContext('2d'),R,biome=-1,shore;
const pix=(x,y,w,h,c)=>{brush.fillStyle=c;brush.fillRect(round(x),round(y),round(w),round(h))};
function ellipse(x,y,w,h,c){
 for(let i=-floor(h);i<=h;i++){let a=round(w*sqrt(1-i*i/(h*h)));pix(x-a,y+i,2*a+1,1,c)}
}
function line(x,y,u,v,c,b=1){
 const n=max(1,ceil(max(abs(x-u),abs(y-v))));
 for(let i=0;i<=n;i++)pix(x+(u-x)*i/n,y+(v-y)*i/n,b,b,c)
}
const pools=[{x:92,y:188,w:67,h:24},{x:300,y:129,w:69,h:21},{x:508,y:188,w:67,h:24}];
const seaColors=[
 ['#68c8ea','#f6f6bb','#4dbac9','#127c9b','#145d7a','#5dacca','#6ec5c2','#9fcdda','#79d5bb','#6da852','#b4da68','#e1ed93','#36735d'],
 ['#dc8785','#ffdd95','#ddaba1','#726b98','#414f78','#a07d91','#e8af91','#edbd9b','#d4aac2','#be7134','#e9953c','#ffcf69','#814448'],
 ['#112448','#429da1','#358497','#17446a','#122d50','#25617d','#438daa','#539ca6','#4ab9b9','#6a9da3','#b1dcdb','#ebf8e2','#375377']
];
function cloud(x,y,s,b){
 for(const [a,d,w,h] of [[-21,2,17,5],[-10,-2,16,10],[2,-6,15,14],[15,-1,15,9],[25,2,14,5],[38,4,12,3]]){
  ellipse(x+a*s,y+d*s,w*s,h*s,b?'#dbeff553':'#ffe4c5');
  ellipse(x+(a+1)*s,y+(d-3)*s,(w-1)*s,(h-1)*s,b?'#adcfe141':'#fff8d8')
 }
 pix(x-48*s,y+5*s,105*s,3*s,b?'#e0ffff35':'#ffe1bc')
}
function paintSea(b){
 const C=seaColors[b];R=rng(2297+b);brush=sky.getContext('2d');brush.clearRect(0,0,cw,ch);
 function gradient(y,h,colors){
  let g=brush.createLinearGradient(0,y,0,y+h);colors.forEach((c,k)=>g.addColorStop(k/(colors.length-1),c));pix(0,y,cw,h,g)
 }
 gradient(0,78,[C[0],C[1]]);
 if(b===2){
  for(let j=0;j<130;j++)pix(R()*600,R()*68,1,1,'#fff3d9');
  for(let x=100;x<600;x++)for(let y=0;y<18;y++)pix(x,18+14*sin(x/54)+6*cos(x/21)-y,1,1,'rgba(74,255,179,'+(.32-y*.017)+')')
 }
 const sunX=b===1?399:188,sy=b===1?43:33;
 ellipse(sunX,sy,30,30,'#fffac22b');ellipse(sunX,sy,23,23,'#fffddf44');ellipse(sunX,sy,17,17,b===2?'#eefeff':'#fff6ab');
 if(b===2)ellipse(sunX-6,sy-4,14,14,'#244968');
 for(let i=0;i<8;i++)cloud(20+79*i+R()*12,17+R()*33,.4+R()*.66,b===2);
 for(let j=0;j<3;j++){
  for(let x=0;x<cw;x++){
   const a=abs(x-300)/300;
   let y=57+j*6-(.38+a*.8)*(15+10*cos(x/33+j*2)+7*sin(x*.095+j)+2.4*sin(x*.43)+R()*2);
   let c=C[7-j];pix(x,y,1,80-y,c);
   if(j===0&&sin(x/28)>.45)pix(x,y,1,R()*3,'#fff7ce99');
   if(j===2&&a>.45&&R()<.22){let h=floor(R()*8);for(let z=0;z<h;z++)pix(x-z/5,y-h+z,z/3+1,2,c)}
  }
 }
 gradient(73,270,[C[2],C[3],C[4]]);
 for(let i=0;i<2300;i++){
  let x=R()*600,y=73+R()*270;
  const sh=abs(x-sunX)<10+(y-73)*.29&&R()<.64;
  pix(x,y,1+R()*(y/36+3),R()<.1?2:1,sh?'#ffeda778':R()>.48?'#cefdec26':'#08365c1e')
 }
 for(let j=0;j<7;j++){
  let x=(j%2?595:5)+R()*36-18,y=95+j*37;
  ellipse(x,y,25,6,'#b7ecd8');ellipse(x,y,20,5,'#253a55');ellipse(x,y-4,17,6,C[12]);
  for(let k=0;k<4;k++)pine(x+R()*17-9,y-4,8+R()*19,C)
 }
 brush=land.getContext('2d');brush.clearRect(0,0,cw,ch);
 for(let j=0;j<3;j++){
  let {x,y,w,h}=pools[j];island(x,y,w,h,C,j);
  for(let k=0;k<14;k++){
   const dx=R()*100-50;
   if(abs(dx)>12)pine(x+dx,y-7+R()*10,19+R()*27-abs(dx)*.22,C)
  }
  for(let side of [-1,1])for(let m=0;m<4;m++){
   let X=x+side*(21+R()*29),Y=y+1+R()*7;
   if(m%2)stone(X,Y,4+R()*4);else bush(X,Y,4+R()*6,C)
  }
  for(let m=0;m<9;m++)pix(x-22+R()*44,y+R()*11,2,2,m%3===0?'#fff7c1':'#fde477');
  stone(x-5,y+5,9);stone(x+6,y+4,8);
  wharf(x-6,y+12,13,18);flag(x+29,y+6,21,['#ffe499','#ffe499','#ffe499'][j])
 }
 island(298,339,144,44,C,3);
 for(let j=0;j<28;j++){
  let x=168+R()*257;if(abs(x-300)<47||abs(x-221)<20)continue;
  pine(x,339-(1-abs(x-300)/145)*21,24+R()*36,C)
 }
 wharf(285,275,30,51);
 for(let k=0;k<12;k++)ellipse(297+R()*20,321+R()*22,6,2,'#debd85');
 tower(235,333,b);
 for(const xx of [47,553]){
  for(let j=0;j<3;j++)ellipse(xx,299,25-3*j,8-j*2,['#97f9de','#327c7f','#766254'][j]);
  for(let k=0;k<8;k++)stone(xx+R()*37-18,301+R()*3,3+R()*4);
  brush.save();brush.translate(xx,297);brush.scale(.58,.58);tower(0,0,b);brush.restore()
 }
 house(367,334,b);
 for(let x of [177,182,203,263,279,332,393,411])bush(x,339,7+R()*10,C);
 for(let x of [282,317]){pix(x,283,3,19,'#473038');pix(x-1,281,5,7,'#533631');pix(x,282,3,4,'#ffe077')}
}
function island(x,y,w,h,C,j){
 const edge=(dx)=>sqrt(max(0,1-(dx/w)**2))*h;
 for(let k=0;k<4;k++){
  ellipse(x,y+9,w+24-k*6,h+18-k*4,['#61fff321','#6ff7cf49','#6effcf69','#baffd992'][k])
 }
 ellipse(x,y+9,w+4,h+4,'#fffbd8');
 for(let dx=-w;dx<=w;dx++){
  const a=edge(dx),z=1.4*sin(dx*.26)+R()*1.3+1.4*sin(dx*.51);
  const top=y-a+z,bot=y+a*.88+z;
  pix(x+dx,top,1,bot-top+13,'#5b5060');
  pix(x+dx,top,1,bot-top+11,'#cd9060');pix(x+dx,top,1,bot-top+9,'#efc47c');
  if(dx%6===0)pix(x+dx,bot+10,2,3,'#6c554a');
  pix(x+dx,top,1,bot-top+6,'#ffe2a4');
  pix(x+dx,top,1,bot-top+3,C[12]);pix(x+dx,top,1,bot-top,C[9]);pix(x+dx,top,1,max(1,bot-top-3),C[10]);
  if(dx%11===0)pix(x+dx,bot-3,2,5,C[9]);
 }
 for(let q=0;q<230;q++){
  const dx=R()*2*w-w,dy=(R()*1.4-.8)*edge(dx);
  pix(x+dx,y+dy,1+R()*3,1,R()<.5?C[9]:C[11])
 }
 for(let q=0;q<7;q++){let X=x+(R()>.5?1:-1)*(w+R()*13),Y=y+5+R()*11;ellipse(X,Y+1,7,2,'#beffe5');stone(X,Y,3+R()*3)}
}
function stone(x,y,r){
 ellipse(x,y,r,r*.48,'#34435b');ellipse(x,y-r*.42,r*.82,r*.68,'#637487');ellipse(x-1,y-r*.66,r*.72,r*.46,'#99a19a');pix(x-r/2,y-r,4,1,'#e5d8b4')
}
function bush(x,y,r,C){
 ellipse(x,y,r,r*.55,C[12]);ellipse(x-1,y-3,r*.86,r*.68,C[9]);ellipse(x-2,y-5,r*.58,r*.44,C[10]);
 for(let k=0;k<9;k++)pix(x+R()*r-r*.66,y-R()*r,2,1,k%3?C[11]:'#ffb549')
}
function pine(x,y,h,C){
 const p=biome===2?['#223959','#356685','#6ca6ae','#b2e2e6','#edffff']:biome===1?['#573845','#934742','#d35c3c','#f09a3f','#ffe07a']:['#0c4546','#146256','#268461','#6db656','#bad960'];
 ellipse(x+1,y,h*.28,h*.076,'#183e4755');pix(x-1,y-h*.4,3,h*.4,'#603b36');
 for(let i=0;i<4;i++){
  let w=h*(.29-i*.046);
  for(let dx=-floor(w);dx<=w;dx++){
   let a=abs(dx)/w,Y=y-h*(.14+i*.18)-a*h*.05,ht=(1-a*.87)*h*.39;
   pix(x+dx,Y-ht,1,ht+R()*2,p[0]);pix(x+dx,Y-ht,1,max(1,ht-2),p[dx>0?1:2]);
   pix(x+dx,Y-ht-1,1,max(1,ht*(.12+R()*.43)),p[dx>0?2:3]);
   if(R()<.48)pix(x+dx,Y-ht-1,1,1+R()*2,p[4])
  }
 }
}
function wharf(x,y,w,h){
 pix(x-1,y+2,w+3,h,'#433340');
 for(let i=0;i<h;i+=4){pix(x,y+i,w,3,'#aa6847');pix(x,y+i,w,1,'#edbd78');pix(x+3+R()*3,y+i+1,w*.37,1,'#cc9462')}
 for(let i of [0,w-2])for(let j of [0,h-3]){pix(x+i-1,y+j-3,4,8,'#5e4135');pix(x+i-1,y+j-4,4,2,'#ffcf86')}
}
function flag(x,y,h,c){
 pix(x,y-h,2,h,'#614832');pix(x,y-h-1,2,2,'#ffec83');
 for(let i=0;i<8;i++)pix(x+2,y-h+1+i,14-abs(4-i)*2,1,c)
}
function house(x,y,b){
 ellipse(x,y,32,6,'#36473588');pix(x-18,y-22,37,23,'#64383a');
 for(let k=0;k<5;k++)pix(x-16,y-20+4*k,33,3,'#ce8956');
 pix(x-5,y-13,9,14,'#4f3533');
 for(let dx of [-14,7]){pix(x+dx,y-13,7,8,'#694338');pix(x+dx+1,y-12,5,6,'#ffdc74');pix(x+dx+3,y-12,1,6,'#915133')}
 pix(x+9,y-38,6,18,'#67515a');
 for(let j=0;j<20;j++){pix(x-j-4,y-39+j,2*j+9,4,'#553041');pix(x-j-3,y-40+j,2*j+6,3,b===2?'#5c819d':'#bd4f32');pix(x-j-3,y-40+j,j+3,2,b===2?'#a9dfeb':'#ec7440')}
}
function tower(x,y,b){
 ellipse(x,y,28,6,'#473c4777');pix(x-18,y-4,36,6,'#4b4450');
 for(let j=0;j<50;j++){
  let w=9+floor(j/8),red=floor((j+6)/14)%2===1;
  pix(x-w-1,y-53+j,2*w+3,1,'#563641');pix(x-w,y-53+j,2*w,1,red?'#cd4937':'#ebd9bb');pix(x-w,y-53+j,w,1,red?'#ff7951':'#fff6de');pix(x+w-5,y-53+j,5,1,red?'#9a3e3b':'#a2afa9')
 }
 pix(x-5,y-16,10,13,'#4a3741');pix(x-3,y-14,5,11,'#98543b');
 for(let j of [23,40]){pix(x-4,y-j,5,7,'#443547');pix(x-3,y-j+1,3,5,'#ffde76')}
 pix(x-16,y-57,32,5,'#373141');pix(x-15,y-56,29,2,'#826359');
 pix(x-10,y-73,20,16,'#3c4052');pix(x-8,y-71,16,12,'#ffd476');pix(x-8,y-71,16,12,'#647681');pix(x-7,y-70,8,9,'#93b7c2');
 for(let j of [-4,4])pix(x+j,y-72,1,15,'#563d47');
 pix(x-15,y-62,31,1,'#453945');for(let j=-15;j<=15;j+=5)pix(x+j,y-62,1,6,'#453945');
 for(let i=0;i<=12;i++){pix(x-i-2,y-86+i,5+2*i,3,'#503443');pix(x-i-1,y-86+i,i+2,2,'#ff8251');pix(x+1,y-86+i,i,2,'#bd4231')}
 flag(x,y-86,14,'#ff7549')
}
function jewel(x,y,r,c){
 let p=c>0?['#652847','#c54160','#ff6c69','#ffad83','#fff8cd']:['#202f6d','#3e51ac','#4888ed','#82edff','#fbffff'];
 for(let j=-r;j<=r;j++){
  const w=ceil(r*.61*(1-abs(j)/r));
  pix(x-w-1,y+j,w*2+3,2,p[0]);pix(x-w,y+j,w*2+1,1,j<0?p[2]:p[1]);pix(x-w,y+j,w,1,j<0?p[3]:p[2]);
  if(j<0)pix(x-w,y+j,1,1,p[4])
 }
 pix(x-2,y-r*.42,2,r*.38,p[4])
}
function sprite(x,y,s=1){
 brush.save();brush.translate(round(x),round(y));brush.scale(s,s);
 const p=['    gg     gg    ','    Ggg   ggG    ','     GGgggGG     ','        G        ','    KKKKKKKKK    ','  KKwwwwwwwwwKK  ',' KwWWwwwwwwwwwWK ',' KwWKKKKKKKKKWWK ','KwwKDDDDDDDDDKWwk','KwwKDDMDDDMDDKWwK','KwWKDDMDDDMDDKWwK',' KWWKKKKKKKKKWWK ','  KWWwwwwwwwWWK  ','   KRROOOOORRK   ','  KWWwwGGGwwWWK  ','  KKWwwwwwwwWKK  ','     KKK KKK     '];
 const col={K:'#162c41',k:'#162c41',G:'#358141',g:'#b8ef58',w:'#fffef1',W:'#b9ded4',D:'#20364a',M:'#75ffde',R:'#c24226',O:'#ffad35'};
 p.forEach((r,j)=>[...r].forEach((a,i)=>{if(col[a])pix(i-8,j-17,1,1,col[a])}));brush.restore()
}
function boat(x,y,dir,power){
 brush.save();brush.translate(round(x),round(y));brush.scale(dir,1);
 ellipse(0,2,18,3,'#12385a80');pix(-21,2,38,1,'#bfffe6');
 for(let j=0;j<7;j++){pix(-17+j,-6+j,36-2*j,2,'#382d3e');pix(-16+j,-6+j,33-j*2,1,j<2?'#ffd277':'#c46c32')}
 pix(-10,-28,2,22,'#573e3e');for(let j=0;j<16;j++)pix(-11-j*.7,-26+j,1+j*.7,1,j%6<3?'#fff8d3':'#f67745');
 sprite(2,-6,1.2);if(power)jewel(13,-11,5,power);brush.restore()
}
function render(s,t,f,go,crew,filled){
 const b=s.region;if(biome!==b){biome=b;paintSea(b)}
 brush=map.getContext('2d');brush.imageSmoothingEnabled=false;brush.drawImage(sky,0,0);
 R=rng(206);const drift=s.tide*t*.004;
 for(let i=0;i<320;i++){
  const x=(R()*600+(i%4+1)*drift+6e6)%600,y=76+R()*267;
  if(sin(t/515+i*3.4)>.22)pix(x,y,1+R()*6,1,'#edffff88');
  if(i%26===0){let h=(cos(t/320+i)+1)*1.7;pix(x-h,y,h*2,1,'#fffad8');pix(x,y-h,1,h*2,'#fffad8')}
 }
 for(let i=0;i<4;i++){
  let x=(t/97+46+i*24)%654-27,y=31+sin(i*31+t/1800)*7+i*3;
  for(let a of [-1,1])line(x,y,x+5*a,y+sin(t/204+i)*3-1,'#335265')
 }
 for(let i=0;i<3;i++){
  const {x,y}=pools[i];
  for(let j=0;j<24;j++){
   const a=(j+((t/700)%1))/24;
   ellipse(300+(x-300)*a,275+(y+29-275)*a,go===i?1.6:1,1,go===i?'#ffeb96':'#eaeed09c')
  }
 }
 brush.drawImage(land,0,0);
 for(let i=0;i<3;i++){
  let {x,y}=pools[i],c=s.choices[i].raw;
  if(i===go){ellipse(x,y-8,21,22,'#fff89b44');ellipse(x,y-8,16,17,'#fffcca66')}
  for(let k=0;k<c[2]+2;k++)jewel(x+(k===0?0:k===1?-11:11),y-(k===0?9:4)+sin(t/395+i),k===0?13:8,c[1]);
  if(sin(i+t*.003)>.12){pix(x+5,y-20,7,1,'#fffdda');pix(x+8,y-23,1,7,'#fffdda')}
 }
 let z=(cos(t/2410)+1)*.5;
 if(filled>0){
  brush.fillStyle=biome===2?'#fff6ae4f':'#fffbca42';brush.beginPath();brush.moveTo(235,268);brush.lineTo(60+500*z,100);brush.lineTo(127+500*z,106);brush.fill();
  for(const [x,y,r] of [[235,268,8],[47,259,5],[553,259,5]].slice(0,filled)){
   ellipse(x,y,2.6*r,2.6*r,'#ffeb742f');ellipse(x,y,1.55*r,1.55*r,'#ffdf7061');ellipse(x,y,r,r,'#ffdc73');ellipse(x,y,r*.6,r*.65,'#fffccb')
  }
 }
 for(let i=0;i<3;i++){let x=349+i*8+sin(t/1130)*5;ellipse(x,295-(t/99+14*i)%24,3+i,2+i,'#ffeed054')}
 let time=clamp((f-.045)/.83),d=sin(Math.PI*time)**2;
 const q=pools[go<0?1:go],X=300+(q.x-300)*d,Y=274+(q.y+32-274)*d;
 if(go>=0&&d>.04){
  for(let j=0;j<8;j++){const w=(j/8),dx=(q.x-300)*.14*w*(time>.5?1:-1);
   pix(X+dx-10*w,Y+(time>.5?-1:1)*w*14,5,1,'#c2ffee');pix(X+dx+9*w,Y+(time>.5?-1:1)*w*14,4,1,'#c2ffee')}
 }
 boat(X,Y+sin(t/227)*1.25,(q.x-300)*(time>.5?-1:1)<0?-1:1,time>.48&&go>=0?s.choices[go].raw[1]:0);
 if(crew>=0&&f>.87){brush.fillStyle='#fcf7d3';brush.font='bold 11px sans-serif';brush.textAlign='center';brush.fillText(crew,300,236)}
}
