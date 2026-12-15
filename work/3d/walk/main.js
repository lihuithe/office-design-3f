import {navigation,destinations,level,within,distance} from './nav.mjs'
import {createScene} from './scene.js'
const $=id=>document.getElementById(id)
const D=JSON.parse($('data').textContent),A=JSON.parse($('assets').textContent)
$('data').remove();$('assets').remove()
const nav=navigation(D),spots=destinations(D,nav)
const canvas=$('view'),panel=$('panel')
const state={at:[0,0],yaw:0,tilt:0,bob:0}
let scene
import {area,floorMap} from './map.js'
const drawMap=floorMap(D)
const reduced=matchMedia('(prefers-reduced-motion: reduce)')
const icons={
  next:'M9 5l7 7-7 7',prev:'M15 5l-7 7 7 7',close:'M5 5l14 14M19 5 5 19',
  grid:'M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z',
  map:'M2 5l6-2 8 2 6-2v16l-6 2-8-2-6 2z M8 3v16 M16 5v16',
  photo:'M3 3h18v18H3z M3 17l5-5 4 4 4-5 5 6 M10 8a1.3 1.3 0 1 0-2.6 0 1.3 1.3 0 1 0 2.6 0',
  reset:'M4 4v6h6 M4 10a8.4 8.4 0 1 1 .6 6.2',
  expand:'M3 9V3h6 M15 3h6v6 M21 15v6h-6 M9 21H3v-6',
  contract:'M9 3v6H3 M21 9h-6V3 M15 21v-6h6 M3 15h6v6',
  help:'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0 M9 9a3 3 0 1 1 5 2.25c-1.5 1.15-2 1.65-2 2.75 M12 17h.01',
  pause:'M8 5v14M16 5v14',
  tap:'M8 11a5 5 0 1 1 7-2 M10 14V6a1.6 1.6 0 0 1 3.2 0v5l5 1.3q2.4.7 2 3L19 21h-9L5 15q-1-2 1.5-2z',
  move:'M2 12h20 M6 8l-4 4 4 4 M18 8l4 4-4 4 M12 2v20 M8 6l4-4 4 4 M8 18l4 4 4-4'
}
const icon=k=>'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="'+(k==='pause'?3:1.75)+'" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="'+icons[k]+'"/></svg>'
document.querySelectorAll('[data-icon]').forEach(el=>el.innerHTML=icon(el.dataset.icon))
const where=()=>area(D,spots,state.at)
const img=(i,size=1)=>{
  const uri=A.album[i][size]
  return uri.startsWith('/assets/')?uri:'data:image/jpeg;base64,'+uri
}
let path=[],turn=null,request=0,time=0,travelled=0,remaining=0,toastId,allowFollow=true,gesture=null,locationName=''
const keys=new Set()
const heading=([x,y],[u,v])=>Math.atan2(u-x,y-v)
const mix=(from,to,t)=>from+(to-from)*t
const angle=(a,b)=>Math.atan2(Math.sin(b-a),Math.cos(b-a))
const clamp=(x,lo,hi)=>Math.max(lo,Math.min(hi,x))
function toast(message){
  clearTimeout(toastId);$('guide').hidden=true
  $('notice').textContent=message;$('notice').hidden=false
  toastId=setTimeout(()=>$('notice').hidden=true,1850)
}
function render(){
  if(!scene)return
  scene.render(state,path.at(-1),!!(keys.size||path.length||turn||gesture?.drag))
  drawMap($('radar'),state,path,true)
  const area=where()
  if(locationName!==area.name){
    locationName=area.name
    $('room').textContent=locationName
    $('design').querySelector('span').textContent=area.index<2&&area.room?'看选址':'看设计'
  }
}
function redraw(){
  if(!request)request=requestAnimationFrame(frame)
}
function stop(){
  path=[];turn=null;keys.clear();state.bob=0;remaining=0
  $('journey').hidden=true
  redraw()
}
function frame(now){
  request=0
  const dt=clamp((now-time)/1000,.002,.1);time=now
  if(panel.open){render();return}
  if(keys.size){
    let x=0,y=0
    for(let k of keys){
      if(k==='ArrowRight')state.yaw+=dt*1.7
      if(k==='ArrowLeft')state.yaw-=dt*1.7
      if(k==='KeyW'||k==='ArrowUp')y++
      if(k==='KeyS'||k==='ArrowDown')y--
      if(k==='KeyD')x++
      if(k==='KeyA')x--
    }
    const speed=dt*2.5/Math.max(1,Math.hypot(x,y)),c=Math.cos(state.yaw),s=Math.sin(state.yaw)
    for(const delta of [[speed*(x*c+y*s),0],[0,speed*(x*s-y*c)]]){
      const dest=[state.at[0]+delta[0],state.at[1]+delta[1]]
      if(nav.valid(dest)&&nav.clear(state.at,dest))state.at=dest
    }
  }
  if(path.length){
    let amount=dt*clamp(remaining*2.7,.6,remaining>10?3.45:2.12)
    if(allowFollow&&!gesture){
      // 向前预看拐角，经过门框时不因相邻网格的短线段迅速甩头。
      let aim=path[0]
      for(let j=1;j<path.length&&distance(state.at,aim)<.62;j++)aim=path[j]
      const delta=angle(state.yaw,heading(state.at,aim))
      if(Math.abs(delta)>1.2)amount*=.26
      if(remaining>.25)state.yaw+=clamp(delta*(1-Math.exp(-6*dt)),-3.1*dt,3.1*dt)
      state.tilt=mix(state.tilt,-.123,1-Math.exp(-4*dt))
    }
    while(path.length&&amount>0){
      const dest=path[0],d=distance(state.at,dest),step=Math.min(amount,d)
      if(d<=amount){state.at=dest;path.shift()}
      else state.at=state.at.map((v,i)=>mix(v,dest[i],step/d))
      remaining-=step;travelled+=step;amount-=step
    }
    state.bob=reduced.matches?0:Math.sin(travelled*8.2)*.014*Math.min(1,Math.max(0,remaining)*2)
    $('distance').textContent=Math.max(0,remaining).toFixed(1)+' m'
    if(!path.length){$('journey').hidden=true;state.bob=0}
  }
  if(turn&&!path.length){
    const diff=angle(state.yaw,turn.yaw),dtlt=turn.tilt-state.tilt
    if(reduced.matches||Math.abs(diff)+Math.abs(dtlt)<.002){
      state.yaw=turn.yaw;state.tilt=turn.tilt;if(turn.hit)describe(turn.hit);turn=null
    }else{
      state.yaw+=clamp(diff*(1-Math.exp(-7*dt)),-3.3*dt,3.3*dt)
      state.tilt+=dtlt*(1-Math.exp(-7*dt))
    }
  }
  render()
  if(keys.size||path.length||turn)redraw()
}
function start(route,orient=null){
  stop()
  if(!route.length)return toast('这里无法到达，请点通道或空地')
  remaining=route.reduce((sum,p,i)=>sum+distance(i?route[i-1]:state.at,p),0)
  if(remaining<.14){turn=orient;return}
  path=route;turn=orient;travelled=0;allowFollow=true;time=performance.now()
  $('notice').hidden=$('guide').hidden=true
  $('arrive').hidden=remaining<6
  $('distance').textContent=remaining.toFixed(1)+' m'
  $('journey').hidden=false
  redraw()
}
function reset(spot){
  stop()
  state.at=spot.at.slice();state.yaw=spot.yaw;state.tilt=spot.tilt
  $('notice').hidden=true
  if(panel.open)panel.close()
  redraw()
}
const finishes={cement:'无缝微水泥',brick:'哑光陶砖',slab:'哑光矿物涂层',oak:'橡木',planks:'橡木地板',timber:'木饰面',walnut:'胡桃木',
  hide:'棕色皮革',cocoa:'棕色皮革',linen:'亚麻',felt:'毛毡',steel:'深灰哑光钢材',silver:'拉丝金属',
  brass:'黄铜',copper:'铜色金属',glass:'玻璃',glow:'暖光',led:'线性灯光',rug:'织物',plaster:'浅色微水泥'}
