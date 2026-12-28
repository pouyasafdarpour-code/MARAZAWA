const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)];
const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v));
const smooth=(a,b,t)=>{const p=clamp((t-a)/(b-a));return p*p*(3-2*p)};
const lerp=(a,b,p)=>a+(b-a)*p;
const rad=d=>d*Math.PI/180,deg=r=>r*180/Math.PI;
const rot=(p,a)=>[p[0]*Math.cos(a)-p[1]*Math.sin(a),p[0]*Math.sin(a)+p[1]*Math.cos(a)];
const add=(a,b)=>[a[0]+b[0],a[1]+b[1]];
const pop=p=>{p=clamp(p);return 1+2.2*(p-1)**3+1.2*(p-1)**2};
const set=(el,attr,val)=>el.setAttribute(attr,val);
function key(t,points){
 if(t<=points[0][0])return points[0].slice(1);
 for(let i=1;i<points.length;i++)if(t<=points[i][0]){const a=points[i-1],b=points[i],p=smooth(a[0],b[0],t);return a.slice(1).map((v,k)=>lerp(v,b[k+1],p));}
 return points.at(-1).slice(1);
}
const bodyKeys=[[0,155,395,.36,-6],[.14,155,410,.34,-10],[.47,205,565,.86,6],[.78,250,695,1.2,-4],[1.08,266,820,1.31,4],[1.4,260,790,1.35,0],[2.2,252,790,1.35,-1],[2.8,252,790,1.35,-4],[3.25,252,790,1.35,2],[5.3,260,790,1.35,-1],[6,260,790,1.35,1],[9.2,260,790,1.35,0],[10.3,258,790,1.35,-2],[12.5,258,790,1.35,1],[13.2,258,790,1.35,-1],[15.2,258,790,1.35,0]];
const rightKeys=[[0,190,360],[.18,190,380],[.55,310,575],[1.05,385,800],[1.45,420,800],[2.22,590,648],[2.4,633,584],[2.55,500,520],[2.8,430,500],[3.12,488,515],[3.7,480,572],[4.3,486,631],[5.1,485,720],[5.7,485,711],[6.3,478,664],[7.4,475,691],[8.6,467,811],[9.5,453,790],[10.3,421,660],[10.6,390,590]];
const leftKeys=[[0,125,375],[.2,125,390],[.55,135,585],[1.05,165,805],[1.45,180,831],[2.2,177,820],[2.8,172,740],[3.3,171,867],[5.6,176,871],[8.7,174,866],[10.3,170,865],[12.4,171,865],[13.3,172,837],[15.2,172,837]];
const trace=$('#iranTrace'),fill=$('#iranFill'),countryLen=trace.getTotalLength();
trace.style.strokeDasharray=countryLen;
const svgNS='http://www.w3.org/2000/svg';
function circles(parent,n){return Array.from({length:n},()=>{const c=document.createElementNS(svgNS,'circle');parent.appendChild(c);return c;});}
const held=circles($('#heldBulbs'),12),flights=circles($('#flights'),18),sparks=circles($('#sparks'),12);
const body=$('#char'),upper=$('#upper'),head=$('#head');
function leg(t,side){
 const sign=side==='L'?1:-1;
 let a,b;
 if(t<1.38){[a,b]=key(t,[[0,sign*42,sign*-85],[.2,sign*52,sign*-100],[.5,sign*21,sign*-52],[.83,sign*10,sign*-20],[1.06,sign*24,sign*-48],[1.36,sign*5,sign*-5]]);}
 else {const walk=smooth(1.4,1.7,t)*(1-smooth(2.1,2.35,t));const phase=(t-1.4)*7.5+(side==='L'?0:Math.PI);a=sign*5+Math.sin(phase)*12*walk;b=-sign*5+Math.max(0,Math.sin(phase))*(-sign*18)*walk;}
 return [a,b];
}
function legEnd(a,b){return 105*Math.cos(rad(a))+110*Math.cos(rad(a+b))+17;}
function pose(t){
 const [x,y0,s,angle]=key(t,bodyKeys);const l=leg(t,'L'),r=leg(t,'R');
 const groundY=1114-s*Math.max(legEnd(...l),legEnd(...r));
 const grounded=smooth(.99,1.13,t);const y=lerp(y0,groundY,grounded);
 return {x,y,s,angle,l,r};
}
function worldOf(p,state){return add([state.x,state.y],rot([p[0]*state.s,p[1]*state.s],rad(state.angle)));}
function solveArm(side,target,state,point,handAngle){
 const shoulder=side==='R'?[58,-154]:[-58,-154];
 const local=rot([(target[0]-state.x)/state.s,(target[1]-state.y)/state.s],-rad(state.angle));
 const dx=local[0]-shoulder[0],dy=local[1]-shoulder[1];
 const dist=Math.hypot(dx,dy);let L1=112,L2=110;
 const stretch=clamp(dist/(L1+L2-.2),1,1.12);L1*=stretch;L2*=stretch;
 const d=clamp(dist,Math.abs(L1-L2)+.1,L1+L2-.1);
 const theta2=(side==='R'?(window.__frameTime<2.4?1:-1):-1)*Math.acos(clamp((d*d-L1*L1-L2*L2)/(2*L1*L2),-1,1));
 const theta1=Math.atan2(dy,dx)-Math.atan2(L2*Math.sin(theta2),L1+L2*Math.cos(theta2));
 const a=deg(theta1)-90,b=deg(theta2);const endLocal=add(shoulder,[L1*Math.cos(theta1)+L2*Math.cos(theta1+theta2),L1*Math.sin(theta1)+L2*Math.sin(theta1+theta2)]);
 const arm=$('#arm'+side),fore=$('#fore'+side),hand=$('#hand'+side);
 set(arm,'transform',`translate(${shoulder[0]} ${shoulder[1]}) rotate(${a})`);
 // The sleeve and forearm scale with the bone, so their joints cannot separate.
 set($('#sleeve'+side),'transform',`scale(1 ${stretch})`);
 set(fore,'transform',`translate(0 ${L1}) rotate(${b})`);
 set($('#foreShape'+side),'transform',`scale(1 ${stretch})`);set($('#cuff'+side),'transform',`translate(0 ${L2-110})`);
 const hr=handAngle-state.angle-a-b;
 set(hand,'transform',`translate(0 ${L2}) rotate(${hr})`);
 hand.querySelector('.point').style.opacity=point?1:0;hand.querySelector('.relax').style.opacity=point?0:1;
 return worldOf(endLocal,state);
}
function opacity(el,v){el.style.opacity=clamp(v);}
function drawUI(t){
 const hs=[[0,2.65],[2.65,5.7],[5.7,10.25],[10.25,99]];
 $$('.headline').forEach((el,i)=>{const a=hs[i][0],b=hs[i][1];const p=i===0?1:smooth(a-.08,a+.16,t);const o=p*(1-smooth(b-.13,b+.08,t));opacity(el,o);el.style.transform=`translateY(${(1-p)*15}px)`;});
 opacity($('.identity'),1-.75*smooth(3,3.4,t));opacity($('.profile-note'),1-smooth(2.8,3.1,t));
 opacity($('#avatarMark'),smooth(1.16,1.4,t));opacity($('#portalGroup'),1-smooth(1.05,1.4,t));
 const pscale=1-.39*smooth(.8,1.4,t);set($('#portalGroup'),'transform',`translate(155 340) scale(${pscale}) translate(-155 -340)`);
 $$('.field').forEach((el,i)=>{
  const p=pop((t-3.35-i*.2)/.36),fade=1-smooth(10.03,10.45,t);
  opacity(el,smooth(3.35+i*.2,3.46+i*.2,t)*fade);
  let turn=0;const swap=5.68+i*.055;
  if(t>=swap&&t<swap+.18)turn=90*smooth(swap,swap+.18,t);
  if(t>=swap+.18&&t<swap+.43)turn=90*(1-smooth(swap+.18,swap+.43,t));
  el.style.transform=`translateY(${(1-p)*22}px) scale(${.82+.18*p}) rotateY(${turn}deg)`;
  const isOutput=t>=swap+.18;
  opacity(el.querySelector('.input'),isOutput?0:1);opacity(el.querySelector('.output'),isOutput?1:0);
  const cue=[5.846,7.519,8.712][i],pulse=smooth(cue,cue+.12,t)*(1-smooth(cue+.2,cue+.5,t));
  el.style.boxShadow=`${8+pulse*3}px ${11+pulse*4}px 0 #52664b18,12px 17px 24px #52664b12`;
 });
 const fp=smooth(5.15,5.42,t)*(1-smooth(6.02,6.35,t));opacity($('.factory'),fp);$('.factory').style.transform=`scale(${.45+.55*fp}) rotate(${(1-fp)*-40}deg)`;
 const lp=pop((t-4.88)/.35);opacity($('.ledge'),smooth(4.88,5.01,t)*(1-smooth(10,10.4,t)));$('.ledge').style.transform=`scaleY(${Math.max(.01,lp)})`;
 opacity($('.routes'),smooth(8.15,8.45,t)*(1-smooth(9.9,10.2,t)));opacity($('.review-note'),smooth(8.4,8.65,t)*(1-smooth(9.9,10.2,t)));
 const cta=pop((t-12.72)/.35);opacity($('.cta'),smooth(12.72,12.88,t));$('.cta').style.transform=`translateY(${(1-cta)*16}px) scale(${.92+.08*cta})`;
 const cap=captions.find(c=>t>=c[0]&&t<c[1]);const ce=$('.caption');ce.querySelector('span').textContent=cap?cap[2]:'';opacity(ce,cap?smooth(cap[0],cap[0]+.055,t)*(1-smooth(cap[1]-.055,cap[1],t)):0);
}
function renderFrame(t){
 window.__frameTime=t;drawUI(t);const state=pose(t);
 set(body,'transform',`translate(${state.x} ${state.y}) scale(${state.s})`);
 set(upper,'transform',`rotate(${state.angle})`);
 set($('#legL'),'transform',`translate(-28 -2) rotate(${state.l[0]})`);set($('#shinL'),'transform',`translate(0 105) rotate(${state.l[1]})`);
 set($('#legR'),'transform',`translate(28 -2) rotate(${state.r[0]})`);set($('#shinR'),'transform',`translate(0 105) rotate(${state.r[1]})`);
 const hAngle=2.5*Math.sin(t*1.6)+(-4)*smooth(2.7,3.2,t)*(1-smooth(9.7,10,t));set(head,'transform',`rotate(${hAngle} 0 -208)`);
 set($('#scarfTailBack'),'transform',`rotate(${Math.sin(t*3)*2+(1-smooth(.5,1.5,t))*7} -30 -210)`);
 const look=3*smooth(2.6,3.5,t)*(1-smooth(12.5,13,t));set($('#pupils'),'transform',`translate(${look} 0)`);
 let blink=0;for(const bt of [1.75,5.02,8.42,13.6]){const p=(t-bt)/.16;if(p>=0&&p<=1)blink=Math.max(blink,Math.sin(Math.PI*p)**2);}
 set($('#eyes'),'transform',`translate(0 -259) scale(1 ${Math.max(.03,1-blink)}) translate(0 259)`);opacity($('#blinkL'),blink>.7?(blink-.7)/.3:0);
 let rt=key(t,rightKeys),lt=key(t,leftKeys),point=t>3.1,hr=-15,tip=null;
 const prog=smooth(10.62,12.47,t);
 if(t>=10.3&&t<12.62){
  const q=trace.getPointAtLength(countryLen*prog);tip=[345+q.x*.38157895,540+q.y*.38157895];
  const shoulder=worldOf([58,-154],state),v=[tip[0]-shoulder[0],tip[1]-shoulder[1]],dist=Math.hypot(...v),penLength=clamp(dist*.35,12,48);
  const goal=[tip[0]-v[0]/dist*penLength,tip[1]-v[1]/dist*penLength];
  const arrive=smooth(10.3,10.62,t);rt=rt.map((x,i)=>lerp(x,goal[i],arrive));hr=deg(Math.atan2(v[1],v[0]));point=false;
 }else if(t>=12.62){rt=key(t,[[12.62,385,590],[13.1,417,789],[14.4,419,784],[15.2,419,784]]);hr=40;point=true;}
 const left=solveArm('L',lt,state,false,65),right=solveArm('R',rt,state,point,hr);
 const shadowScale=lerp(.43,1,smooth(.6,1.13,t));set($('#groundShadow'),'cx',state.x);set($('#groundShadow'),'rx',115*shadowScale);opacity($('#groundShadow'),.45+.55*smooth(.5,1.13,t));
 const wireOpacity=smooth(1.22,1.55,t)*(1-smooth(2.78,2.9,t));opacity($('#heldWire'),wireOpacity);opacity($('#heldBulbs'),wireOpacity);
 const mid=[(left[0]+right[0])/2,Math.max(left[1],right[1])+65];set($('#heldWire'),'d',`M${left[0]} ${left[1]} Q${mid[0]} ${mid[1]} ${right[0]} ${right[1]}`);
 held.forEach((c,i)=>{const p=(i+.5)/held.length,x=(1-p)**2*left[0]+2*(1-p)*p*mid[0]+p*p*right[0],y=(1-p)**2*left[1]+2*(1-p)*p*mid[1]+p*p*right[1];set(c,'cx',x);set(c,'cy',y);set(c,'r',3.3);});
 const origin=key(2.85,rightKeys);
 flights.forEach((c,i)=>{const group=i%3,start=2.85+group*.2+Math.floor(i/3)*.008,p=(t-start)/.5;if(p<0||p>1){opacity(c,0);return;}const end=[525,498+group*108],control=[Math.min(670,origin[0]+140),origin[1]-175];const x=(1-p)**2*origin[0]+2*(1-p)*p*control[0]+p*p*end[0],y=(1-p)**2*origin[1]+2*(1-p)*p*control[1]+p*p*end[1];set(c,'cx',x);set(c,'cy',y);set(c,'r',3+(i%3)*.8);opacity(c,Math.sin(Math.PI*p));});
 opacity($('#iranGroup'),smooth(10.5,10.67,t));trace.style.strokeDashoffset=countryLen*(1-prog);opacity(fill,smooth(.82,1,prog));opacity($('#iranShadow'),smooth(.85,1,prog));opacity($('#iranNodes'),smooth(12.42,12.75,t));opacity($('#iranLinks'),smooth(12.52,12.9,t));
 const drawing=t>=10.6&&t<12.53;
 opacity($('#pen'),drawing?1:0);opacity($('#penTip'),drawing?1:0);
 if(tip){set($('#pen'),'d',`M${right[0]} ${right[1]} L${tip[0]} ${tip[1]}`);set($('#penTip'),'cx',tip[0]);set($('#penTip'),'cy',tip[1]);}
 sparks.forEach((c,i)=>{const p=(t-12.45-i*.017)/.55;if(p<0||p>1){opacity(c,0);return;}const a=i/12*Math.PI*2;set(c,'cx',492+Math.cos(a)*(35+70*p));set(c,'cy',652+Math.sin(a)*(35+60*p));set(c,'r',(1-p)*3.5);opacity(c,Math.sin(Math.PI*p));});
}
window.renderFrame=renderFrame;
const tl=gsap.timeline({paused:true,onUpdate:()=>renderFrame(tl.time())});tl.to({p:0},{p:1,duration:15.2,ease:'none'});window.__timelines={film:tl};renderFrame(0);
