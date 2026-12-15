import * as T from 'three'
import {OrbitControls} from 'three/addons/controls/OrbitControls.js'
const D=JSON.parse(document.querySelector('#modelData').textContent), $=v=>document.getElementById(v)
let drawGuide=()=>{}
const {maps,normals,album}=JSON.parse($('assets').textContent)
const materialNotes=[
 '胡桃木格栅与山形浮雕，桌面用线灯，背墙用暖光。','四席南北对坐，入口屏风把票据柜和过道隔开。',
 '五组工位配悬吊线灯，微水泥柱面用陶土色标出办公段。','接待台用深木竖条与浅色台面，呼应背后的黄铜标识。',
 '砖红色哑光陶砖衬底，层板下方和选款通道分别布光。','亚麻沙发与哑光陶砖墙，三盏吊灯围合洽谈区。',
 '木格栅收住显示屏，桌面上方设连续线灯。','15 间直播间采用同一套机位与双柔光箱配置，图为 01 号间。',
 '沿拣选通道排列灯带，深绿色标识区分仓储段。','拍摄间长 24 米、宽 7.8 米，西墙与员工休息区平直相隔。布光导轨悬在上方，地面留空。',
 '西侧设沙发和储物柜。北墙热餐台配冰箱、水槽、电热台和两台微波炉，东侧设 12 个餐位和沿墙卡座。','经理室 A 紧邻财务室。北窗前设办公桌，西侧设收纳和会客区。两间经理室各有独立入口。',
 '北窗百叶控制侧光，办公桌与会客座分别布光。','东端原卫生间范围内预留冷热水和洗头盆排水，地面设 2.8 米线性地漏。','无缝微水泥墙面配墨绿房号牌，拉丝风管与线灯沿通道延伸。',
 '北侧楼梯西边的独立茶水区设水槽、咖啡机与直饮机，窗边可坐两人。','深色钢框围合电梯门，向南通往品牌前厅。'
]
const notes=[
 ['西北角，背西朝东','1 至 2 轴 · N 至 P 轴 · 60.8 ㎡',
  ['为什么选西北','按项目采用的《周易·说卦传》方位，西北属乾。传统上以乾象征主事者，因此把管理主位放在这一角。'],
  ['为什么朝东','主座背靠西侧实墙，面向室内开阔处，取“背后有靠、前有明堂”之意。北窗在左侧，避免背对大窗；南侧门偏东，抬眼能看到来人，座位也避开了门口直线。'],
  ['办公优势','离东北电梯和中央工位较远，过路干扰少。东边紧邻财务室，审批、核账不必穿过直播区。']],
 ['靠 2 轴，入口转折','2 至 3 轴间的西半跨 · N 至 P 轴 · 30.4 ㎡',
  ['为什么紧邻老板室','传统布局中，财务重“藏”，讲究不把账册和钱柜直接露在来往人眼前。财务室设在老板室与经理室 A 之间，远离东北电梯厅的客流。'],
  ['为什么这样朝向','门开在南墙偏东，进门先见屏风，再从西侧转入。四人分两排，北排朝南、南排朝北，屏幕朝各自座位。这样方便同事对账，也减少过道视线干扰。'],
  ['办公优势','员工在屏风外的搁板交单，访客不用进入工位区。票据柜放在内侧，过道看不到完整桌面，和老板室沟通也近。']]
]
function src(i,thumbnail=false){
 const uri=thumbnail&&album[i][2]||album[i][1]
 return uri.startsWith('/assets/')?uri:'data:image/jpeg;base64,'+uri
}
let frame=0,selected=0,W,H,current=0,labs=[]
function picture(index){
 frame=(index+album.length)%album.length
 $('photo').src=src(frame);$('photo').alt=album[frame][0]
 $('photoName').textContent=(frame+1)+' / '+album.length+'　'+album[frame][0]
 $('materialNote').textContent=(materialNotes[frame]||album[frame][3])+'　·　窗景示意'
 if(!$('gallery').open)$('gallery').showModal()
 Array.from($('photos').children).forEach((b,i)=>b.classList.toggle('active',i===frame))
 $('photos').children[frame].scrollIntoView({block:'nearest',inline:'center'})
}
album.forEach(([name],i)=>{
 let b=document.createElement('button'),im=document.createElement('img')
 im.src=src(i,true);im.alt='';b.append(im,name);b.onclick=()=>picture(i);$('photos').append(b)
})
$('prev').onclick=()=>picture(frame-1)
$('next').onclick=()=>picture(frame+1)
$('photoClose').onclick=()=>$('gallery').close()
$('gallery').onkeydown=e=>{
 if(e.key==='ArrowRight')picture(frame+1)
 if(e.key==='ArrowLeft')picture(frame-1)
 e.stopPropagation()
}