function describe({row}){
  const [g,l,,,,,,,,,co,i]=row
  if((l==='w'||l==='c')&&(co==='cement'||co==='plaster')){
    toast((l==='c'?'梁柱':'墙面')+' · '+finishes[co])
    return true
  }
  if(!['f','decor','light','wall','s','top'].includes(l))return false
  let label=D.objects[i]
  if(g==='品牌前厅'&&label==='地毯')label='接待台'
  if(label==='原楼梯体量')label='楼层楼梯'
  if(!label||label==='基本构件')return false
  const info=finishes[co]
  toast(info&&!label.includes(info)?label+' · '+info:label)
  return true
}
function walkHere(x,y){
  const hit=scene.pick(2*x/canvas.clientWidth-1,1-2*y/canvas.clientHeight)
  if(!hit)return
  const d=distance(state.at,hit.at)
  if(d<.08)return
  const dir=[(hit.at[0]-state.at[0])/d,(hit.at[1]-state.at[1])/d]
  let dest
  if(!hit.floor&&d<1.2&&describe(hit)){stop();return}
  if(hit.floor){
    // 地面点击能绕过矮柜、桌椅及玻璃隔断，落点必须在可通行区内。
    dest=nav.nearest(hit.at,.68)
  }else{
    // 点家具和墙面只走到朝向玩家的一侧，避免把落点吸到墙背后。
    const len=Math.min(8,d-1.05)
    for(let t=len;t>.12;t-=.12){
      const point=[state.at[0]+dir[0]*t,state.at[1]+dir[1]*t]
      if(nav.valid(point)){dest=point;break}
    }
  }
  const line=nav.route(state.at,dest)
  if(!line.length){
    stop()
    return toast('点前方空地走动，拖动画面转身')
  }
  start(line)
  if(!hit.floor&&path.length&&d<9){
    turn={yaw:heading(dest,hit.at),tilt:clamp(Math.atan2(hit.height-level(...dest)-1.59,Math.max(.8,distance(dest,hit.at))),-.63,.5),hit}
  }
}
canvas.addEventListener('pointerdown',e=>{
  if(e.button||!e.isPrimary||!scene)return
  canvas.setPointerCapture(e.pointerId)
  gesture={x:e.clientX,y:e.clientY,id:e.pointerId,yaw:state.yaw,tilt:state.tilt,drag:false}
})
canvas.addEventListener('pointermove',e=>{
  if(!gesture||e.pointerId!==gesture.id)return
  const dx=e.clientX-gesture.x,dy=e.clientY-gesture.y
  if(!gesture.drag&&Math.hypot(dx,dy)<(e.pointerType==='mouse'?4:8))return
  gesture.drag=true;turn=null;allowFollow=false
  $('guide').hidden=$('notice').hidden=true
  const scale=Math.min(.0068,3/Math.min(850,canvas.clientWidth))
  state.yaw=gesture.yaw-dx*scale
  state.tilt=clamp(gesture.tilt+dy*scale*.75,-1.32,1.23)
  redraw()
})
canvas.addEventListener('pointerup',e=>{
  if(!gesture||e.pointerId!==gesture.id)return
  const click=!gesture.drag
  gesture=null
  if(click)walkHere(e.clientX,e.clientY)
  else redraw()
})
canvas.onpointercancel=canvas.onlostpointercapture=()=>{gesture=null;redraw()}
canvas.oncontextmenu=e=>e.preventDefault()
$('stop').onclick=stop
$('arrive').onclick=()=>{
  if(!path.length)return
  const dest=path.at(-1),aim=turn||{yaw:heading(path.at(-2)||state.at,dest),tilt:-.12}
  reset({at:dest,...aim})
}
$('reset').onclick=()=>reset(where().spot)
window.addEventListener('keydown',e=>{
  if(panel.open||e.ctrlKey||e.altKey||e.metaKey||!scene)return
  if(e.code==='Escape'||e.code==='Space'&&document.activeElement.tagName!=='BUTTON'){e.preventDefault();stop();return}
  if(!['KeyW','KeyA','KeyS','KeyD','ArrowUp','ArrowLeft','ArrowDown','ArrowRight'].includes(e.code))return
  e.preventDefault()
  if(path.length||turn)stop()
  if(!keys.size)time=performance.now()
  keys.add(e.code);$('guide').hidden=true;redraw()
})
window.addEventListener('keyup',e=>{if(keys.delete(e.code))redraw()})
window.addEventListener('blur',()=>{gesture=null;keys.clear()})
document.addEventListener('visibilitychange',()=>{if(!document.hidden){time=performance.now();redraw()}})
function openPanel(kind,title,html){
  stop()
  $('guide').hidden=$('notice').hidden=true
  panel.className=kind
  $('title').textContent=title
  $('body').innerHTML=html
  if(!panel.open)panel.showModal()
  $('body').scrollTop=0
  $('close').focus({preventScroll:true})
}
$('close').onclick=()=>panel.close()
panel.onclose=()=>{redraw();canvas.focus({preventScroll:true})}
panel.onclick=e=>{
  if(e.target!==panel)return
  const b=panel.getBoundingClientRect()
  if(e.clientX<b.left||e.clientX>b.right||e.clientY<b.top||e.clientY>b.bottom)panel.close()
}
function roomPanel(){
  const current=where().spot
  const item=(spot,number=false)=>'<button data-id="'+spots.indexOf(spot)+'" '+(spot===current?'aria-current="location"':'')+'>'+
      (number?spot.name.slice(-2):'<img alt="" src="'+img(spot.index,2)+'"><span>'+spot.name+'</span>')+'</button>'
  let contents='<p>点房间直接进入，或在平面图上选点步行。</p><button id="albumLink">'+icon('photo')+'室内效果图 · '+A.album.length+' 张</button>'
  for(const [title,ids] of [['接待与展示',[16,3,4,5]],['管理与办公',[0,1,11,32,12,6,15,2]],['直播与仓储',[14,7,8]],['南侧配套',[9,13,10,31]]]){
    contents+='<h3>'+title+'</h3><div class="grid">'+ids.map(i=>item(spots[i])).join('')+'</div>'
  }
  contents+='<h3>全部直播间</h3><div class="numbers">'+spots.filter(s=>s.index===7).map(s=>item(s,true)).join('')+'</div>'
  openPanel('list','选房间',contents)
  $('albumLink').onclick=gallery
  $('body').querySelectorAll('[data-id]').forEach(btn=>{
    btn.onclick=()=>reset(spots[Number(btn.dataset.id)])
    if(btn.closest('.numbers'))btn.setAttribute('aria-label',spots[Number(btn.dataset.id)].name)
  })
}
function mapPanel(){
  openPanel('plan','三楼平面图','<p id="planHint" aria-live="polite">上北下南 · 点图上任意位置选择目的地</p>'+
    '<canvas id="floor" role="img" aria-label="三楼平面图，箭头是你的位置，点选目的地" width="896" height="1397"></canvas>'+
    '<div class="actions"><button id="roomsLink">选房间</button><button id="warp" hidden>直达</button><button id="follow" class="primary">返回场景</button></div>')
  const floor=$('floor')
  let plan=[],aim
  const wide=matchMedia('(max-height:500px) and (orientation:landscape)')
  const orient=()=>{
    floor.width=wide.matches?1397:896
    floor.height=wide.matches?896:1397
    $('planHint').textContent=plan.length?$('planHint').textContent:(wide.matches?'北在左侧':'北在上方')+' · 点选目的地'
    drawMap(floor,state,plan)
  }
  orient()
  wide.addEventListener('change',orient)
  panel.addEventListener('close',()=>wide.removeEventListener('change',orient),{once:true})
  $('roomsLink').onclick=()=>{wide.removeEventListener('change',orient);roomPanel()}
  floor.onclick=e=>{
    const box=floor.getBoundingClientRect()
    const u=(e.clientX-box.left)/box.width,v=(e.clientY-box.top)/box.height
    const xy=wide.matches?[56*(1-v),87.3*u]:[56*u,87.3*v]
    const room=D.rooms.find(r=>within(xy,r.a)||within(xy,r.annex))
    const dest=nav.nearest(xy,3,a=>!room||within(a,room.a)||within(a,room.annex))
    plan=nav.route(state.at,dest)
    const len=plan.reduce((sum,p,i)=>sum+distance(i?plan[i-1]:state.at,p),0)
    const to=dest&&area(D,spots,dest)
    const facing=to?.spot.aim
    aim=to?{yaw:distance(dest,facing)>.4&&to.room?heading(dest,facing):heading(plan.at(-2)||state.at,dest),tilt:-.13}:null
    $('planHint').textContent=plan.length?to.name+' · 步行约 '+Math.round(len)+' 米':'此处无法到达，请重新选点'
    $('warp').hidden=!plan.length
    $('follow').textContent=plan.length?'走过去':'返回场景'
    drawMap(floor,state,plan)
  }
  $('follow').onclick=()=>{panel.close();if(plan.length)start(plan,aim)}
  $('warp').onclick=()=>{if(plan.length)reset({at:plan.at(-1),...aim})}
}
function gallery(){
  const grid=A.album.map(([name],i)=>'<button data-photo="'+i+'"><img alt="" loading="lazy" src="'+img(i,2)+'"><span>'+name+'</span></button>').join('')
  openPanel('list gallery','室内效果图 · '+A.album.length+' 张','<div class="grid">'+grid+'</div>')
  for(const b of $('body').querySelectorAll('[data-photo]'))b.onclick=()=>detail(Number(b.dataset.photo))
}
function cameraSpot(i){
  if(i<D.shots.length)return spots[i]
  const [name,eye,aim,lens,room]=D.angles[i-D.shots.length]
  const at=nav.nearest(eye,1.4)
  if(!at)return spots[room]
  const tilt=clamp(Math.atan2(aim[2]-level(...at)-1.59,Math.max(.55,distance(at,aim))),-.65,.35)
  return {at,yaw:heading(at,aim),tilt}
}
function detail(i){
  i=(i+A.album.length)%A.album.length
  const [name]=A.album[i],point=cameraSpot(i)
  let html='<button id="allViews">'+icon('grid')+'全部 '+A.album.length+' 张</button><img class="preview" alt="'+name+'室内效果图" src="'+img(i)+'"><div class="copy"><p>'+(materialNotes[i]||A.album[i][3])+'</p>'
  if(i<2){
    const [title,sub,...parts]=notes[i]
    html+='<h3>'+title+'</h3>'+sub+parts.map(([head,body])=>'<h3>'+head+'</h3><p>'+body+'</p>').join('')+
      '<small>传统方位解释沿用项目的选址分析。方向依图纸近似表示。</small>'
  }
  if(i===13)html+='<small>接口、地漏为预留示意，接管路径和标高待现场复核。</small>'
  html+='<small>室内效果图 '+(i+1)+' / '+A.album.length+'　·　窗景示意</small></div><div class="actions">'+
    '<button id="prev" aria-label="上一张">'+icon('prev')+'</button><button id="next" aria-label="下一张">'+icon('next')+'</button>'+
    (scene?'<button class="primary" id="enter">进入场景</button>':'<button class="primary" id="retry">重新加载</button>')+'</div>'
  openPanel('design',name+(i<2?' · 选址与朝向':''),html)
  $('allViews').onclick=gallery
  $('next').onclick=()=>detail(i+1);$('prev').onclick=()=>detail(i-1)
  if(scene)$('enter').onclick=()=>reset(point)
  else $('retry').onclick=()=>location.reload()
}
panel.addEventListener('keydown',e=>{
  if(panel.className!=='design')return
  if(e.key==='ArrowLeft')$('prev').click()
  if(e.key==='ArrowRight')$('next').click()
})
$('place').onclick=$('design').onclick=()=>detail(where().index)
$('mini').onclick=$('map').onclick=mapPanel
$('rooms').onclick=roomPanel
$('help').onclick=()=>openPanel('help','怎样漫游',
  '<div class="copy"><h3>点地面行走</h3><p>点想去的位置，人物会绕开桌椅。再点一处就会改道，点「停下」原地停步。点近处的墙面或家具可以查看饰面。</p>'+
  '<h3>拖动看四周</h3><p>左右拖动转身，上下拖动看吊顶和地面。行走时也能转头。点下方的回转箭头，回到附近的初始视角。</p>'+
  '<h3>去其他房间</h3><p>右上角箭头表示当前位置和朝向。点小地图，再点目标位置，可以走过去或直接到达。选房间可直达 15 间直播间和其他主要空间。</p>'+
  '<h3>看装修细节</h3><p>点左上角的名称看附近的室内效果图。进入老板办公室或财务室后，还能查看选址与朝向说明。</p>'+
  '<h3>电脑操作</h3><p>鼠标点击行走，按住拖动转向。也可用 W A S D 走动，左右键转身，空格停步。</p>'+
  '<small>仅限三楼。室内门以开启状态展示，北侧高台可从两处台阶进出。近似人眼高度 1.59 米，窗景为示意。</small></div>')
