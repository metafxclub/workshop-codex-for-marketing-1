import * as T from 'three'
import {makeFigure,rimMaterial,applyPose,standPose,blink,plantFeet,ik,V,RoundedBoxGeometry} from './shadow.js'
import {Pen,bodyFront,KID,PARENT} from './toon.js'
const {sin,cos,PI}=Math
export function scene(canvas,look,width){
 const r=new T.WebGLRenderer({canvas,antialias:true,preserveDrawingBuffer:true})
 r.setSize(width,width*16/9,false)
 const sc=new T.Scene(),cam=new T.PerspectiveCamera(41,9/16,.05,60)
 const room=look==='10',toon=look==='07',cctv=look==='06',tape=look==='05'
 const sky=room?0x272637:toon?0x91d7f2:0x16283a
 sc.background=new T.Color(sky);sc.fog=new T.FogExp2(sky,room?.039:toon?.034:.092)
 const put=(par,obj,x,y,z)=>{par.add(obj);obj.position.set(x,y,z);return obj}
 const material=(color,lit=true)=>typeof color!=='number'?color:lit?new T.MeshStandardMaterial({color,roughness:.78}):new T.MeshBasicMaterial({color})
 const box=(par,x,y,z,a,b,c,color,round=0)=>put(par,new T.Mesh(round?new RoundedBoxGeometry(a,b,c,2,round):new T.BoxGeometry(a,b,c),material(color)),x,y,z)
 const ball=(par,x,y,z,s,col)=>put(par,new T.Mesh(new T.SphereGeometry(s,24,18),material(col)),x,y,z)
 const glow=color=>material(color,false)
 const spot=(x,y,z,col,i,d)=>put(sc,new T.PointLight(col,i,d,1.7),x,y,z)
 const shadow=(par,x,z,s)=>{let d=put(par,new T.Mesh(new T.CircleGeometry(s,42),new T.MeshBasicMaterial({color:0x100d19,transparent:true,opacity:.41})),x,.012,z);d.rotation.x=-PI/2;d.scale.y=.48}
 sc.add(new T.HemisphereLight(toon?0xfffdda:0xbcdcfb,0x66384e,toon?2.6:room?.72:1.06))
 put(sc,new T.DirectionalLight(toon?0xfff2ce:0xaedfff,room?.8:1.8),-3,5,2)
 let animate
 if(room){
  box(sc,0,1.7,-1.65,10,6,.15,0x534654)
  for(let i=-12;i<=12;i++)box(sc,.38*i,-.044,0,.369,.08,9,i%2?0x755249:0x645056)
  box(sc,0,2,-1.5,2.95,3.5,.15,0x231d32)
  box(sc,0,2.03,-1.41,2.78,3.15,.025,glow(0x425170))
  ball(sc,.58,2.86,-1.33,.37,glow(0xffe8be))
  for(let i=0;i<15;i++){
   const x=-1.29+.184*i,h=.8+.44*sin(i*4)
   box(sc,x,.43+h/2,-1.29,.19,h,.09,0x222b44)
   for(let j=0;j<3;j++)if((i+j)%3&&h>j*.17+.2)box(sc,x,.5+.17*j,-1.23,.062,.066,.02,glow(0xffb966))
  }
  for(let i of [-1,0,1])box(sc,i*1.37,2.03,-1.16,.062,3.22,.12,0x251d34)
  box(sc,0,2.37,-1.16,2.76,.055,.1,0x251d34)
  for(let i of [-1,1])for(let j=0;j<8;j++)box(sc,i*(1.48+j*.15),1.98,-1.21+.07*cos(j*3),.19,3.96,.21,0x543049,.075)
  const lamp=spot(0,2.5,.22,0xffb056,6.1,4)
  box(sc,0,3.72,0,.02,1.64,.02,0x161220);ball(sc,0,2.69,0,.127,glow(0xffedab))
  put(sc,new T.Mesh(new T.CylinderGeometry(.14,.39,.29,32),material(0xa0512a)),0,2.855,0)
  box(sc,0,.83,.22,1.4,.12,.79,0x97553b,.035)
  for(let i of [-1,1])box(sc,.53*i,.4,.22,.078,.8,.62,0x4a2c2a)
  const gift=put(sc,new T.Group(),0,.905,.27)
  box(gift,0,.136,0,.39,.27,.29,0xa55c41,.022);box(gift,0,.14,0,.064,.288,.31,0xfcc35c)
  const note=box(sc,0,1.02,.28,.38,.246,.02,0xffecba);note.rotation.x=-.16
  const key=put(sc,new T.Group(),-.16,.98,.3)
  put(key,new T.Mesh(new T.TorusGeometry(.079,.021,12,32),material(0xf8cd5b)),0,0,0)
  box(key,.19,0,0,.25,.035,.04,0xf8cd5b);box(key,.29,-.035,0,.036,.09,.04,0xf8cd5b)
  const cast=[false,true].map(bun=>{
   const f=makeFigure(rimMaterial({rim:0xffd198,lightStr:.035,power:3.8,strength:.68}),{bun,s:bun?.92:1})
   sc.add(f.g);shadow(sc,bun?.85:-.85,0,.53);return f
  })
  animate=(t,l,p,q)=>{
   key.visible=l.prop==='key'; note.visible=l.prop==='letter';gift.visible=!key.visible&&!note.visible
   lamp.intensity=5.3+.1*sin(20*t)+(l.action==='shock'?1.2*sin(48*t):0)
   cast.forEach((f,j)=>{
    const dir=j?-1:1,speaking=Number(l.side)===j,beat=sin(PI*p),reach=speaking?beat*.52:0
    applyPose(f,standPose(f,-dir*.835,.03,dir*.68,[.16+(speaking?.07*sin(11*t):.095),dir*(.25-.29*beat),.08*dir*beat]))
    blink(f,t,.38+j);plantFeet(f)
    for(const s of [-1,1])ik(s===1?f.armR:f.armL,V(s*(.36+.13*reach),.89+(s===dir?reach*.8:0),.08+(s===dir?reach:.04)),V(s,-1,-.28))
   })
   const near=l.shot==='close',a=l.side?1:-1
   cam.position.set(-a*(near?.63:.31*q),1.62,near?3.28:6.87-q*.23)
   cam.lookAt(near?a*.56:0,near?1.61:1.24,0)
  }
 }else{
  box(sc,0,-.09,-3,38,.18,29,toon?0xeeaf63:0x364154)
  for(let i=-12;i<12;i++)box(sc,0,.002,.79*i,14,.004,.023,0x192134)
  for(let side of [-1,1]){
   box(sc,side*2.7,.09,-4,1.62,.18,22,0x78859a)
   for(let i=0;i<7;i++){
    let x=side*(3.46+.15*sin(i)),z=2.6-2.38*i
    box(sc,x,2.76,z,1.91,5.45,2.24,toon?[0xf09468,0x6276a3,0xebbb76][i%3]:0x34475b)
    for(let j=0;j<3;j++)for(let k of [-1,1])box(sc,x-side*.96,1+j*1.58,z+k*.5,.04,.92,.62,glow((i+j)%3?toon?0x19416a:0xffbd6f:0x192438))
    box(sc,side*1.97,1.62,z,.056,3.2,.056,0x1e2134)
    box(sc,side*1.97,3.29,z,.28,.33,.28,glow(0xffe2a1))
   }
  }
  for(let i=-5;i<=5;i++)box(sc,i*.63,.004,-2.4,.36,.007,1.14,0xf8dbb5)
  box(sc,0,1.85,-6,7,4.3,.44,0x607383)
  box(sc,0,1.07,-5.69,1.78,2.14,.12,0x233348)
  const sign=document.createElement('canvas');sign.width=880;sign.height=190
  const ink=sign.getContext('2d'),tex=new T.CanvasTexture(sign);tex.colorSpace=T.SRGBColorSpace
  put(sc,new T.Mesh(new T.PlaneGeometry(4.2,.91),new T.MeshBasicMaterial({map:tex})),0,3.49,-5.7)
  let last=''
  const setText=s=>{if(last===s)return;last=s;ink.fillStyle=toon?'#244176':'#112b37';ink.fillRect(0,0,880,190);ink.fillStyle='#ffe6bb';ink.textAlign='center';ink.font='102px Thai';ink.fillText(s,440,128,790);tex.needsUpdate=true}
  const key=spot(1.25,2.6,1.48,0xffb266,toon?2:4.6,6)
  spot(-1.2,1.77,-1.34,0x55dbfc,7,4)
  const puppet=put(sc,new T.Group(),0,0,0);shadow(puppet,0,0,.72)
  let perform
  if(toon){
   const sheet=document.createElement('canvas');sheet.width=780;sheet.height=1000
   const g=sheet.getContext('2d'),p=new Pen(g),map=new T.CanvasTexture(sheet);map.colorSpace=T.SRGBColorSpace
   const card=put(puppet,new T.Mesh(new T.PlaneGeometry(2.106,2.7),new T.MeshBasicMaterial({map,transparent:true,alphaTest:.05})),0,1.29,0)
   perform=(t,l,h)=>{
    g.setTransform(1,0,0,1,0,0);g.clearRect(0,0,780,1000);g.translate(90,0)
    bodyFront(p,l.side?PARENT:KID,{expr:l.action==='shock'?'shock':l.action==='listen'?'nervous':'grin',phase:t*1.18,blink:t%3.1<.12,mode:l.action==='walk'?'march':'stand',headTilt:sin(3*t)*.048,wave:l.action==='point'?h:undefined,seed:l.actor+3})
    map.needsUpdate=true;card.rotation.y=l.side?-.09:.09
   }
  }else{
   const skin=material(0xffbd7f),coat=material(0x27818a),hair=material(0x191d30),ink=material(0x19162a)
   const head=put(puppet,new T.Group(),0,1.76,0)
   box(head,0,0,0,.93,.81,.85,skin,.15)
   box(head,0,.39,-.03,1.02,.27,.91,hair,.11)
   for(let i=-2;i<=2;i++)box(head,i*.2,.311+.076*sin(i*3+1),.42,.27,.27,.188,hair,.054).rotation.z=.39*sin(i*3.8)
   const mouth=box(head,0,-.178,.43,.152,.038,.018,ink,.014)
   const eyes=[],arms=[],legs=[]
   box(puppet,0,1,0,.78,.762,.54,coat,.041)
   box(puppet,0,1.308,0,.91,.16,.67,0xe88742,.05)
   box(puppet,.186,1.12,.289,.19,.37,.058,0xe88742,.02)
   for(let s of [-1,1]){
    const e=ball(head,.195*s,.012,.42,.064,ink);eyes.push(e);ball(head,.195*s+.017,.034,.48,.017,glow(0xffffff))
    box(head,.195*s,.141,.43,.176,.044,.026,hair,.01).rotation.z=s*.24
    const arm=put(puppet,new T.Group(),s*.528,1.31,0);arms.push(arm)
    box(arm,0,-.238,0,.262,.57,.43,coat,.035);box(arm,0,-.603,0,.25,.215,.34,skin,.025)
    const leg=put(puppet,new T.Group(),s*.207,.673,0);legs.push(leg)
    box(leg,0,-.276,0,.373,.556,.46,0x272a43,.03);box(leg,0,-.575,.039,.38,.193,.553,0xdde3ec,.036)
   }
   perform=(t,l,h)=>{
    coat.color.set(l.side?0xa8405f:0x187389)
    const walk=l.action==='walk',d=walk?sin(t*7):0,scared=l.action==='shock'
    head.rotation.y=(l.side?-1:1)*(.19+.31*sin(t*1.97));head.rotation.z=.05*sin(t*2.2)+(scared?.13*h:0)
    mouth.scale.y=(scared?3:1)+(t<l.end?2*Math.abs(sin(t*12)):0)
    eyes.forEach((e,i)=>{const s=i?1:-1;e.scale.y=t%3<.12?.25:1.35;legs[i].rotation.x=s*d*.48;arms[i].rotation.x=-s*d*.49-.17-(scared||l.action==='point'&&i===1?1.24*h:0);arms[i].rotation.z=s*(.1+h*(scared?.45:.06))})
    puppet.rotation.y=l.side?-.38:.34
   }
  }
  animate=(t,l,p,q)=>{
   const near=l.shot==='close',a=l.side?1:-1
   setText(l.sign|| (toon?'สถานีรถไฟ':'เขตห้ามส่งเสียง'))
   puppet.position.x=a*(l.action==='walk'?.62-q:.105)
   perform(t,l,sin(PI*p))
   key.intensity=tape?3+sin(28*t)*1.1:toon?2:4.8
   if(cctv)cam.position.set(2.19,4.36,3.63)
   else cam.position.set(-a*(.4-.42*q),tape?1.67:1.45,(near?3.4:5.15)-q*.39)
   cam.lookAt(0,near&&!cctv?1.59:1.28,0)
   if(tape)cam.rotateZ(.045+.006*sin(t*46))
  }
 }
 return (t,l,p,q)=>{animate(t,l,p,q);r.render(sc,cam)}
}
