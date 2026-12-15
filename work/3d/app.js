import * as T from 'three'
import {OrbitControls} from 'three/addons/controls/OrbitControls.js'
const D=JSON.parse(document.querySelector('#modelData').textContent), $=v=>document.getElementById(v)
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
let cut=true,labels=true,equip=true,views=[],plan=false
let colors=Object.fromEntries(Object.entries(D.palette).map(([k,x])=>[k,new T.Color('#'+x)]))
let buckets={}
for (const r of D.S){
 const [,l,k,,,,,,,,co]=r
 const key=l+'/'+k+(co==='glass'?'/glass':'')
 ;(buckets[key]??=[]).push(r)
}
for (let [key,rows] of Object.entries(buckets)){
 let [layer,k,glass]=key.split('/')
 let mat=new T.MeshStandardMaterial({roughness:.78,metalness:0,transparent:!!glass,opacity:glass?.23:1,depthWrite:!glass,side:glass?T.DoubleSide:T.FrontSide})
 const mesh=new T.InstancedMesh(geoms[k],mat,rows.length)
 mesh.receiveShadow=!glass;mesh.castShadow=!glass&&layer!=='p'&&layer!=='r'
 mesh.frustumCulled=false;mesh.name=key
 rows.forEach((r,j)=>mesh.setColorAt(j,colors[r[10]]))
 scene.add(mesh);views.push({mesh,rows,layer})
}
let ground=new T.Mesh(new T.PlaneGeometry(900,900),new T.ShadowMaterial({opacity:.18}));ground.rotation.x=-Math.PI/2;ground.position.y=-.364;ground.receiveShadow=true;scene.add(ground)
function updateMeshes(){
 for (const {mesh,rows,layer} of views){
  mesh.visible=!((cut&&layer==='door')||(!equip&&['f','r'].includes(layer)))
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
 ['老板室与财务室',6.2,4.1,15.5,12.3,.28,.59,'西北管理区','老板室 60.8 ㎡ · 财务室 30.4 ㎡'],
 ['主入口与专厅',29.55,17.25,58,28,-.096,.53,'品牌接待','入口在东北侧 · 开放服装专厅'],
 ['中央工位',28,28.6,39,23,.21,.6,'运营办公区','5 组 × 10 席 · 工位间不加隔墙'],
 ['西侧直播间',4.4,29.45,21.5,13.9,1.36,.69,'西侧直播间','01 至 08 · 西侧楼梯处断开'],
 ['东侧直播间',51.38,52.46,21.5,14,-1.32,.66,'东侧直播间','09 至 15 · 共用相邻隔墙'],
 ['仓库与收发',28,58.1,44,46,.18,.53,'服装仓库','挂装与箱装共 40 组 · 南端打包'],
 ['员工休息与妆造',25.17,83.19,39,16,.09,.53,'南侧配套','6 个妆位 · 4 组更衣帘 · 原休息室']
]
let labs=[]
for (let [x,y,title,sub,category,height] of D.tags){
 let t=document.createElement('button')
 t.className='marker '+category
 const idx=title.match(/直播间 (\d+)/)
 t.innerHTML='<span>'+(idx?idx[1]:title)+'</span>'+(sub?'<small>'+sub+'</small>':'')
 t.title=title+' '+sub
 t.onclick=()=>{const live=category==='live';focus([title,x,y,live?13:18,live?10.4:14,live?(x<28?1.3:-1.3):.25,.53,title,sub||'选中区域'], -1)}
 lab.append(t);labs.push({x,y,t,title,category,height})
}
labs.sort((a,b)=>{let pr=c=>({'live':1,'work':1,'store':1,'office':2,'show':2,'lift':2,'rest':2,'prep':3,'base':4}[c]??4);return pr(a.category)-pr(b.category)})
let W,H,current=0,vec=new T.Vector3(),settings=arr[0],detail=1
function render(){
 renderer.render(scene,cam);if(!W)return
 let occ=[];let px=H*cam.zoom/(cam.top-cam.bottom)
 lab.className=px<12?'wide':px<26?'mid':'close'
 for (let {x,y,t,title,category,height} of labs){
  if(!labels||(px<13&&title==='开放茶水区')||(category==='base'&&px<19)||(category==='prep'&&px<10&&title!=='化妆与更衣')||(px<7.7&&['开放茶水区','总经理室','会议室','接待室','品牌前厅'].includes(title))){t.hidden=true;continue}
  vec.set(x-28,height+(cut?1.11:2.11),y-43.65).project(cam)
  let u=(1+vec.x)*W/2,p=(1-vec.y)*H/2;if(title==='财务室'&&px<13)u+=13;
  if(u<2||p<15||u>W||p>H-35){t.hidden=true;continue}
  t.hidden=false;t.style.left=u+'px';t.style.top=p+'px'
  const a=t.offsetWidth/2+2,b=t.offsetHeight/2+2
  if(occ.some(([xx,yy,aa,bb])=>Math.abs(xx-u)<a+aa&&Math.abs(yy-p)<b+bb)){t.hidden=true;continue}
  occ.push([u,p,a,b])
 }
 $('north').style.transform='rotate('+(ctrl.getAzimuthalAngle()+.05)+'rad)'
 let units=px>45?1:px>15?2:5
 $('bar').style.width=(px*units)+'px';$('scale').textContent=units+' m'
}
function fit(w,h){
 let span=Math.max(h,w*H/W)
 return 100/span*.913
}
function focus(p,i){
 settings=p;current=i
 const [nm,x,y,w,h,a,b,ttl,desc]=p
 ctrl.target.set(x-28,y<9?2.18:.94,y-43.65)
 cam.position.setFromSphericalCoords(125,b,a).add(ctrl.target);cam.zoom=fit(w,h);cam.updateProjectionMatrix()
 if(i===1){cut=true;updateMeshes();sync()}
 ctrl.update();$('spot').innerText=ttl;$('caption').innerText=desc
 document.querySelectorAll('#choices button').forEach((e,num)=>e.classList.toggle('active',i===num))
 render()
}
function resize(){
 W=v.clientWidth;H=v.clientHeight
 renderer.setSize(W,H);cam.left=-50*W/H;cam.right=-cam.left;cam.top=50;cam.bottom=-50
 cam.zoom=fit(settings[3],settings[4]);cam.updateProjectionMatrix();render()
}
arr.forEach((x,i)=>{
 let b=document.createElement('button');b.innerHTML='<b>'+('0'+(i+1)).slice(-2)+'</b>'+x[0];b.onclick=()=>focus(x,i);$('choices').append(b)
})
function sync(){for(const [id,ok] of Object.entries({cut,labels,equip}))$(id).setAttribute('aria-pressed',ok)}
$('cut').onclick=()=>{cut=!cut;updateMeshes();sync();render()}
$('equip').onclick=()=>{equip=!equip;updateMeshes();sync();render()}
$('labels').onclick=()=>{labels=!labels;sync();render()}
$('home').onclick=()=>focus(arr[0],0)
$('plus').onclick=()=>{cam.zoom=Math.min(cam.zoom*1.32,55);cam.updateProjectionMatrix();render()}
$('minus').onclick=()=>{cam.zoom=Math.max(cam.zoom/1.32,.4);cam.updateProjectionMatrix();render()}
$('north').onclick=()=>{let b=ctrl.getPolarAngle();cam.position.setFromSphericalCoords(125,b,0).add(ctrl.target);ctrl.update();render()}
window.addEventListener('keydown',e=>{if(e.key==='Escape'||e.key==='0')focus(arr[0],0);if(e.key>='1'&&e.key<='9')focus(arr[+e.key-1],+e.key-1)})
ctrl.addEventListener('change',render)
sync();updateMeshes();resize();focus(arr[0],0)
new ResizeObserver(resize).observe(v)
$('loading').hidden=true