const full=$('full')
if(!(document.fullscreenEnabled||document.webkitFullscreenEnabled))full.hidden=true
full.onclick=async()=>{
  try{
    if(document.fullscreenElement||document.webkitFullscreenElement)await (document.exitFullscreen||document.webkitExitFullscreen).call(document)
    else await (document.documentElement.requestFullscreen||document.documentElement.webkitRequestFullscreen).call(document.documentElement)
  }catch{toast('当前浏览器不支持全屏')}
}
function syncFull(){
  const yes=document.fullscreenElement||document.webkitFullscreenElement
  full.innerHTML=icon(yes?'contract':'expand')
  full.title=yes?'退出全屏':'全屏'
  full.setAttribute('aria-label',full.title)
}
document.addEventListener('fullscreenchange',syncFull)
document.addEventListener('webkitfullscreenchange',syncFull)
function failed(){
  $('loading').hidden=false
  $('loading').innerHTML='<mark>3F</mark><h1>三楼漫游</h1><p>请在支持 WebGL 2 的浏览器中开启硬件加速。</p><button>浏览室内效果图</button>'
  $('loading').querySelector('button').onclick=()=>detail(0)
}
canvas.addEventListener('webglcontextlost',event=>{event.preventDefault();stop();scene=null;failed()})
canvas.addEventListener('webglcontextrestored',()=>location.reload())
async function init(){
  scene=await createScene(canvas,D,A)
  for(const key of Object.keys(A))if(key!=='album')delete A[key]
  const anchors={office:0,finance:1,work:2,lobby:3,show:4,studio:9,water:13,manager:11,managerA:11,managerB:32,tea:15,lounge:10,dining:31}
  const key=location.hash.slice(1),initial=Object.prototype.hasOwnProperty.call(anchors,key)?anchors[key]:14
  reset(spots[initial]);scene.resize();render()
  $('loading').hidden=true
  new ResizeObserver(()=>{if(scene){scene.resize();redraw()}}).observe(canvas)
}
init().catch(e=>{console.error(e);scene=null;failed()})