function explain(i){
 selected=i
 $('notes').hidden=false
 const [title,sub,...paragraphs]=notes[i]
 $('noteContent').innerHTML='<h2>'+title+'</h2><small>'+sub+'</small><button class="photoLink"><img alt="" src="'+src(i)+'"><span>查看室内效果图</span></button>'+paragraphs.map(([h,p])=>'<h3>'+h+'</h3><p>'+p+'</p>').join('')
 $('noteContent').querySelector('button').onclick=()=>picture(i)
 $('boss').setAttribute('aria-pressed',i===0)
 $('finance').setAttribute('aria-pressed',i===1)
 $('notes').scrollTop=0
 if(W)drawGuide()
 for(const pin of labs)if(pin.t.classList.contains('reason'))pin.t.dataset.chosen=pin.title===album[i][0]
}
$('boss').onclick=()=>explain(0)
$('finance').onclick=()=>explain(1)
$('noteClose').onclick=()=>{$('notes').hidden=true;for(const pin of labs)delete pin.t.dataset.chosen;if(W)drawGuide()}


// 旧设备即使无法初始化 WebGL 也可以独立浏览图片及选址说明。
function startModel(){
const scene=new T.Scene(),cam=new T.OrthographicCamera(-55,55,55,-55,.1,650)
const v=$('stage'), lab=$("pins"), renderer=new T.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true})
v.prepend(renderer.domElement);renderer.setPixelRatio(Math.min(devicePixelRatio,2));renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap
const ctrl=new OrbitControls(cam,renderer.domElement)
ctrl.minZoom=.4;ctrl.maxZoom=55;ctrl.maxPolarAngle=Math.PI*.492
ctrl.zoomToCursor=true;ctrl.screenSpacePanning=false;ctrl.enableDamping=false
const sun=new T.DirectionalLight(0xfff3e6,1.78)
sun.position.set(-22,49,-18);sun.castShadow=true;sun.shadow.mapSize.set(3072,3072);Object.assign(sun.shadow.camera,{left:-59,right:59,top:60,bottom:-60,near:.1,far:169});sun.shadow.normalBias=.026;sun.shadow.bias=-.00013
scene.add(sun,new T.HemisphereLight(0xfffffc,0xddd7cd,1.61))
const bounce=new T.DirectionalLight(0xe5f5ff,.44);bounce.position.set(8,18,9);scene.add(bounce)
let dummy=new T.Object3D(),geoms={b:new T.BoxGeometry(1,1,1),o:new T.CylinderGeometry(.5,.5,1,18),e:new T.SphereGeometry(.5,10,7)}
let path=new T.Shape()
const pp=[[-.37,-.5],[.37,-.5],[.32,.136],[.47,.054],[.5,.316],[.16,.50],[.09,.444],[-.09,.444],[-.16,.50],[-.5,.316],[-.47,.054],[-.32,.136]]
pp.forEach(([x,y],j)=>j?path.lineTo(x,y):path.moveTo(x,y));path.closePath()
geoms.shirt=new T.ExtrudeGeometry(path,{depth:1,bevelEnabled:false}).translate(0,0,-.5).rotateY(Math.PI*.5)
geoms.tx=geoms.o.clone().rotateZ(Math.PI/2)
geoms.ty=geoms.o.clone().rotateX(Math.PI/2)
geoms.leaf=geoms.e.clone().translate(.45,.2,0)
geoms.bell=new T.CylinderGeometry(.14,.5,1,24)
geoms.back=geoms.b.clone()
let pending=false
function queueDraw(){
 if(!pending)requestAnimationFrame(()=>{pending=false;render()})
 pending=true
}
const loader=new T.TextureLoader()
function textureSet(source,space){
 return Object.fromEntries(Object.entries(source).map(([name,img])=>{
  const tex=loader.load('data:image/jpeg;base64,'+img,()=>{if(W)queueDraw()})
  tex.wrapS=tex.wrapT=T.RepeatWrapping;tex.colorSpace=space;tex.anisotropy=4
  return [name,tex]
 }))
}
const textures=textureSet(maps,T.SRGBColorSpace)
const normalMaps=textureSet(normals,T.NoColorSpace)
let overhead=false,cut=true,labels=true,equip=true,views=[],plan=false
let colors=Object.fromEntries(Object.entries(D.palette).map(([k,x])=>[k,new T.Color('#'+x)]))
let buckets={}
for (const r of D.S){
 const [,l,k,,,,,,,,co]=r
 if(l==='roof')continue
 const key=l+'/'+k+'/'+(textures[co]||['glass','led','glow','light'].includes(co)?co:'')
 ;(buckets[key]??=[]).push(r)
}
for (let [key,rows] of Object.entries(buckets)){
 let [layer,k,surface]=key.split('/'),glass=surface==='glass'
 let mat=new T.MeshStandardMaterial({roughness:.78,metalness:0,transparent:!!glass,opacity:glass?.23:1,depthWrite:!glass,side:glass?T.DoubleSide:T.FrontSide})
 if(textures[surface]){
  const [pattern,,strength,roughness]=D.surfaces[surface]
  mat.map=textures[surface];mat.roughness=roughness
  if(normalMaps[pattern]){
   mat.normalMap=normalMaps[pattern]
   mat.normalScale.setScalar(strength)
  }
  if(['steel','silver'].includes(surface))mat.metalness=.32
  mat.customProgramCacheKey=()=>surface
  mat.onBeforeCompile=shader=>{
   shader.vertexShader=shader.vertexShader.replace('#include <uv_vertex>',`#include <uv_vertex>
    vec3 p3=(instanceMatrix * vec4(position,1.)).xyz;
    vec3 no=abs(mat3(instanceMatrix)*normal);
    vMapUv=(no.y>no.x && no.y>no.z ? vec2(p3.x,-p3.z) : (no.x>no.z ? vec2(-p3.z,p3.y):p3.xy)) / ${D.surfaces[surface][1].toFixed(3)};
    #ifdef USE_NORMALMAP
      vNormalMapUv=vMapUv;
    #endif
    `)
  }
 }
 if(['led','glow','light'].includes(surface)){mat.emissive=colors[surface];mat.emissiveIntensity=.86}
 const mesh=new T.InstancedMesh(geoms[k],mat,rows.length)
 mesh.receiveShadow=!glass;mesh.castShadow=!glass&&layer!=='p'&&layer!=='r'
 mesh.frustumCulled=false;mesh.name=key
 if(!mat.map)rows.forEach((r,j)=>mesh.setColorAt(j,colors[r[10]]))
 scene.add(mesh);views.push({mesh,rows,layer})
}
let ground=new T.Mesh(new T.PlaneGeometry(900,900),new T.ShadowMaterial({opacity:.18}));ground.rotation.x=-Math.PI/2;ground.position.y=-.364;ground.receiveShadow=true;scene.add(ground)
function updateMeshes(){
 for (const {mesh,rows,layer} of views){
  mesh.visible=!((cut&&['door','wall'].includes(layer))||(!equip&&['f','r','decor'].includes(layer))||(!overhead&&['light','top'].includes(layer)))
  if(!mesh.visible)continue
  rows.forEach((r,j)=>{
   let [g,l,k,x,y,z,w,d,h,a,co,idx,el]=r
   if(cut&&['w','g','d','c'].includes(l)&&!D.objects[idx].includes('木饰面')){
    let m=l==='c'?.375:.31
    z=el+(z-el)*m;h*=m
   }
   dummy.position.set(x-28,z,y-43.65);dummy.scale.set(w,h,d);dummy.rotation.set(0,-a*Math.PI/180,0)
   dummy.updateMatrix();mesh.setMatrixAt(j,dummy.matrix)
  });mesh.instanceMatrix.needsUpdate=true;mesh.computeBoundingSphere()
 }
 renderer.shadowMap.needsUpdate=true
}
renderer.shadowMap.autoUpdate=false
const arr=[
 ['整层鸟瞰',28,43.55,77,96.5,.236,.48,'两侧直播 · 中间开放','15 间直播间 · 50 个运营工位'],
 ['平面总览',28,43.4,60,92,0,.0001,'三层总平面','上方近北 · 下方近南'],
 ['老板室与财务室',6,3.94,14,11,0,.23,'西北管理区','点两间办公室的标签，查看选址依据'],
 ['主入口与专厅',29.55,17.25,58,28,-.096,.53,'品牌接待','入口在东北侧 · 开放服装专厅'],
 ['中央工位',28,28.6,39,23,.21,.6,'运营办公区','5 组 × 10 席 · 工位间不加隔墙'],
 ['西侧直播间',4.4,29.45,21.5,13.9,1.36,.69,'西侧直播间','01 至 08 · 西侧楼梯处断开'],
 ['东侧直播间',51.38,52.46,21.5,14,-1.32,.66,'东侧直播间','09 至 15 · 共用相邻隔墙'],
 ['仓库与收发',28,58.1,44,46,.18,.53,'服装仓库','挂装与箱装共 40 组 · 南端打包'],
 ['南侧布局',28.4,83.4,43,15,0,.39,'南侧布局','西侧休息用餐 · 东侧留空搭景 · 湿景位设在东端'],
 ['拍摄间',36,83.4,26.6,12.5,-.08,.48,'拍摄间','约 187.2 ㎡ · 24 × 7.8 m 矩形空场 · 东端预留给排水'],
 ['湿景位与排水',46.22,84.6,6.4,5.25,-1.23,.77,'湿景位与排水','墙面预留冷热水和洗头盆排水口 · 地面设 2.8 m 线性地漏'],
 ['经理室 A',14,3.8,7.4,10.2,.18,.4,'经理室 A','约 30.4 ㎡ · 靠财务室 · 4 × 7.6 m · 南侧独立开门'],
 ['经理室 B',17.75,3.8,7.15,10.2,.18,.4,'经理室 B','约 26.6 ㎡ · 靠茶水区 · 3.5 × 7.6 m · 南侧独立开门'],
 ['茶水区',21.75,3.84,8.8,10.8,.4,.42,'茶水区','约 34.2 ㎡ · 咖啡、直饮与水槽沿东墙布置 · 临窗双人桌'],
 ['员工休息区',17.25,83.4,15.5,10.8,0,.47,'员工休息区','约 105.3 ㎡ · 沙发、软包卡座和 12 个餐位 · 冰箱、双微波炉与电热台'],
 ['员工用餐区',20.56,84.64,8.9,6.4,.11,.49,'员工用餐区','8 人长桌与 4 人餐桌 · 北侧热餐台与就餐区分开']
]
for (let [x,y,title,sub,category,height] of D.tags){
 let t=document.createElement('button')
 t.className='marker '+category
 const idx=title.match(/直播间 (\d+)/)
 t.innerHTML='<span>'+(idx?idx[1]:title)+'</span>'+(sub?'<small>'+sub+'</small>':'')
 t.title=title+' '+sub
 const roomIndex=['老板办公室','财务室'].indexOf(title)
 if(roomIndex>=0){
  t.classList.add('reason')
  t.querySelector('small').textContent=roomIndex===0?'背西朝东　›':'入口转折　›'
  t.title+=' · 点击查看选址说明'
 }
 t.onclick=()=>{
  if(roomIndex>=0){focus(arr[2],2,roomIndex);return}
  if(category==='shoot')return focus(arr[9],9)
  if(category==='wet')return focus(arr[10],10)
  const preset=arr.findIndex((p,i)=>i>=11&&p[0]===title)
  if(preset!==-1)return focus(arr[preset],preset)
  const live=category==='live'
  focus([title,x,y,live?13:18,live?10.4:14,live?(x<28?1.3:-1.3):.25,.53,title,sub||'选中区域'], -1)
 }
 lab.append(t);labs.push({x,y,t,title,category,height})
}
labs.sort((a,b)=>{let pr=c=>({'shoot':1,'wet':2,'live':1,'work':1,'store':1,'office':2,'show':2,'lift':2,'rest':2,'prep':3,'base':4}[c]??4);return pr(a.category)-pr(b.category)})
let vec=new T.Vector3(),settings=arr[0],detail=1
// 讲解线与模型共用米制坐标。旋转和缩放时跟随位置，不把屏幕右侧固定当作东方。
function guide(){
 const svg=$('guide')
 if(current!==2||!labels||$('notes').hidden){svg.innerHTML='';return}
 function project([x,y]){
  vec.set(x-28,2.34,y-43.65).project(cam)
  return [(1+vec.x)*W/2,(1-vec.y)*H/2]
 }
 const pts=(selected?[[10.94,8.48],[10.94,6.86],[9.64,6.86],[9.64,5.42]]:[[1.38,2.78],[3.96,2.78]]).map(project)
 const path=pts.map(p=>p.join(',')).join(' '),[sx,sy]=pts[0],[x,y]=pts.at(-1)
 const w=selected?68:54,tx=selected?sx:(x+sx)/2,ty=selected?sy+16:sy-20
 svg.innerHTML=`<defs><marker id="tip" markerWidth="6" markerHeight="6" refX="4.6" refY="3" orient="auto"><path d="M0 0 L6 3 0 6 1.6 3Z" fill="#a34a24"/></marker></defs>
 <polyline points="${path}" stroke="#fffcf6" stroke-width="5" fill="none"/>
 <polyline points="${path}" stroke="#a34a24" stroke-width="2.35" fill="none" marker-end="url(#tip)"/>
 <circle cx="${sx}" cy="${sy}" r="4.5" fill="#a34a24" stroke="white" stroke-width="1.5"/>
 <rect x="${tx-w/2}" y="${ty-10}" width="${w}" height="20" rx="3" fill="#fffaf1"/>
 <text x="${tx}" y="${ty+4}" style="fill:#894121;font-weight:600;font-size:11px" text-anchor="middle">${selected?'入门转折':'主座朝东'}</text>`
}
function render(){
 renderer.render(scene,cam);if(!W)return
 let occ=[];let px=H*cam.zoom/(cam.top-cam.bottom)
 lab.className=px<12?'wide':px<26?'mid':'close'
 for (let {x,y,t,title,category,height} of labs){
  if(!labels||(title===settings[7]&&['拍摄间','员工休息区','员工用餐区','经理室 A','经理室 B','茶水区'].includes(title))||(category==='wet'&&(current===10||px<13))||(category==='base'&&px<(current===8?13:19))||(category==='prep'&&px<10&&title!=='员工用餐区')||(px<7.7&&['经理室 A','经理室 B','茶水区','总经理室','会议室','接待室','品牌前厅'].includes(title))){t.hidden=true;continue}
  vec.set(x-28,height+(cut?1.11:2.11),(current===2&&t.classList.contains('reason')?.73:y)-43.65).project(cam)
  let u=(1+vec.x)*W/2,p=(1-vec.y)*H/2;if(title==='财务室'&&px<13)u+=13;
  if(u<2||p<15||u>W||p>H-35){t.hidden=true;continue}
  t.hidden=false;t.style.left=u+'px';t.style.top=p+'px'
  const a=t.offsetWidth/2+2,b=t.offsetHeight/2+2
  if(u<a||u>W-a||(current>=8&&p<(W<760?58:90)+b)){t.hidden=true;continue}
  if(occ.some(([xx,yy,aa,bb])=>Math.abs(xx-u)<a+aa&&Math.abs(yy-p)<b+bb)){t.hidden=true;continue}
  occ.push([u,p,a,b])
 }
 guide()
 $('north').style.transform='rotate('+(ctrl.getAzimuthalAngle()+.05)+'rad)'
 let units=px>45?1:px>15?2:5
 $('bar').style.width=(px*units)+'px';$('scale').textContent=units+' m'
}
function fit(w,h){
 let span=Math.max(h,w*H/W)
 return 100/span*.913
}
function focus(p,i,which=0){
 if(i===2){explain(which);overhead=false;cut=true;labels=true;updateMeshes();sync()}
 else if(!$('notes').hidden)$('noteClose').click()
 // 手机竖屏沿长边展示南侧一排，便于看清隔墙、门与排水位置。
 if(W<H*.8&&(i===8||i===9)){
  p=p.slice()
  p[4]=p[3]
  p[3]=i===8?16:12
  p[5]=-Math.PI/2
  p[6]=.22
 }
 settings=p;current=i
 const [nm,x,y,w,h,a,b,ttl,desc]=p
 ctrl.target.set(x-28,y<9?2.18:.94,y-43.65)
 cam.position.setFromSphericalCoords(125,b,a).add(ctrl.target);cam.zoom=fit(w,h);cam.updateProjectionMatrix()
 if(i===1||i>=8){overhead=false;cut=true;updateMeshes();sync()}
 ctrl.update();$('spot').innerText=ttl;$('caption').innerText=desc
 document.querySelectorAll('#choices button').forEach((e,num)=>e.classList.toggle('active',i===num))
 if(i>=0)$('choices').children[i].scrollIntoView({block:'nearest',inline:'center'})
 render()
}
function resize(){
 const wasTall=W<H*.8
 W=v.clientWidth;H=v.clientHeight
 renderer.setSize(W,H);cam.left=-50*W/H;cam.right=-cam.left;cam.top=50;cam.bottom=-50
 if(wasTall!==(W<H*.8)&&(current===8||current===9))return focus(arr[current],current)
 cam.zoom=fit(settings[3],settings[4]);cam.updateProjectionMatrix();render()
}
arr.forEach((x,i)=>{
 let b=document.createElement('button');b.innerHTML='<b>'+('0'+(i+1)).slice(-2)+'</b>'+x[0];b.onclick=()=>focus(x,i);$('choices').append(b)
})
function sync(){for(const [id,ok] of Object.entries({cut,labels,equip,overhead}))$(id).setAttribute('aria-pressed',ok)}
$('cut').onclick=()=>{cut=!cut;updateMeshes();sync();render()}
$('overhead').onclick=()=>{overhead=!overhead;updateMeshes();sync();render()}
$('equip').onclick=()=>{equip=!equip;updateMeshes();sync();render()}
$('labels').onclick=()=>{labels=!labels;sync();render()}
$('home').onclick=()=>focus(arr[0],0)
$('plus').onclick=()=>{cam.zoom=Math.min(cam.zoom*1.32,55);cam.updateProjectionMatrix();render()}
$('minus').onclick=()=>{cam.zoom=Math.max(cam.zoom/1.32,.4);cam.updateProjectionMatrix();render()}
$('north').onclick=()=>{let b=ctrl.getPolarAngle();cam.position.setFromSphericalCoords(125,b,0).add(ctrl.target);ctrl.update();render()}
window.addEventListener('keydown',e=>{if(e.key==='Escape'||e.key==='0')focus(arr[0],0);if(e.key>='1'&&e.key<='9')focus(arr[+e.key-1],+e.key-1)})
ctrl.addEventListener('change',render)
$('galleryBtn').onclick=()=>picture(current===2?selected:([2,2,0,3,2,7,7,8,10,9,13][current]??Math.max(0,album.findIndex(([name])=>name===settings[7]))))
$('locationBtn').onclick=()=>focus(arr[2],2)
drawGuide=guide
sync();updateMeshes();resize()
const initial=['#office','#finance'].includes(location.hash)?2:location.hash==='#south'?8:location.hash==='#studio'?9:location.hash==='#water'?10:0
focus(arr[initial],initial,location.hash==='#finance'?1:0)
if(location.hash==='#gallery')picture(0)
new ResizeObserver(resize).observe(v)
$('loading').hidden=true

}
try{startModel()}catch(error){
 console.warn('3D 模式不可用',error)
 $('galleryBtn').onclick=()=>picture(0)
 $('locationBtn').onclick=()=>explain(selected)
 document.querySelectorAll('.divider,.group,.hint,.tools,#north,footer,#choices').forEach(el=>el.hidden=true)
 $('loading').innerHTML='<p>设备未开启 3D 加速，可查看室内效果图与选址说明。</p><img src="data:image/png;base64,@@img@@">'
 $('loading').hidden=false
}
