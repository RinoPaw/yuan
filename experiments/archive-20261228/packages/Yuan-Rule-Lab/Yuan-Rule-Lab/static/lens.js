'use strict';
const Optics=(()=>{
 const PI=Math.PI,TAU=PI*2,{cos,sin}=Math;
 const rng=n=>()=>{n=(Math.imul(1664525,n)+1013904223)>>>0;return n/4294967296};
 function layer(w,h){const c=document.createElement('canvas');c.width=w;c.height=h;return c}
 const pix=(c,x,y,r,ink)=>{c.fillStyle=ink;c.beginPath();c.arc(x,y,r,0,TAU);c.fill()};
 function glow(c,x,y,r,ink,mid=0){
  let g=c.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,ink);if(mid)g.addColorStop(mid,ink);g.addColorStop(1,'transparent');c.fillStyle=g;c.fillRect(x-r,y-r,r*2,r*2)
 }
 const colors={p:[129,178,255],a:[98,244,208],b:[255,176,84],o:[127,187,201]};
 const stamps=new Map();
 function cell(key,r,small){
  const index=key+'_'+(r%173)+'_'+small;
  if(stamps.has(index))return stamps.get(index);
  const n=small?160:540,s=layer(n,n),c=s.getContext('2d'),rand=rng(r*2389+237);
  c.translate(n/2,n/2);c.scale(n/250,n/250);
  const tone=a=>'rgba('+colors[key].join(',')+','+a+')',soft=key==='o',k=rand()*TAU;
  const edge=u=>82+6*sin(3*u+k)+5*sin(2*u-k*.6)+3*cos(5*u+k)+1.6*sin(9*u+2*k)+.7*cos(21*u);
  const xy=(u,f=1)=>[edge(u)*cos(u)*f,edge(u)*sin(u)*f*.92];
  function trace(f=1,noise=0){
    c.beginPath();for(let j=0;j<=150;j++){
      const p=xy(TAU*j/150,f+noise*(rand()-.5));if(!j)c.moveTo(...p);else c.lineTo(...p)
    }c.closePath()
  }
  glow(c,0,0,122,tone(.26),.54);
  for(let j=0;j<(small?60:225);j++){
   const a=rand()*TAU,p=xy(a,1),l=rand()**4*.28+.035,q=xy(a+l*.2,l+1);
   c.beginPath();c.moveTo(...p);c.quadraticCurveTo(...xy(a+.02,1+l*.65),...q);c.lineWidth=rand()*1.25+.28;c.strokeStyle=tone(rand()*.44+.07);c.stroke();
   if(rand()<.15)pix(c,...q,rand()*1.25+.3,tone(.49))
  }
  trace();const g=c.createRadialGradient(-11,-5,2,0,0,90);
  g.addColorStop(0,'#021619');g.addColorStop(.52,tone(.25));g.addColorStop(.82,tone(.45));g.addColorStop(.96,tone(.74));g.addColorStop(1,'#07323a');
  c.fillStyle=g;c.fill();
  c.save();c.clip();
  for(let j=0;j<30;j++){
   const p=xy(rand()*TAU,rand());glow(c,...p,rand()*26+4,rand()<.42?'#021b2290':tone(rand()*.38));
  }
  c.globalCompositeOperation='lighter';
  for(let j=0;j<(small?30:155);j++){
   const a=rand()*TAU,u=rand()*TAU;
   c.beginPath();c.moveTo(...xy(a,rand()*.22+.73));c.quadraticCurveTo(...xy(a-.42,.58),...xy(u,.62));c.strokeStyle=tone(.04+rand()*.095);c.lineWidth=rand()*.8+.28;c.stroke();
  }
  for(let j=0;j<(small?200:1550);j++){
   const p=xy(rand()*TAU,Math.sqrt(rand()));pix(c,...p,rand()**3*1.32+.2,tone(rand()*.54));
  }
  function organ(x,y,r,core=false){
   glow(c,x,y,r*1.65,tone(.4));c.globalCompositeOperation='source-over';
   const m=c.createRadialGradient(x-2,y-3,0,x,y,r);
   m.addColorStop(0,tone(.68));m.addColorStop(.31,tone(.33));m.addColorStop(.68,'rgba(3,31,35,.74)');m.addColorStop(1,tone(.85));pix(c,x,y,r,m);
   c.lineWidth=.85;c.strokeStyle=tone(.82);c.stroke();c.globalCompositeOperation='lighter';
   if(core)for(let j=0;j<160;j++){
    let t=rand()*TAU,h=Math.sqrt(rand())*r;pix(c,x+cos(t)*h,y+sin(t)*h,rand()*1.7+.25,tone(rand()*.56))
   }
   glow(c,x-r*.2,y-r*.28,r*.5,tone(.8));pix(c,x-r*.27,y-r*.32,r*.17,'#fff9e7')
  }
  for(let j=0;j<15;j++){const p=xy(rand()*TAU,.45+rand()*.43);organ(...p,1.2+5*rand()**2)}
  for(let j=0;j<8;j++){
   const d=C0.read(r,j),a=j*TAU/8+k,p=xy(a,.56+d*.021);
   const q=xy(k+d*TAU/8,.63);
   c.beginPath();c.moveTo(...p);c.quadraticCurveTo(0,0,...q);c.lineWidth=1.12;c.strokeStyle=tone(.52);c.stroke();
   organ(...p,3.7+d*.46)
  }
  organ(-10,2,23,true);organ(17,-14,9,true);
  c.restore();c.globalCompositeOperation='lighter';
  for(let j=0;j<8;j++){trace(.86+j*.02,.035);c.strokeStyle=tone(j===7?.54:.17);c.lineWidth=j===7?1.5:.92;c.stroke()}
  for(let j=0;j<18;j++){const p=xy(rand()*TAU,.98);glow(c,...p,rand()*12+2,tone(rand()*.55))}
  if(stamps.size>=104)stamps.delete(stamps.keys().next().value);stamps.set(index,s);return s
 }
 function water(w,h,scale){
  const s=layer(Math.round(w*scale),Math.round(h*scale)),c=s.getContext('2d');c.scale(scale,scale);
  const rand=rng(758313);
  c.fillStyle='#031317';c.fillRect(0,0,w,h);
  glow(c,w*.41,h*.38,Math.max(w*.75,h*.88),'#185052');
  glow(c,w*.75,h*.76,h*.7,'#07354191');glow(c,w*.22,0,h*.8,'#2863594a');
  for(let j=0;j<180;j++){
   const x=w*rand(),y=h*rand(),r=rand()*h*.28;
   glow(c,x,y,r,rand()<.6?'#020b1228':'#4fc4b00d')
  }
  for(let j=0;j<1400;j++){
   let x=w*rand(),y=h*rand(),r=rand()**6*1.8+.28;
   pix(c,x,y,r,'rgba(169,230,207,'+(.02+rand()*.17)+')');
   if(j%8===0)glow(c,x,y,r*4,'#9ae7e128')
  }
  for(let j=0;j<27;j++){
    let x=w*rand(),y=h*rand(),r=rand()**3*28+4;
    c.lineWidth=rand()*2+.4;pix(c,x,y,r,'#0b192216');c.strokeStyle='#b6e9e411';c.stroke()
  }
  const noise=layer(144,144),cx=noise.getContext('2d'),arr=cx.createImageData(144,144);
  for(let p=0;p<arr.data.length;p+=4){const v=rand()<.45?0:205;arr.data[p]=v;arr.data[p+1]=v;arr.data[p+2]=v;arr.data[p+3]=rand()*13}
  cx.putImageData(arr,0,0);c.fillStyle=c.createPattern(noise,'repeat');c.fillRect(0,0,w,h);return s
 }
 function marker(c,p,ink,alpha=1){
  c.save();c.globalAlpha=alpha;c.strokeStyle=ink;c.lineWidth=1.35;
  for(let m=0;m<4;m++){
    c.beginPath();c.arc(p.x,p.y,p.rad*1.09,m*PI/2+.28,m*PI/2+1.29);c.stroke()
  }c.restore()
 }
 function path(c,a,b,t){
  const angle=Math.atan2(b.y-a.y,b.x-a.x),u=cos(angle),v=sin(angle);
  let x=a.x+a.rad*.69*u,y=a.y+a.rad*.69*v,x2=b.x-b.rad*.74*u,y2=b.y-b.rad*.74*v;
  const pull=Math.min(a.rad,b.rad)*.14,mx=(x+x2)/2+pull*v,my=(y+y2)/2-pull*u;
  c.save();c.strokeStyle='#d0f7d485';c.lineWidth=1.8;c.beginPath();c.moveTo(x,y);c.quadraticCurveTo(mx,my,x2,y2);c.stroke();
  for(let k=0;k<2;k++){
   let q=(t*.00057+k*.5)%1,z=1-q,X=z*z*x+2*z*q*mx+q*q*x2,Y=z*z*y+2*z*q*my+q*q*y2;
   glow(c,X,Y,9,'#f9ffdccc');pix(c,X,Y,2,'#fffdeb')
  }
  c.fillStyle='#f0f9da';c.translate(x2,y2);c.rotate(angle);c.beginPath();c.moveTo(2,0);c.lineTo(-5,-4);c.lineTo(-5,4);c.fill();c.restore()
 }
 function callout(c,p,ink,label,w,h){
  const mobile=w<500,dir=p.x>w*.5?1:-1,sz=mobile?13:16;
  let r=p.rad,dx=dir*(r*1.3+(mobile?9:20)),dy=p.y>h*.56?r*.32:-r*.33;
  const x=Math.max(29,Math.min(w-29,p.x+dx+dir*21)),y=Math.max(58,Math.min(h-54,p.y+dy));
  const q=p.x+dir*r*.8;
  c.save();c.lineWidth=1;c.strokeStyle=ink;c.beginPath();c.moveTo(q,p.y+dy);c.lineTo(x-dir*18,y);c.stroke();pix(c,q,p.y+dy,2.2,ink);
  c.fillStyle='#031b20df';c.beginPath();c.roundRect(x-23,y-sz*.94,46,sz*1.88,5);c.fill();
  c.font='600 '+sz+'px "Noto Sans CJK SC","PingFang SC",sans-serif';c.fillStyle=ink;c.textBaseline='middle';c.textAlign='center';c.fillText(label,x,y);c.restore()
 }
 const clips=new Map();
 function show(canvas,model){
  let old=clips.get(canvas);
  clips.set(canvas,{...old,model,time:performance.now(),hits:[]});
  paint(canvas,performance.now())
 }
 function paint(canvas,now){
  const rec=clips.get(canvas);if(!rec||!canvas.clientWidth)return;
  const {model}=rec,{type,slots,marks=[],arrows=[],focus,cut}=model;
  const isMain=type==='scope',isDish=type==='dish',pair=type==='pair';
  const w=canvas.clientWidth,h=canvas.clientHeight;
  const scale=Math.min(4,Math.max(1.4,window.devicePixelRatio||1),Math.sqrt(4200000/(w*h)));
  if(canvas.width!==Math.round(w*scale)||canvas.height!==Math.round(h*scale)||!rec.bg){
   canvas.width=Math.round(w*scale);canvas.height=Math.round(h*scale);rec.bg=water(w,h,scale)
  }
  const c=canvas.getContext('2d');c.setTransform(scale,0,0,scale,0,0);c.imageSmoothingEnabled=true;c.imageSmoothingQuality='high';
  c.drawImage(rec.bg,0,0,w,h);
  const staticMode=matchMedia('(prefers-reduced-motion: reduce)').matches;
  const t=staticMode?785:now,dt=staticMode?1:Math.min(1,(now-rec.time)/650);
  const unit=model.line?Math.min(w/3.38,h/2.34):isMain?Math.min(w/3.35,h/2.92):isDish?Math.min((h-73)/8,(w-20)/8):Math.min((w-8)/5,(h-44)/5);
  const rand=rng(445566);
  for(let j=0;j<(isMain?104:48);j++){
   const x=w*rand()+sin(t*.00042+j)*6,y=h*rand()+cos(t*.00023+j)*8;
   glow(c,x,y,rand()*4+1.5,'#8ad2d74d');pix(c,x,y,.45+rand()*1.1,'#b3edda80')
  }
  const points=[],look={};
  for(let j=0;j<slots.length;j++){
   const q=slots[j],key=marks.find(e=>e.id===q.id&&e.id),main=isMain&&key;
   const R=rng(q.i*728577+83);
   let x,y,rad,ink=key?.key||'o',theta=(q.r%73)*TAU/73;
   if(isMain){
    const vx=j%7-3-model.ox,vy=Math.floor(j/7)-3-model.oy;
    x=w/2+unit*(vx*.889+vy*.458);y=h*.506+unit*(vy*.889-vx*.458);
    if(model.line){
     let along=vx*model.ux+vy*model.uy,across=vx*model.uy-vy*model.ux;
     x=w/2+unit*(.98*along+.18*across);y=h*.5+unit*(across*.98-.18*along)
    }
    if(!main){x+=unit*(R()-.5)*.3;y+=unit*(R()-.5)*.3}
    rad=unit*(main?(model.line?.421:.44):.17+.17*R());
   }else{
    const n=isDish?8:5;x=w/2+(j%n-(n-1)*.5)*unit;
    y=h/2+(isDish?4:12)+(Math.floor(j/n)-(n-1)*.5)*unit;
    rad=unit*(isDish?.49:.48);
    if(isDish)ink=C0.base.includes(q.r)?'a':'b'
   }
   if(x< -rad*1.5||x>w+rad*1.5||y< -rad*1.5||y>h+rad*1.5)continue;
   const p={q,x,y,rad,theta,ink,key,main};points.push(p);look[q.id]=p;
   if(!isMain){
    if(isDish){pix(c,x,y,1.1,'#6096896b')}
    else{c.strokeStyle='#86dcd116';c.lineWidth=.8;c.strokeRect(x-unit/2,y-unit/2,unit,unit)}
   }
   if(!q.id)continue;
   if(main)glow(c,x,y,rad*1.65,ink==='a'?'#41ebac2a':'#ff990f22')
  }
  for(let [a,b] of arrows)if(look[a]&&look[b])path(c,look[a],look[b],t);
  for(let p of points){
   const {x,y,rad,theta,ink,q,main,key}=p;
   if(!q.id)continue;
   let pulse=1+sin(t*.0016+q.i)*.018;
   if(main&&q.id===model.newId)pulse*=.58+.42*(1-(1-dt)**3);
   const r=rad*1.25*pulse;
   c.save();c.translate(x,y);c.rotate(theta+sin(t*.00059+q.id)*.08);
   c.globalAlpha=main||isDish||key?1:isMain?.42:.69;
   const s=cell(ink,q.r,!isMain||!main);c.drawImage(s,-r,-r,r*2,r*2);c.restore();
   if(focus===q.id||key?.ring)marker(c,p,'#ffedc2');
   if(main&&model.newId===q.id&&dt<1)marker(c,{...p,rad:rad*(.85+dt*.38)},'#d2ffe7',1-dt);
  }
  if(cut!==undefined){
    const p=points.find(a=>a.q.i===cut);
    if(p){c.save();c.strokeStyle='#e0e4dcbd';c.setLineDash([3,4]);c.lineWidth=1.35;c.beginPath();c.arc(p.x,p.y,unit*.48,0,TAU);c.stroke();c.restore()}
  }
  if(isMain){
   const grad=c.createLinearGradient(0,0,0,h);
   for(const [n,color] of [[0,'#031418c9'],[.24,'#03141800'],[.79,'#03141800'],[1,'#02161adc']])grad.addColorStop(n,color);
   c.fillStyle=grad;c.fillRect(0,0,w,h);
   if(model.line){
    for(let p of points)if(p.main){
     let size=w<500?13:16;const x=p.x,y=p.y+p.rad*1.13+size;
     c.save();c.font='600 '+size+'px "Noto Sans CJK SC","PingFang SC",sans-serif';c.textBaseline='middle';c.textAlign='center';
     let lw=c.measureText(p.key.label).width+20;
     c.fillStyle='#07131fee';c.beginPath();c.roundRect(x-lw/2,y-size,lw,2*size,5);c.fill();
     c.fillStyle=p.ink==='p'?'#aad0ff':p.ink==='a'?'#91fbd4':'#ffce83';c.fillText(p.key.label,x,y);c.restore()
    }
   }else for(let p of points)if(p.main)callout(c,p,p.ink==='a'?'#a3ffe3':'#ffd69b',p.key.label,w,h)
  }
  rec.hits=points.filter(p=>p.q.id)
 }
 function hit(node,e){
  const rect=node.getBoundingClientRect(),{hits}=clips.get(node);
  let best=Infinity,pick;
  for(let p of hits){
    let d=Math.hypot(e.clientX-rect.left-p.x,e.clientY-rect.top-p.y);
    if(d<Math.max(15,p.rad*1.13)&&d<best){best=d;pick=p.q}
  }return pick
 }
 let before=0;
 function frame(t){
  if(t-before>49&&!document.hidden&&!document.querySelector('dialog[open]')&&!matchMedia('(prefers-reduced-motion: reduce)').matches){
   for(const [canvas]of clips)if(canvas.clientWidth)paint(canvas,t);
   before=t
  }
  requestAnimationFrame(frame)
 }
 requestAnimationFrame(frame);
 const resize=new ResizeObserver(entries=>{for(const entry of entries)paint(entry.target,performance.now())});
 document.querySelectorAll('canvas').forEach(c=>resize.observe(c));
 return {show,hit}
})();
