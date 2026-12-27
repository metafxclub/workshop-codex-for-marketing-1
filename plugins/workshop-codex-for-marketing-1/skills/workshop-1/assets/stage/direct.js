const $=q=>document.getElementById(q),x=$('canvas').getContext('2d'),front=$('overlay').getContext('2d')
const {sin,cos,PI}=Math
const limit=x=>Math.max(0,Math.min(1,x))
const ease=x=>(x=limit(x),x*x*(3-2*x))
const sel=(p,a,b)=>ease((p-a)/(b-a))
const colors=['#276c79','#a14448','#44488c','#b07b4a','#355179','#346a58']
function label(g,s,a,b,h,color){
 g.font=h+'px Thai';g.fillStyle=color;g.textAlign='center';g.fillText(s,a,b,460)
}
function paperScene(l,i,d){
 const layer=(asset,x,y,scale=1,opts={},loop=null)=>({asset,x,y,scale,opts,loop})
 const o=l.action==='shock',fog=l.mood==='horror'||l.mood==='whisper'
 const layers=[layer(fog?'moon':'sun',760,482,1.1),layer('cloud',307,410,1,{}, {type:'drift'}),layer('hills',540,1290,1),layer('ground',540,1920),
 layer('tree',145,1180,1.5,{}, {type:'sway'}),layer('house',800,1190,1.41)]
 if(l.place==='river')layers.push(layer('river',540,1920),layer('boat',706,1450,1.16,{}, {type:'float'}))
 layers.push(layer('person',l.side?735:347,1410,1.55,{coat:colors[l.actor%6],pose:l.action==='point'?'point':'stand',flip:!!l.side},{type:'sway'}))
 if(l.prop!=='door')layers.push({...layer(({key:'book',door:'house',letter:'book',bell:'sparkle',box:'block'})[l.prop]||'question',l.side?290:780,1350,l.prop==='letter'||l.prop==='key'?.57:1.25,{letter:'ก'}),in:{type:o?'drop':'pop',at:d*.43,dur:.36}})
 return {dur:d,sky:fog?'night':['dawn','day','dusk','night'][i%4],layers,noFadeIn:true,camera:{from:{zoom:1},to:{zoom:l.shot==='close'?1.39:1.09,x:l.side?-45:34}}}
}
function drawVector(l,t,p,look){
 const {rect,ell,glow,ln,grad,mom,group,end}=window.ghost
 const warm=l.place==='home'||l.mood==='calm', shock=l.action==='shock',blink=sel(p,.44,.52)
 const door=look==='01',ghost=look==='09'
 rect(0,0,540,960,grad(0,0,960,warm?'#cf8d63':'#0e1b32',warm?'#f8e3ac':'#385c63'))
 for(let i=0;i<15;i++)ln(10+i*38,0,10+i*38,770,'#10142540',2)
 rect(0,732,540,228,grad(0,732,228,'#33252b','#100e19'))
 for(let i=-5;i<=5;i++)ln(270+i*55,732,270+i*135,960,'#180f1c',2)
 if(!door){
  group(l.side?151:386,306,1)
  rect(-128,-146,256,419,'#35212b',3);rect(-111,-132,222,383,grad(0,-130,380,'#0b172f','#576d92'))
  glow(12,-52,86,'#ffd07863');ell(12,-52,36,36,'#ffe0a3')
  for(let i=0;i<36;i++){const k=i*731;ell(-110+k%215,-131+k%262,1.14,'#f9d498')}
  if(ghost){
   x.save();x.beginPath();x.rect(-111,-132,222,383);x.clip();group(5,122+14*sin(t*2),.73);mom(t,shock&&p>.44);end();x.restore()
  }
  rect(-134,246,268,16,'#603d39');end()
 }
 if(door){
  const open=(l.action==='open'||shock)?sel(p,.2,.95):.02
  group(270,490,1+.05*p)
  rect(-187,-344,374,665,'#241725',114);rect(-170,-325,340,635,'#c29957',106)
  rect(-165,-320,330,627,'#0c0c1c',101);glow(0,6,214,shock?'#ed493053':'#f7bf743a')
  if(open>.06){group(69,12,.7);mom(t,true);end()}
  group(-161,0,1);x.scale(1-.74*open,1)
  rect(0,-317,322,624,grad(0,-318,624,'#4b2934','#160d1a'),96)
  rect(0,86,322,225,'#201520');rect(24,100,276,172,'#41252e',9)
  glow(163,-128,176,'#f5b15034')
  label(x,l.sign||'13',160,-61,Math.min(124,410/(l.sign||'13').length),'#ffda8b')
  ell(158,-10,11,'#c49757');ell(158,-10,6,'#291928')
  ell(276,60,13,'#e8c37d');rect(236,53,43,8,'#e3bf77',4);end();end()
  label(x,l.heading||story.title,270,91,29,'#ffe8bd')
 }else{
  const a=l.side?402:136
  ell(a,770,132,'#04061d66',21)
  if(ghost){
   group(a,567,1.02+.16*p,(shock?-.09:0)+.012*sin(t*2))
   rect(-86,36,172,241,'#2b5260',43)
   ell(0,-20,89,'#e5aa74',109,'#141427',5);ell(-9,-79,104,'#191728',70)
   for(let j of [-1,1]){ell(j*32,-5,19,'#ffe1ba',shock?27:17);ell(j*32+7,-4,10,'#160f22')}
   ell(11,37,11,'#632a32',shock?17:3);end()
   if(shock&&blink>.85){rect(0,0,540,960,'#0d101b');glow(280,418,395,'#407767');group(266+3*sin(41*t),436,1.85+blink*.28,.1);mom(t,true);end()}
  }else{
   rect(0,720,540,15,'#865b45')
   const y=663+5*sin(t*1.9)
   if(l.prop==='key'){ell(270,y,19,'#edc574');ell(270,y,11,'#645545');rect(280,y-4,61,8,'#edc574');rect(323,y,8,16,'#edc574')}
   else if(l.prop==='letter'){rect(230,y-47,106,69,'#ffdfa6',5);ln(230,y-47,283,y-11,'#c8a777',2);ln(283,y-11,336,y-47,'#c8a777',2)}
   else if(l.prop==='door'){rect(226,351,135,369,'#261a2a');rect(233,362,120-79*(l.action==='open'?blink:0),358,'#8e533d');ell(262,553,6,'#e6c179')}
   else {rect(232,y-55,86,83,'#c6955d',4);rect(268,y-55,14,83,'#a63345')}
   if(l.sign)label(x,l.sign,270,113,33,'#fff1bf')
  }
 }
 if(l.action==='shock'&&p>.4)glow(285,466,320,'#d0372435')
}
const K=FLATKIT('studio',null)
let prev=-1,people=[],look,story,renderWorld
const fit=w=>{$('film').style.transform='scale('+(w/1080)+')'}
window.startScene=async data=>{
 story=data;look=story.look;fit(innerWidth)
 await document.fonts.load('bold 56px Thai','ทดสอบ')
 if(look==='08'){
  $('stage').style.display='block'
  window.STORY={shots:story.lines.map((l,i)=>paperScene(l,i,l.until-l.at))}
  await import('./paper-engine.js');await window.__ready
 }else if(['04','05','06','07','10'].includes(look)){
  $('world').style.display='block'
  renderWorld=(await import('./world.js')).scene($('world'),look,innerWidth)
 }
 return true
}
window.showFrame=(t,eased)=>{
 const i=Math.max(0,story.lines.findLastIndex(q=>q.at<=t)),l=story.lines[i],u=t-l.at,p=limit(u/(l.until-l.at))
 const shock=l.action==='shock'||l.mood==='fear',greet=l.action==='point'||l.action==='open'
 const q=eased??ease(p)
 if(renderWorld)renderWorld(t,l,p,q)
 else if(look==='08')window.__render(t)
 else{
  x.setTransform(2,0,0,2,0,0);x.lineWidth=3;drawVector(l,t,p,look)
  if(look==='02'||look==='03'){
   const pos=(l.side?390:144)+(l.action==='walk'?(l.side?-1:1)*77*q:0)
   const close=l.shot==='close',s=(close?1.23:.84)+q*.035
   if(i!==prev){
    $('a').innerHTML='';$('b').innerHTML=''
    const id='v'+i, woman=l.voice[0]==='f'||['a03','a05'].includes(l.voice)
    if(look==='02'){
     const f=K.person({hs:1.14,hair:woman?(l.voice==='f05'?'bun':'bob'):l.voice==='m04'?'old':l.voice==='m01'?'spiky':'short',hairC:'#18213a',skin:'#f5b78a',skinD:'#bb7351',brow:'#48313b',shirt:colors[l.actor%6],sleeve:colors[l.actor%6],sw:149,longSleeve:true,extra:woman?['zip']:['hood','zip'],id})
     $('a').innerHTML=f.svg;people=[f,id]
    }else{
     let pose=(t,a,m)=>({t,p:a,mood:m,d:.24,x:0,y:0,s:1.0,dir:l.side?-1:1})
     const state=shock?'scared':l.mood==='calm'?'smile':'worried'
     people=[PERSON.fig('#b',{look:{hair:woman?'bun':'fringe',hairCol:'#191c34',skin:'#f5b78a',skinDark:'#bb7351',top:colors[l.actor%6],topDark:'#223155',topLight:'#487496',pants:'#202942',pantsLight:'#2b3550',shoe:'#ececec'},keys:[pose(0,'stand',''),pose(.23,'look',state),pose(.47,shock?'flinch':greet?[0,0,-10,10,105,45,-6,0,6,0]:'idle',state),pose(.88,shock?'back':'stand',state)]})]
    }
   }
   if(look==='02'){
    const [f,id]=people,face=shock&&p>.3?'fS':l.mood==='calm'?'fH':l.action==='listen'?'fQ':'fN'
    const turn=sin(t*3)*3+(l.side?-1:1)*(shock?-12:greet?8:1)*sin(PI*p)
    for(let k of ['fH','fS','fQ','fN'])$(id+'-'+k).setAttribute('opacity',k===face?1:0)
    $(id+'-bl').setAttribute('opacity',t%2.63>2.52?1:0)
    $(id+'-hd').setAttribute('transform','rotate('+turn+' 0 '+f.shY+')')
    const raise=sel(p,.07,.35)*(1-sel(p,.7,.99))*(shock?64:greet?97:23)
    for(const side of ['L','R'])$(id+'-a'+side).setAttribute('transform','rotate('+((side==='R'?-1:1)*(side===(l.side?'L':'R')?raise:raise*.35)+sin(t*3)*2)+' '+(side==='R'?f.ax:-f.ax)+' '+f.ay+')')
    $('a').setAttribute('transform','translate('+(close?270:pos)+' '+(close?976:767)+') scale('+s+' '+(s+.007*sin(4*t))+')')
   }else{
    PERSON.draw(people[0],p)
    $('b').setAttribute('transform','translate('+(close?278:pos)+' '+(close?965:767)+') scale('+s*1.72+')')
   }
  }
 }
 prev=i
 front.setTransform(2,0,0,2,0,0);front.clearRect(0,0,540,960)
 if(look==='05'||look==='06'){
  if(look==='05'){
   for(let n=0;n<72;n++){
    const hash=Math.abs(sin(n*657+Math.floor(t*15)*131)*20291.731)
    front.fillStyle=n%4?'#ffeec72c':'#11142443';front.fillRect(hash%540,(hash*37)%960,1+hash%29,1)
   }
  }
  front.fillStyle=look==='06'?'#145d4553':'#9c424b21';front.fillRect(0,0,540,960)
  front.fillStyle='#070d1839';for(let y=0;y<960;y+=3)front.fillRect(0,y,540,1)
  front.fillStyle='#ffffff15';front.fillRect(0,(t*237)%990-30,540,28)
  label(front,look==='06'?'CAM 03    ● REC':'▶ PLAY    SP',114,82,20,'#fff')
  label(front,new Date(Math.floor(t)*1000).toISOString().slice(11,19),432,82,22,'#fff')
 }
 const sub=$('sub');sub.textContent=l.caption||l.text
 sub.style.fontSize=(sub.textContent.length>42?48:sub.textContent.length>27?56:66)+'px'
 sub.style.color=l.mood==='whisper'?'#ffd6af':shock?'#ffcd70':'#fff'
 sub.style.opacity=String(sel(t,l.start-.05,l.start+.04)*(1-sel(t,l.end+.035,Math.min(l.until,l.end+.21))))
 sub.style.transform='translateY('+((1-sel(u,0,.19))*20)+'px)'
 return sub.scrollHeight<430
}
