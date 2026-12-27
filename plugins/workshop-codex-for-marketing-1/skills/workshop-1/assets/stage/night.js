const c=document.querySelector('#canvas'),ct=c.getContext('2d',{alpha:false}),pi=Math.PI,tau=2*pi,{sin,cos,abs,floor,min,max}=Math,cl=x=>max(0,min(1,x)),ease=x=>(x=cl(x),x*x*(3-2*x)),u=(t,a,b)=>ease((t-a)/(b-a)),rnd=i=>sin(i*11.373+7.81)*44123.35-floor(sin(i*11.373+7.81)*44123.35);
let g=ct;
function rect(x,y,w,h,f,r=0){g.fillStyle=f;if(r){g.beginPath();g.roundRect(x,y,w,h,r);g.fill()}else g.fillRect(x,y,w,h)}
function path(d,f,s,n=1){const p=new Path2D(d);if(f){g.fillStyle=f;g.fill(p)}if(s){g.lineWidth=n;g.strokeStyle=s;g.stroke(p)}}
function ell(x,y,w,h,f,s,n=1,a=0){if(typeof h==="string"){[h,f]=[f??w,h]}g.beginPath();g.ellipse(x,y,w,h,a,0,tau);if(f){g.fillStyle=f;g.fill()}if(s){g.lineWidth=n;g.strokeStyle=s;g.stroke()}}
function ln(x,y,a,b,f,w=1){g.lineWidth=w;g.strokeStyle=f;g.beginPath();g.moveTo(x,y);g.lineTo(a,b);g.stroke()}
function group(x,y,z=1,a=0){g.save();g.translate(x,y);g.rotate(a);g.scale(z,z)}
function end(){g.restore()}
function grad(x,y,h,a,b){let l=g.createLinearGradient(x,y,x,y+h);l.addColorStop(0,a);l.addColorStop(1,b);return l}
function glow(x,y,r,a){let l=g.createRadialGradient(x,y,0,x,y,r);l.addColorStop(0,a);l.addColorStop(1,'transparent');rect(x-r,y-r,r*2,r*2,l)}
function label(s,x,y,z,f,b,n=4,font='Leelawadee UI'){g.font='bold '+z+'px "'+font+'",Tahoma';g.textAlign='center';g.textBaseline='middle';g.lineJoin='round';if(b){g.lineWidth=n;g.strokeStyle=b;g.strokeText(s,x,y)}g.fillStyle=f;g.fillText(s,x,y)}
const ink='#100f1b',hair='#11121c';
function mom(t,bad){
 const skin=bad?grad(0,-112,240,'#172439','#9fc596'):grad(0,-95,180,'#67413c','#f1ac7c');
 path('M-113 227L-120 -26Q-118 -150 2 -153Q123 -150 121 -4L134 227Z',hair,'#53717b',3);
 path('M-160 346L-140 185Q-129 154 -43 127L-33 74L36 74L45 127Q136 154 145 189L168 346Z',skin,ink,4)
 path('M-160 346L-140 185Q-134 157 -56 128Q-11 200 57 129Q141 153 142 183L167 346Z','#642933',ink,4);
 for(let i=0;i<8;i++){let x=-125+(i%4)*75,y=213+floor(i/4)*71;for(let z=0;z<5;z++)ell(x+8*sin(z*1.26),y+8*cos(z*1.26),5,5,'#aa6651')}
 ell(0,-4,98,129,skin,ink,4)
 path('M-102 61Q-139 -160 10 -142Q132 -131 99 70Q92 -49 27 -99Q-23 -54 -81 -56L-102 61',hair,ink,4);
 for(let i=0;i<25;i++){let x=-93+i*8;path('M'+x+' -32Q'+(x-10)+' -101 25 -131',null,'#2a2938',1.3)}
 for(let v of [-1,1]){
 group(43*v,-2,1,.19*v);let blink=bad?1:1-.93*Math.pow(max(0,cos(t*4)),44);
 ell(0,0,34,22,bad?'#11161c':'#674239')
 ell(0,-5,29,13*blink,bad?'#05090c':'#ead7b6');
 ell(0,-4,9,12*blink,bad?'#d8ffc2':'#211822');ell(3,-6,3,3,'white')
 path('M-31 -20 Q-11 -36 31 -23',null,ink,6);
 for(let i=0;i<5;i++){let x=i*9-20;ln(x,16,x-v*2,bad?29+rnd(i)*38:21,'#35232e99',1.6)}
 end()
 }
 path('M4 4L-7 33L9 35',null,'#422e33',3)
 if(bad){path('M-69 37Q0 81 68 36Q10 174 -69 37','#130e1a');for(let i=-6;i<=6;i++){let x=i*9,y=60-x*x*.005;path('M'+x+' '+y+'l8 -1 -4 '+(11+6*rnd(i))+'Z','#cfccb0')}}else path('M-29 63Q0 71 28 61Q6 87 -29 63','#8e4948',ink,2)
 for(let v of [-1,1])for(let i=0;i<12;i++)path('M'+(v*(87+i*2))+' -45q'+(v*(-30+i*2))+' 119 '+(v*(i*2-5)+5*cos(i+t))+' '+(230+110*rnd(i)),null,i%3?hair:'#292836',2)
}

window.ghost={mom,group,end,rect,ell,glow,ln,grad,path};
